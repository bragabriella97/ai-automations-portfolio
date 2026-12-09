"""Smart Cold Outreach: one email per prospect, only when something real just happened in her business.

For each prospect, code first checks the CRM (do not contact, already a client, contacted recently) and looks
for a fresh signal: a LinkedIn post or a news story from the last 30 days. No fresh signal, no email.
Claude writes the email from those sources only. A second Claude pass fact-checks every statement about
the prospect against the sources. A failed check gets one rewrite, then goes to a person.
Code schedules the passing emails into her morning, in her time zone, and logs every prospect in the CRM,
including the ones that were skipped and why.

Nothing is sent: the send queue is what a sending tool (Instantly, Gmail) would pick up after approval.
"""

import csv
import json
import os
import re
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
SENDER = "Gabriella"
FRESH_DAYS = 30        # a signal older than this is not a reason to write
COOLDOWN_DAYS = 90     # never write twice to the same person inside this window
RECHECK_DAYS = 14      # when there is no signal, look again after this
SEND_DAYS = {1, 2, 3}  # Tue, Wed, Thu
SEND_AT, GAP_MIN, DAILY_CAP = time(9, 0), 7, 20
FOLLOW_UP_WORKDAYS = 4

WRITE_SYSTEM = f"""You write one cold email from {SENDER} (AutomationLogics), who builds automations and AI systems
for women who run small businesses. The email must be built on the freshest, most specific source given.
Open with that source in your own words, connect it to one manual job it will create or already creates for her,
and say in one sentence how that job could run by itself. End with one easy question, not a meeting request.
Under 110 words. Subject: under 6 words, lowercase, specific to her.
Use only facts that appear in the sources. Do not guess numbers, places, dates or names that are not written there.
No flattery, no "I hope this finds you well", no dashes as punctuation. Sign "{SENDER}".
signal_used: the id of the source the email is built on, for example P1 or N1."""

CHECK_SYSTEM = """You fact-check a cold email before it is sent. List every statement the email makes about the
prospect or her business. A statement passes only if a source says it. Statements about the sender's own service
are fine. Exaggerations count as unsupported. passed is true only if nothing is unsupported.
For each unsupported statement, quote it and say what the sources actually say."""


class Draft(BaseModel):
    subject: str
    body: str
    signal_used: str


class Check(BaseModel):
    passed: bool
    unsupported: list[str]


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def fresh_signals(p: dict) -> tuple[list[dict], int | None]:
    """Signals from the last FRESH_DAYS days, newest first, plus the age of the newest signal of any age."""
    items = [("P", s, "LinkedIn post") for s in p["linkedin_posts"]] + [("N", s, s.get("source", "news")) for s in p["news"]]
    counters, signals = {"P": 0, "N": 0}, []
    for kind, s, label in items:
        counters[kind] += 1
        age = (TODAY - date.fromisoformat(s["date"])).days
        text = s.get("text") or f"{s['headline']}. {s['snippet']}"
        signals.append({"id": f"{kind}{counters[kind]}", "age": age, "label": label, "date": s["date"], "text": text})
    newest = min((s["age"] for s in signals), default=None)
    fresh = sorted((s for s in signals if s["age"] <= FRESH_DAYS), key=lambda s: s["age"])
    return fresh, newest


def sources(p: dict, signals: list[dict]) -> str:
    lines = [f"Prospect: {p['name']}, {p['company']}. {p['about']}", f"Today: {TODAY}", "Sources:"]
    lines += [f"[{s['id']}] {s['label']}, {s['date']} ({s['age']} days ago): {s['text']}" for s in signals]
    return "\n".join(lines)


def gate(p: dict, crm: dict) -> str | None:
    """Reason to skip this prospect, or None if she can be written to."""
    row = crm.get(p["email"])
    if not row:
        return None
    if row["do_not_contact"] == "yes":
        return "do not contact"
    if row["lifecycle_stage"] == "customer":
        return "already a client"
    last = date.fromisoformat(row["last_outreach"]) if row["last_outreach"] else None
    if last and (TODAY - last).days < COOLDOWN_DAYS:
        return f"contacted {(TODAY - last).days} days ago, wait until {last + timedelta(days=COOLDOWN_DAYS):%d %b}"
    return None


def add_workdays(d: date, n: int) -> date:
    while n:
        d += timedelta(days=1)
        n -= d.weekday() < 5
    return d


class Queue:
    """Morning slots in each prospect's own time zone, spaced out, with a daily cap."""

    def __init__(self):
        self.per_day: dict[date, int] = {}

    def slot(self, tz: str) -> datetime:
        d = TODAY + timedelta(days=1)
        while d.weekday() not in SEND_DAYS or self.per_day.get(d, 0) >= DAILY_CAP:
            d += timedelta(days=1)
        n = self.per_day.get(d, 0)
        self.per_day[d] = n + 1
        start = datetime.combine(d, SEND_AT, ZoneInfo(tz))
        return start + timedelta(minutes=GAP_MIN * n)


def email_md(p: dict, d: Draft, signals: list[dict], checks: list[Check], status: str, when: datetime | None,
             first: Draft | None = None) -> str:
    out = [f"# {p['name']} · {p['company']}", "", f"_Status: **{status}** · run {run_stamp()} · fictional data_", ""]
    if when:
        out += [f"**Send:** {when:%a %d %b, %H:%M} her time ({p['timezone']})", ""]
    out += ["## Email", "", f"To: {p['email']}  ", f"Subject: {d.subject}", "", d.body, "",
            f"## Sources (built on {d.signal_used})", ""]
    out += [f"- **{s['id']}** {s['label']}, {s['age']} days ago: {s['text']}" for s in signals]
    out += ["", "## Fact check", ""]
    for i, c in enumerate(checks, 1):
        label = "first draft" if i == 1 else "after rewrite"
        out.append(f"- {label}: **{'passed' if c.passed else 'failed'}**")
        out += [f"  - {u}" for u in c.unsupported]
    if first:
        out += ["", "<details><summary>First draft, rejected by the fact check</summary>", "",
                f"Subject: {first.subject}", "", first.body, "", "</details>"]
    return "\n".join(out) + "\n"


def main() -> None:
    prospects = json.loads((DATA / "prospects.json").read_text(encoding="utf-8"))
    with open(DATA / "crm.csv", encoding="utf-8") as f:
        crm = {r["email"]: r for r in csv.DictReader(f)}
    print(f"{len(prospects)} prospects · today {TODAY}")
    if DRY_RUN:
        print("Dry run: inputs are valid. Set ANTHROPIC_API_KEY to run.")
        return

    queue, rows, crm_out, sends = Queue(), [], [], []
    for p in prospects:
        first, last = p["name"].split(" ", 1)
        base = {"email": p["email"], "first_name": first, "last_name": last, "company": p["company"]}
        print(f"- {p['name']}")
        skip = gate(p, crm)
        signals, newest = fresh_signals(p)
        if not skip and not signals:
            skip = f"no fresh signal (newest is {newest} days old), look again {TODAY + timedelta(days=RECHECK_DAYS):%d %b}"
        if skip:
            rows.append((p, "skipped", skip, "", None))
            old = crm.get(p["email"], {})
            crm_out.append({**base, "lifecycle_stage": old.get("lifecycle_stage", "lead"),
                            "lead_status": old.get("lead_status", "new"), "last_outreach": old.get("last_outreach", ""),
                            "signal_used": "", "next_action": f"skipped: {skip}", "next_action_date": ""})
            continue

        src = sources(p, signals)
        draft = first = ask(WRITE_SYSTEM, src, Draft)
        checks = [ask(CHECK_SYSTEM, f"{src}\n\nEmail:\nSubject: {draft.subject}\n\n{draft.body}", Check)]
        if not checks[0].passed:
            fix = "\n".join(f"- {u}" for u in checks[0].unsupported)
            draft = ask(WRITE_SYSTEM, f"{src}\n\nYour last draft had unsupported statements. Remove or fix them:\n{fix}", Draft)
            checks.append(ask(CHECK_SYSTEM, f"{src}\n\nEmail:\nSubject: {draft.subject}\n\n{draft.body}", Check))

        passed = checks[-1].passed
        when = queue.slot(p["timezone"]) if passed else None
        status = "queued, waiting for approval" if passed else "failed the fact check twice, needs a person"
        used = next((s for s in signals if s["id"] == draft.signal_used), signals[0])
        write(OUT / "emails" / f"{slug(p['name'])}.md", email_md(p, draft, signals, checks, status, when, first if first is not draft else None))
        rows.append((p, "queued" if passed else "held", f"{used['label']}, {used['age']} days ago", draft.subject, when))
        if when:
            sends.append({"to": p["email"], "subject": draft.subject, "body": draft.body,
                          "send_at": when.isoformat(), "timezone": p["timezone"]})
        crm_out.append({**base, "lifecycle_stage": "lead", "lead_status": "attempted to contact" if passed else "new",
                        "last_outreach": when.date().isoformat() if when else "",
                        "signal_used": f"{used['label']} {used['date']}",
                        "next_action": "follow up if no reply" if passed else "review the draft",
                        "next_action_date": add_workdays(when.date(), FOLLOW_UP_WORKDAYS).isoformat() if when else TODAY.isoformat()})

    write(OUT / "send-queue.json", json.dumps(sends, indent=2, ensure_ascii=False))
    with open(OUT / "crm-update.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(crm_out[0]))
        w.writeheader()
        w.writerows(crm_out)
    print(f"  wrote {OUT / 'crm-update.csv'}")

    out = ["# Cold outreach run", "", f"_Run {run_stamp()} · today {TODAY:%a %d %b %Y} · {len(prospects)} prospects · "
           f"{sum(r[1] == 'queued' for r in rows)} emails queued · fictional data_", "",
           "| Prospect | Company | Decision | Why | Subject | Send (her time) |", "|---|---|---|---|---|---|"]
    for p, decision, why, subject, when in rows:
        name = f"[{p['name']}](emails/{slug(p['name'])}.md)" if decision != "skipped" else p["name"]
        out.append(f"| {name} | {p['company']} | {decision} | {why} | {subject} | {f'{when:%a %d %b %H:%M}' if when else ''} |")
    out += ["", "Every prospect, including the skipped ones, is in [`crm-update.csv`](crm-update.csv), "
            "ready for a HubSpot import. The emails wait in [`send-queue.json`](send-queue.json). Nothing was sent."]
    write(OUT / "run.md", "\n".join(out) + "\n")


if __name__ == "__main__":
    main()
