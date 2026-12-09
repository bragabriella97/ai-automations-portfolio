# 08 · Agency Operations Engine

For agencies running several clients at once. One intake form per deal goes in, and the whole project comes out: scope, tasks with owners and dates, the launch date, the invoice schedule, the kickoff email and the team brief. One board shows every project, the team's load and the money.

**See it working:** [`output/board.md`](output/board.md) · one project: [`output/projects/juniper-bookkeeping/plan.md`](output/projects/juniper-bookkeeping/plan.md) · drafts in [`output/outbox/`](output/outbox)

## The problem

Every new client starts with the same hour of admin: read the call notes, decide who does what, check who actually has time, work out the dates, set up the invoices, write the kickoff email. With three or four clients at once, the hard part is not one project, it is noticing that two of them need the same person in the same week.

## How it works

```mermaid
flowchart LR
    A[Intake form + call notes] --> B[Claude: scope from<br/>known deliverable types]
    B --> C{Contract signed?}
    C -- yes --> D[Code: hours, owners, weeks<br/>around what the team is booked on]
    D --> E[Launch date + invoice schedule]
    E --> F[Claude: kickoff email + team brief]
    F --> G[Tasks ready to import]
    C -- no --> H[Plan simulated, nobody booked]
    H --> I[Follow-up draft after 7 days]
    G & I --> J[Agency board: projects, team load, invoices, what needs the owner]
```

1. Each deal in [`data/intake/`](data/intake) has the price, the dates and the raw call notes. The team, their skills, weekly hours and what they are already booked on are in [`data/team.json`](data/team.json).
2. Claude turns the notes into a scope built only from the agency's deliverable types, plus what the client must send, open questions and risks. It never answers an open question.
3. Code plans the project: discovery first, a new brand before pages and content, then review and go live. Each task goes to the person with the skill, in the first weeks they have free hours. Closed weeks are skipped.
4. Code sets the invoices: 50% on signature, 30% at review, 20% at launch, each due in 7 days.
5. Claude writes the kickoff email and the team brief from those facts only. If the launch lands after the date the client wants, the email promises no date and the board tells the owner.
6. Unsigned deals are planned on paper only. After 7 days without a signature, a follow-up is drafted.

## Design choices

- **Code owns the time and the money.** Hours, dates, who is free and every amount are calculated, never written by the AI.
- **Signed work books the team first, oldest signature first.** An unsigned deal never takes anyone's hours.
- **Bad news goes to the owner, not the client.** In the sample, Juniper wants to launch on 22 Jan, but the automation builder is full until then. The board shows why and the options. The client email does not promise a date nobody can keep.
- **Nothing is sent.** Emails are drafts in `outbox/`. Tasks are a JSON file shaped for a ClickUp or Asana import.
- **Same estimates every time.** Hours per deliverable live in one table in the code, so two similar projects are always planned the same way.

## Run it

```bash
python 08-agency-operations/run.py
TODAY=2026-12-23 python 08-agency-operations/run.py   # pretend it is another day
```

The sample output is one run on 2026-12-09. The agency, the team and the clients are fictional. In production the intake is a form (Tally, Typeform), the team load comes from the project tool and the tasks go back into it.
