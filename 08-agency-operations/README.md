# 08 · Agency Operations Engine

This one is for agencies with several clients at the same time. Every new deal comes in through an intake form, and the whole project comes out: the scope, the tasks with who does what and when, the launch date, the invoices, the kickoff email and the brief for the team. And there is one board where you see every project, how busy your team is and the money.

**See it working:** [`output/board.md`](output/board.md) · one project: [`output/projects/juniper-bookkeeping/plan.md`](output/projects/juniper-bookkeeping/plan.md) · drafts in [`output/outbox/`](output/outbox)

## The problem

Every new client starts with the same hour of admin. You read the call notes, decide who does what, check who actually has time, work out the dates, set up the invoices, write the kickoff email, and so on. And when you have three or four clients at once, the hard part is not one project, it's noticing that two of them need the same person in the same week.

## How it works

```mermaid
flowchart LR
    A[Intake form + call notes] --> B[Claude: scope from<br/>the agency's services]
    B --> C{Contract signed?}
    C -- yes --> D[Code: hours, owners, weeks<br/>around what the team is already doing]
    D --> E[Launch date + invoice schedule]
    E --> F[Claude: kickoff email + team brief]
    F --> G[Tasks ready to import]
    C -- no --> H[Plan on paper, nobody booked]
    H --> I[Follow-up draft after 7 days]
    G & I --> J[Agency board: projects, team load, invoices, what needs the owner]
```

1. Each deal in [`data/intake/`](data/intake) has the price, the dates and the raw call notes. The team, what each person does, their hours per week and what they're already working on are in [`data/team.json`](data/team.json).
2. Claude turns the notes into a scope, using only the services the agency actually offers, plus what the client needs to send, the open questions and the risks. It never answers an open question by itself.
3. The code plans the project: discovery first, a new brand before the pages and the content, and then review and go live. Each task goes to the person with the right skill, in the first weeks they have free hours. Weeks when the agency is closed are skipped.
4. The code sets the invoices: 50% when the contract is signed, 30% at review and 20% at launch, each one due in 7 days.
5. Claude writes the kickoff email and the team brief using only those facts. If the launch ends up after the date the client wants, the email doesn't promise a date and the board tells the owner.
6. Deals that aren't signed yet are only planned on paper. After 7 days without a signature, it drafts a follow-up.

## A few things I made sure of

- **Time and money are done by code.** Hours, dates, who is free and every amount are calculated, never written by the AI.
- **Signed work books the team first, the oldest signature first.** A deal that isn't signed never takes anyone's hours.
- **Bad news goes to the owner, not to the client.** In the sample, Juniper wants to launch on 22 Jan, but the person who builds the automations is fully booked until then. The board shows why and what the options are, and the client email doesn't promise a date nobody can keep.
- **Nothing is sent.** The emails are drafts in `outbox/`, and the tasks are a file ready to import into ClickUp or Asana.
- **Same estimates every time.** The hours for each service live in one table in the code, so two similar projects are always planned the same way.

## Run it

```bash
python 08-agency-operations/run.py
TODAY=2026-12-23 python 08-agency-operations/run.py   # pretend it is another day
```

The sample output is one run on 09 Dec 2026. The agency, the team and the clients are fictional. In real use, the intake is a form (Tally, Typeform), the team's load comes from the project tool and the tasks go back into it.
