# 04 · Autonomous Report Builder

You know those messy notes you write during a client call? You give it those, and it turns them into a clear report for the client: what was decided, the next steps with who does what, and what's still open. Then it waits for your ok before it goes anywhere.

**See it working:** [`output/pending-approval/`](output/pending-approval)

## The problem

After every client call, someone has to turn the rough notes into a proper recap. And let's be honest, it happens late or it doesn't happen at all, and then the next steps get lost.

## How it works

```mermaid
flowchart LR
    A[Raw notes] --> B[Claude organises them]
    B --> C[Summary, decisions, tasks with owners, open questions]
    C --> D[Report saved as a draft]
    D -- a person approves --> E[Sent to the client]
```

1. The notes can be written however you write them: abbreviations, typos, half sentences, and so on.
2. Claude organises them into a format the code checks: summary, what we heard, decisions, tasks with an owner and a date, open questions and the next meeting.
3. The report is saved in `pending-approval/`. In real use, approving is one click (a link in an email or a status change) before the client gets it.

## A few things I made sure of

- **Nothing reaches the client without a person.**
- **If it wasn't decided, it stays open.** Anything still undecided in the notes goes to open questions, it never becomes a decision.
- **The tasks are data, not just text.** So they can also go straight into your task tool.

## Run it

```bash
python 04-report-builder/run.py
```

The notes in [`data/notes/`](data/notes) are fictional.
