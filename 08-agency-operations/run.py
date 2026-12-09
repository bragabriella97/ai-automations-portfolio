"""Agency Operations Engine: one intake form per deal, and the whole project is set up across the agency.

For each deal, Claude reads the call notes and turns them into a scope made of known deliverable types.
Code does everything that has to be exact: hours per deliverable, who does what, the week each task lands
in given what the team is already booked on, the launch date, the invoice schedule and the contract status.
Claude then writes the client kickoff email and the internal team brief from those facts.

The agency board puts every new project, the team's load and the money in one page.
Nothing is sent: emails are drafts, and nothing is booked for a deal until the contract is signed.
"""

import json
import os
import re
import sys
from datetime import date, timedelta
from pathlib import Path
from typing import Literal

from pydantic import BaseModel

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from common.claude import DRY_RUN, ask, run_stamp, write  # noqa: E402

TODAY = date.fromisoformat(os.getenv("TODAY") or date.today().isoformat())
DATA, OUT = HERE / "data", HERE / "output"
FOLLOW_UP_AFTER = 7  # days without a signature before a follow-up is drafted

# Deliverable type -> (skill, hours). The agency's own estimates, kept in code so they never drift.
CATALOGUE = {
    "automation": ("automation", 16),
    "integration": ("automation", 8),
    "crm_setup": ("automation", 14),
    "data_migration": ("automation", 6),
    "landing_page": ("design", 20),
    "brand_kit": ("design", 24),
    "email_sequence": ("content", 10),
    "content_pack": ("content", 18),
    "training": ("strategy", 4),
}
DeliverableType = Literal[
    "automation", "integration", "crm_setup", "data_migration",
    "landing_page", "brand_kit", "email_sequence", "content_pack", "training",
]
FIRST = {"brand_kit"}  # built before everything else in the build phase
# (share of the price, the moment it is invoiced)
INVOICES = [(0.5, "Deposit, on signature"), (0.3, "On review"), (0.2, "On launch")]

SCOPE_SYSTEM = """You turn an agency's sales or kickoff call notes into a project scope.
Map every piece of work the client asked for to one deliverable type from the allowed list. One deliverable per
distinct piece of work. Do not add work the client did not ask for. Discovery, review and launch are added
by the agency's planner, so never list them.
title: short, specific to this client. detail: one line, what it does for the client.
client_inputs: what the client must send or confirm before or during the build, only if the notes say or clearly imply it.
open_questions: anything the notes leave undecided. Copy the doubt, never answer it.
risks: anything in the notes that could delay the project. Never invent facts, names or tools."""

KICKOFF_SYSTEM = """You write for a small agency, Fernlight Studio. Ana, the founder, signs every email.
Write two things from the facts given, and use only those facts.
1. kickoff_email to the client: warm, clear, under 180 words. Thank her, say what happens first, list what she needs
   to send, and propose the kickoff call in the first project week. If the planned launch is later than the date she
   wants, do not state any launch date: say the timeline will be agreed on the call.
2. team_brief for the team, in markdown bullets: the client in one line, who does what with dates, what we are
   waiting for from the client, open questions, and the date risk if there is one. Short.
No dashes as punctuation. No promises beyond the facts."""

FOLLOW_UP_SYSTEM = """You write a short, friendly follow-up from Ana (Fernlight Studio) to a client who received a proposal
and has not signed yet. Under 90 words. Mention one specific thing from her project, and the date by which signing
keeps the planned start, from the facts given. No pressure, no discounts, no dashes as punctuation."""


class Deliverable(BaseModel):
    type: DeliverableType
    title: str
    detail: str


class Scope(BaseModel):
    summary: str
    deliverables: list[Deliverable]
    client_inputs: list[str]
    open_questions: list[str]
    risks: list[str]


class Kickoff(BaseModel):
    email_subject: str
    email_body: str
    team_brief: str


class FollowUp(BaseModel):
    subject: str
    body: str


def monday(d: date) -> date:
    return d - timedelta(days=d.weekday())


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def money(amount: float, currency: str) -> str:
    return f"{currency} {amount:,.2f}"


class Team:
    """Free hours per person per week, after what is already booked."""

    def __init__(self, cfg: dict):
        self.closed = {date.fromisoformat(w) for w in cfg["closed_weeks"]}
        self.people = {p["name"]: p for p in cfg["people"]}
        self.load = {name: {date.fromisoformat(w): h for w, h in p["booked"].items()} for name, p in self.people.items()}

    def owner(self, skill: str) -> str:
        return next(n for n, p in self.people.items() if skill in p["skills"])

    def free(self, name: str, week: date) -> int:
        if week in self.closed:
            return 0
        return self.people[name]["hours_per_week"] - self.load[name].get(week, 0)

    def allocate(self, name: str, hours: int, from_week: date, book: bool) -> tuple[date, date]:
        """Place the hours in the first weeks with free time. Returns (first week, last week)."""
        week, left, first = from_week, hours, None
        load = self.load[name] if book else dict(self.load[name])
        while left > 0:
            free = 0 if week in self.closed else self.people[name]["hours_per_week"] - load.get(week, 0)
            take = min(free, left)
            if take > 0:
                load[week] = load.get(week, 0) + take
                left -= take
                first = first or week
            week += timedelta(weeks=1)
        return first, week - timedelta(weeks=1)


def plan(deal: dict, scope: Scope, team: Team, book: bool) -> dict:
    """Tasks, dates and invoices. book=False simulates without reserving anyone's time."""
    tasks = []
    lead = team.owner("strategy")
    start = monday(date.fromisoformat(deal["start"]))

    def add(name: str, skill: str, hours: int, after: date) -> date:
        who = team.owner(skill)
        first, last = team.allocate(who, hours, after, book)
        tasks.append({"task": name, "owner": who, "hours": hours, "start": first, "due": last + timedelta(days=4)})
        return last

    discovery_end = add("Discovery workshop", "strategy", 6, start)
    build_from = discovery_end + timedelta(weeks=1)
    build = [d for d in scope.deliverables if d.type != "training"]
    ends = []
    # A new brand comes first: pages and content are built on it.
    for d in [d for d in build if d.type in FIRST]:
        ends.append(add(d.title, CATALOGUE[d.type][0], CATALOGUE[d.type][1], build_from))
    after_first = max(ends) + timedelta(weeks=1) if ends else build_from
    for d in [d for d in build if d.type not in FIRST]:
        ends.append(add(d.title, CATALOGUE[d.type][0], CATALOGUE[d.type][1], after_first))
    build_end = max(ends)
    build_hours = sum(CATALOGUE[d.type][1] for d in build)
    final = build_end + timedelta(weeks=1)
    review_end = add("Review with the client", "strategy", max(4, round(build_hours * 0.1)), final)
    for d in scope.deliverables:
        if d.type == "training":
            add(d.title, "strategy", CATALOGUE["training"][1], final)
    launch_end = add("Go live", "strategy", 3, final)
    launch = max(review_end, launch_end) + timedelta(days=4)

    price, currency = deal["price"], deal["currency"]
    invoices, billed = [], 0.0
    moments = [date.fromisoformat(deal["contract_signed"]) if deal["contract_signed"] else None, final, launch]
    for i, ((share, label), when) in enumerate(zip(INVOICES, moments)):
        amount = round(price - billed, 2) if i == len(INVOICES) - 1 else round(price * share, 2)
        billed += amount
        invoices.append({"label": label, "amount": amount, "issue": when, "due": when + timedelta(days=7) if when else None})

    wanted = date.fromisoformat(deal["launch_wanted"])
    return {
        "tasks": tasks, "launch": launch, "wanted": wanted, "late_by": (launch - wanted).days,
        "invoices": invoices, "currency": currency, "lead": lead,
    }


def facts(deal: dict, scope: Scope, p: dict) -> str:
    rows = "\n".join(f"- {t['task']}: {t['owner']}, {t['start']:%d %b} to {t['due']:%d %b}" for t in p["tasks"])
    return (
        f"Client: {deal['client']}, contact {deal['contact']}\nSummary: {scope.summary}\n"
        f"Project starts: {p['tasks'][0]['start']:%A %d %B %Y}\nPlan:\n{rows}\n"
        f"Planned launch: {p['launch']:%d %B %Y}. Client wants: {p['wanted']:%d %B %Y}. "
        f"{'Planned launch is LATER than wanted by ' + str(p['late_by']) + ' days.' if p['late_by'] > 0 else 'On time.'}\n"
        f"Client must send: {'; '.join(scope.client_inputs) or 'nothing listed'}\n"
        f"Open questions: {'; '.join(scope.open_questions) or 'none'}\n"
        f"Risks: {'; '.join(scope.risks) or 'none'}\n"
        f"Deposit: {money(p['invoices'][0]['amount'], p['currency'])}"
        + (f", due {p['invoices'][0]['due']:%d %B}" if p["invoices"][0]["due"] else "")
    )


def plan_md(deal: dict, scope: Scope, p: dict, status: str) -> str:
    cur = p["currency"]
    out = [f"# {deal['client']}", "", f"_Status: **{status}** · run {run_stamp()} · fictional data_", "",
           scope.summary, "", "## Scope", ""]
    out += [f"- **{d.title}** ({d.type.replace('_', ' ')}, {CATALOGUE[d.type][1]} h): {d.detail}" for d in scope.deliverables]
    out += ["", "## Plan", "", "| Task | Owner | Hours | Starts | Due |", "|---|---|---|---|---|"]
    out += [f"| {t['task']} | {t['owner']} | {t['hours']} | {t['start']:%a %d %b} | {t['due']:%a %d %b} |" for t in p["tasks"]]
    verdict = f"**{p['late_by']} days after** the date she wants" if p["late_by"] > 0 else "on time"
    out += ["", f"**Launch: {p['launch']:%A %d %B %Y}**, {verdict} ({p['wanted']:%d %B}).", "", "## Invoices", "",
            "| Invoice | Amount | Issue | Due |", "|---|---|---|---|"]
    for inv in p["invoices"]:
        issue = f"{inv['issue']:%d %b %Y}" if inv["issue"] else "on signature"
        due = f"{inv['due']:%d %b %Y}" if inv["due"] else "7 days later"
        out.append(f"| {inv['label']} | {money(inv['amount'], cur)} | {issue} | {due} |")
    out.append(f"| **Total** | **{money(sum(i['amount'] for i in p['invoices']), cur)}** | | |")
    for title, items in [("Waiting for the client", scope.client_inputs), ("Open questions", scope.open_questions), ("Risks", scope.risks)]:
        out += ["", f"## {title}", ""] + ([f"- {x}" for x in items] or ["- None"])
    return "\n".join(out) + "\n"


def tasks_json(deal: dict, p: dict) -> str:
    """Same tasks in the shape a project tool import (ClickUp, Asana) expects."""
    rows = [{"name": t["task"], "assignee": t["owner"], "time_estimate_hours": t["hours"],
             "start_date": t["start"].isoformat(), "due_date": t["due"].isoformat(), "list": deal["client"]}
            for t in p["tasks"]]
    return json.dumps(rows, indent=2)


def draft(name: str, to: str, subject: str, body: str) -> None:
    write(OUT / "outbox" / f"{TODAY}-{name}.md", f"To: {to}\nSubject: {subject}\nStatus: draft, waiting for approval\n\n{body}\n")


def main() -> None:
    team = Team(json.loads((DATA / "team.json").read_text(encoding="utf-8")))
    deals = [json.loads(f.read_text(encoding="utf-8")) for f in sorted((DATA / "intake").glob("*.json"))]
    # Signed deals book the team first, oldest signature first. Unsigned ones are only simulated.
    deals.sort(key=lambda d: (d["contract_signed"] is None, d["contract_signed"] or "", d["proposal_sent"]))
    print(f"{len(deals)} deals · today {TODAY}")
    if DRY_RUN:
        print("Dry run: inputs are valid. Set ANTHROPIC_API_KEY to run.")
        return

    board = []
    for deal in deals:
        s = slug(deal["client"])
        print(f"- {deal['client']}")
        scope = ask(SCOPE_SYSTEM, f"Call notes for {deal['client']}:\n\n{deal['call_notes']}", Scope)
        signed = deal["contract_signed"] is not None
        p = plan(deal, scope, team, book=signed)

        if signed:
            status = "signed, project set up"
            k = ask(KICKOFF_SYSTEM, facts(deal, scope, p), Kickoff)
            draft(f"{s}-kickoff", deal["email"], k.email_subject, k.email_body)
            write(OUT / "projects" / s / "team-brief.md", f"# Team brief · {deal['client']}\n\n{k.team_brief}\n")
            write(OUT / "projects" / s / "tasks.json", tasks_json(deal, p))
        else:
            waiting = (TODAY - date.fromisoformat(deal["proposal_sent"])).days
            status = f"waiting for signature, {waiting} days"
            if waiting >= FOLLOW_UP_AFTER:
                sign_by = monday(date.fromisoformat(deal["start"])) - timedelta(days=7)
                f = ask(FOLLOW_UP_SYSTEM, facts(deal, scope, p) + f"\nSign by {sign_by:%d %B} to keep the planned start.", FollowUp)
                draft(f"{s}-follow-up", deal["email"], f.subject, f.body)
        write(OUT / "projects" / s / "plan.md", plan_md(deal, scope, p, status))
        board.append((deal, scope, p, signed, status))

    write(OUT / "board.md", board_md(team, board))


def board_md(team: Team, board: list) -> str:
    out = ["# Agency board · Fernlight Studio", "", f"_Run {run_stamp()} · today {TODAY:%d %b %Y} · fictional data_", "",
           "## Needs Ana", ""]
    for deal, _, p, signed, _ in board:
        if signed and p["late_by"] > 0:
            t = [x for x in p["tasks"] if x["owner"] != p["lead"]]
            neck = max(t, key=lambda x: x["due"])["owner"]
            hours = sum(x["hours"] for x in t if x["owner"] == neck)
            out.append(f"- **{deal['client']}: launch {p['launch']:%d %b}, she wants {p['wanted']:%d %b}.** "
                       f"It needs {hours} h from {neck}, who is full until then. Options: move {neck}'s other work, "
                       f"bring in a freelancer, or agree a later date. The kickoff email promises no date.")
        if not signed:
            sign_by = monday(date.fromisoformat(deal["start"])) - timedelta(days=7)
            out.append(f"- **{deal['client']}: not signed** after {(TODAY - date.fromisoformat(deal['proposal_sent'])).days} days. "
                       f"Follow-up draft ready. Signed by {sign_by:%d %b}, it launches {p['launch']:%d %b}. No one is booked for it yet.")
    out += ["", "## Projects", "", "| Client | Status | Value | Launch | Wanted | |", "|---|---|---|---|---|---|"]
    for deal, _, p, _, status in board:
        flag = f"{p['late_by']} days late" if p["late_by"] > 0 else "on time"
        out.append(f"| [{deal['client']}](projects/{slug(deal['client'])}/plan.md) | {status} | "
                   f"{money(deal['price'], deal['currency'])} | {p['launch']:%d %b} | {p['wanted']:%d %b} | {flag} |")

    weeks = [monday(TODAY) + timedelta(weeks=i) for i in range(12)]
    out += ["", "## Team load (signed work only)", "", "| Week of | " + " | ".join(team.people) + " |",
            "|---" * (len(team.people) + 1) + "|"]
    for w in weeks:
        cells = []
        for n, person in team.people.items():
            if w in team.closed:
                cells.append("closed")
            else:
                pct = round(team.load[n].get(w, 0) / person["hours_per_week"] * 100)
                cells.append(f"**{pct}%**" if pct >= 90 else f"{pct}%")
        out.append(f"| {w:%d %b} | " + " | ".join(cells) + " |")

    out += ["", "## Invoices coming up (signed projects)", "", "| Client | Invoice | Amount | Issue | Due |", "|---|---|---|---|---|"]
    rows = sorted(((deal, inv, p["currency"]) for deal, _, p, signed, _ in board if signed for inv in p["invoices"]),
                  key=lambda r: r[1]["issue"])
    out += [f"| {d['client']} | {inv['label']} | {money(inv['amount'], cur)} | {inv['issue']:%d %b} | {inv['due']:%d %b} |"
            for d, inv, cur in rows]
    total = sum(inv["amount"] for _, inv, _ in rows)
    out += ["", f"Signed work on the invoice schedule: **{money(total, 'EUR')}** across {len(rows)} invoices.", "",
            "Emails waiting for approval are in [`outbox/`](outbox). Nothing was sent."]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    main()
