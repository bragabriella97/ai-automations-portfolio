"""Social Media Octopus: one idea bank in, finished carousels in the owner's own design out, plus a LinkedIn post,
all waiting for one approval.

Code picks the ideas from the bank: only ideas marked ready, one per content pillar, the pillar that waited longest
goes first, nothing reused inside 60 days. Claude turns each idea into an Instagram carousel (slide by slide) with a
short caption, and a LinkedIn post, using only the facts written on the idea. When she has already designed the
carousel herself in Claude Design, code renders her file as it is and Claude only adapts it for LinkedIn.
Code checks every limit. A post that breaks one goes back to Claude once with the exact problem.
Code pours the carousel into the owner's own design (a Claude Design export, kept as is: fonts, header, pills,
highlighter, footer) and renders each slide to PNG. A slide whose text does not fit is flagged.
Code finds free slots in her time zone around what is already booked, and writes one review page.

Nothing is posted: the queue is what Buffer would pick up after the owner approves the review page.
"""

import csv
import json
import os
import shutil
import subprocess
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from pydantic import BaseModel

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from common.claude import DRY_RUN, ask, run_stamp, write  # noqa: E402

TODAY = date.fromisoformat(os.getenv("TODAY") or date.today().isoformat())
DATA, OUT = HERE / "data", HERE / "output"
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


class Cover(BaseModel):
    kicker: str
    title: str
    title_italic: str
    subtitle: str


class Slide(BaseModel):
    label: str
    title: str
    hook: str
    body: str
    close_label: str
    close: str


class Final(BaseModel):
    kicker: str
    title: str
    line: str


class LinkedIn(BaseModel):
    linkedin: str


class Post(BaseModel):
    cover: Cover
    slides: list[Slide]
    final: Final
    caption: str
    hashtags: list[str]
    linkedin: str


def system(brand: dict, lim: dict) -> str:
    return f"""You write social posts for {brand['owner']}, who runs {brand['business']}: {brand['what']}
Who reads: {brand['audience']}
From one idea, write two things.

1. An Instagram carousel, in this voice: {brand['instagram_voice']}
- cover: kicker (a short italic lead-in), title plus title_italic (together up to {lim['cover_title_words']} words,
  title_italic is the part in italics), subtitle (one line, mark the key words with [[double brackets]]).
- slides: {lim['slides_min']} to {lim['slides_max']}. Each has label (a pill, up to {lim['label_chars']} characters),
  title (up to {lim['title_words']} words), hook (italic line, up to {lim['hook_words']} words), body (up to
  {lim['body_words']} words, mark one key phrase with [[double brackets]]), close_label (a short tag such as
  "NA PRÁTICA —" or "PSIU —") and close (up to {lim['close_words']} words, the example or the takeaway).
- final: kicker, title (up to {lim['cover_title_words']} words), line (what she walks away with).
- caption: up to {lim['caption_chars']} characters, very short, the slides already explain.
- hashtags: up to {lim['hashtags_max']}, specific.
No emojis except at most one on the cover.

2. linkedin: the same idea for LinkedIn, in this voice: {brand['linkedin_voice']} Up to {lim['linkedin_chars']} characters.

Use only the facts given with the idea. Do not add numbers, names or claims that are not there. No dashes as punctuation."""


def linkedin_system(brand: dict, lim: dict) -> str:
    return f"""You adapt an Instagram carousel by {brand['owner']} ({brand['business']}: {brand['what']}) into one
LinkedIn post. Voice: {brand['linkedin_voice']} Up to {lim['linkedin_chars']} characters.
Use only what the slides say. Do not add numbers, names or claims that are not there. No dashes as punctuation."""


def words(s: str) -> int:
    return len(s.replace("[[", "").replace("]]", "").split())


def problems(p: Post, lim: dict) -> list[str]:
    """Every limit the answer breaks, in words Claude can act on."""
    out = []
    if words(p.cover.title + " " + p.cover.title_italic) > lim["cover_title_words"]:
        out.append(f"cover title has {words(p.cover.title + ' ' + p.cover.title_italic)} words, limit {lim['cover_title_words']}")
    if not lim["slides_min"] <= len(p.slides) <= lim["slides_max"]:
        out.append(f"{len(p.slides)} slides, needs {lim['slides_min']} to {lim['slides_max']}")
    for i, s in enumerate(p.slides, 1):
        for field, key in (("title", "title_words"), ("hook", "hook_words"), ("body", "body_words"), ("close", "close_words")):
            n = words(getattr(s, field))
            if n > lim[key]:
                out.append(f"slide {i} {field} has {n} words, limit {lim[key]}")
        if len(s.label) > lim["label_chars"]:
            out.append(f"slide {i} label is {len(s.label)} characters, limit {lim['label_chars']}")
    if len(p.caption) > lim["caption_chars"]:
        out.append(f"caption is {len(p.caption)} characters, limit {lim['caption_chars']}")
    if len(p.hashtags) > lim["hashtags_max"]:
        out.append(f"{len(p.hashtags)} hashtags, limit {lim['hashtags_max']}")
    if len(p.linkedin) > lim["linkedin_chars"]:
        out.append(f"linkedin is {len(p.linkedin)} characters, limit {lim['linkedin_chars']}")
    return out


def pick(ideas: list[dict], cfg: dict) -> tuple[list[dict], list[tuple[dict, str]]]:
    """The ideas for this run, one per pillar, longest-waiting pillar first. Also every idea left out and why."""
    last_by_pillar: dict[str, str] = {}
    for i in ideas:
        if i["last_used"]:
            last_by_pillar[i["pillar"]] = max(last_by_pillar.get(i["pillar"], ""), i["last_used"])
    left, ready = [], []
    for i in ideas:
        if i["status"] in ("designed", "ready"):
            ready.append(i)
        elif i["status"] == "draft":
            left.append((i, f"draft: {i['facts']}"))
        elif i["last_used"] and (TODAY - date.fromisoformat(i["last_used"])).days < cfg["reuse_after_days"]:
            again = date.fromisoformat(i["last_used"]) + timedelta(days=cfg["reuse_after_days"])
            left.append((i, f"used {date.fromisoformat(i['last_used']):%d %b}, can return {again:%d %b}"))
        else:
            left.append((i, "already posted"))
    # what she already designed goes first, then the pillar that waited longest
    ready.sort(key=lambda i: (i["status"] != "designed", last_by_pillar.get(i["pillar"], ""), i["id"]))
    chosen, pillars = [], set()
    for i in ready:
        if len(chosen) < cfg["ideas_per_run"] and i["pillar"] not in pillars:
            chosen.append(i)
            pillars.add(i["pillar"])
        else:
            left.append((i, "ready, waits for the next run"))
    return chosen, left


def slots(cfg: dict, tz: str, n: int) -> dict[str, list[datetime]]:
    """The next n free slots per channel, from tomorrow, skipping what is already booked."""
    booked = {(b["channel"], b["at"]) for b in cfg["already_scheduled"]}
    out = {}
    for ch, rule in cfg["slots"].items():
        hh, mm = map(int, rule["time"].split(":"))
        found, d = [], TODAY + timedelta(days=1)
        while len(found) < n:
            at = datetime.combine(d, time(hh, mm), ZoneInfo(tz))
            if DAYS[d.weekday()] in rule["days"] and (ch, at.strftime("%Y-%m-%dT%H:%M")) not in booked:
                found.append(at)
            d += timedelta(days=1)
        out[ch] = found
    return out


def render(folder: Path, post: Post | None = None, series: str = "", design: Path | None = None) -> dict:
    """Pour the text into the owner's Claude Design template, or take the file she designed as it is,
    and render each slide to PNG (needs Node and Chrome)."""
    if design:
        args = ["--designed", str(design)]
    else:
        spec = folder / "carousel.json"
        write(spec, json.dumps({"series": series, **post.model_dump(include={"cover", "slides", "final"})}, indent=2, ensure_ascii=False))
        args = [str(spec)]
    if not shutil.which("node"):
        print("  node not found: PNGs skipped")
        return {"slides": 0, "overflow": [], "texts": []}
    done = subprocess.run(["node", str(HERE / "render" / "carousel.mjs"), *args, str(folder)],
                          capture_output=True, text=True, encoding="utf-8")
    if done.returncode:
        raise RuntimeError(done.stderr)
    result = json.loads(done.stdout.strip().splitlines()[-1])
    print(f"  rendered {result['slides']} slides in {folder}")
    return result


def main() -> None:
    brand = json.loads((DATA / "brand.json").read_text(encoding="utf-8"))
    cfg = json.loads((DATA / "channels.json").read_text(encoding="utf-8"))
    lim = cfg["limits"]
    with open(DATA / "ideas.csv", encoding="utf-8") as fh:
        ideas = list(csv.DictReader(fh))
    chosen, left = pick(ideas, cfg)
    print(f"{len(ideas)} ideas in the bank · {len(chosen)} chosen · today {TODAY}")
    if DRY_RUN:
        print("Dry run: inputs are valid. Set ANTHROPIC_API_KEY to run.")
        return

    tz = brand["timezone"]
    free = slots(cfg, tz, len(chosen))
    queue, review, fixes = [], [], []
    for k, idea in enumerate(chosen):
        print(f"- {idea['id']} {idea['idea']}")
        folder = OUT / "posts" / idea["id"].lower()
        if idea["status"] == "designed":
            # She designed it herself: render her file untouched, keep her caption, only write the LinkedIn version
            shown = render(folder, design=HERE / idea["design"])
            slides_text = "\n".join(f"Slide {n}: {t}" for n, t in enumerate(shown["texts"], 1))
            post = ask(linkedin_system(brand, lim), f"Carousel: {idea['idea']}\n{slides_text}", LinkedIn)
            caption, hashtags = idea["caption"].rsplit("\n\n", 1) if "\n\n" in idea["caption"] else (idea["caption"], "")
            broken = [f"linkedin is {len(post.linkedin)} characters, limit {lim['linkedin_chars']}"] if len(post.linkedin) > lim["linkedin_chars"] else []
            tags, source = hashtags, "designed by her in Claude Design, rendered as is"
        else:
            prompt = f"Idea: {idea['idea']}\nPillar: {idea['pillar']}\nFacts: {idea['facts']}"
            post = ask(system(brand, lim), prompt, Post)
            broken = problems(post, lim)
            if broken:
                fixes.append((idea, broken))
                post = ask(system(brand, lim), f"{prompt}\n\nYour last answer broke these limits. Fix only these, keep the rest:\n"
                           + "\n".join(f"- {b}" for b in broken), Post)
                broken = problems(post, lim)
            shown = render(folder, post, brand["series"])
            caption = post.caption
            tags = " ".join(h if h.startswith("#") else f"#{h}" for h in post.hashtags)
            source = "written by Claude, poured into her Claude Design template"
        if shown["overflow"]:
            broken.append("text does not fit on slide " + ", ".join(map(str, shown["overflow"])))
        n = shown["slides"] or (len(post.slides) + 2 if isinstance(post, Post) else 0)
        pngs = [f"slide-{i:02d}.png" for i in range(1, n + 1)]
        status = "needs approval" if not broken else "needs a person: " + "; ".join(broken)
        when = {ch: free[ch][k] for ch in free}
        rel = f"posts/{idea['id'].lower()}"
        queue += [{"idea": idea["id"], "channel": "instagram", "scheduled_at": when["instagram"].isoformat(),
                   "text": f"{caption}\n\n{tags}", "media": [f"{rel}/{p}" for p in pngs], "status": status},
                  {"idea": idea["id"], "channel": "linkedin", "scheduled_at": when["linkedin"].isoformat(),
                   "text": post.linkedin, "media": [f"{rel}/{pngs[0]}"], "status": status}]
        review += [f"## {idea['id']} · {idea['idea']}", "", f"_Pillar: {idea['pillar']} · carousel {source} · {status}_", "",
                   f"### Instagram carousel · {when['instagram']:%a %d %b %H:%M}", "",
                   " ".join(f'<img src="{rel}/{p}" width="160">' for p in pngs), "",
                   caption, "", tags, "",
                   f"### LinkedIn · {when['linkedin']:%a %d %b %H:%M} · cover slide as the image", "",
                   post.linkedin, "", "---", ""]

    write(OUT / "buffer-queue.json", json.dumps(queue, indent=2, ensure_ascii=False))
    used = {i["id"]: q["scheduled_at"][:10] for i in chosen for q in queue if q["idea"] == i["id"] and q["channel"] == "instagram"}
    with open(OUT / "ideas-update.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(ideas[0]))
        w.writeheader()
        w.writerows({**i, "status": "scheduled", "last_used": used[i["id"]]} if i["id"] in used else i for i in ideas)
    print(f"  wrote {OUT / 'ideas-update.csv'}")

    head = [f"# {brand['business']} · posts waiting for approval", "",
            f"_Run {run_stamp()} · planning as of {TODAY:%d %b %Y} · {len(chosen)} idea{'s' if len(chosen) > 1 else ''} · "
            f"{len(queue)} posts · times are {tz} · carousels in the owner's own Claude Design style_", "",
            "Approve this page once and every post below goes to the queue. Nothing has been posted.", "",
            "| When | Channel | Idea |", "|---|---|---|"]
    for q in sorted(queue, key=lambda q: q["scheduled_at"]):
        idea = next(i for i in chosen if i["id"] == q["idea"])
        head.append(f"| {datetime.fromisoformat(q['scheduled_at']):%a %d %b %H:%M} | {q['channel']} | {idea['idea']} |")
    booked = [f"- {datetime.fromisoformat(b['at']):%a %d %b %H:%M} {b['channel']}: {b['what']}" for b in cfg["already_scheduled"]]
    head += ["", "**Already booked, worked around:**", *booked, "", "**Left in the bank:**"]
    head += [f"- {i['id']} {i['idea']}: {why}" for i, why in left]
    if fixes:
        head += ["", "**Caught by the limit check and rewritten once:**"]
        head += [f"- {i['id']}: " + "; ".join(b) for i, b in fixes]
    write(OUT / "review.md", "\n".join(head + ["", "---", ""] + review))


if __name__ == "__main__":
    main()
