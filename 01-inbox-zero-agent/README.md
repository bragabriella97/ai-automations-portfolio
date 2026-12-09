# 01 · Inbox Zero Agent

This one basically reads all your emails for you. It figures out what each email is, and for the ones where a real person is waiting for an answer, it already writes the reply. So you just check the drafts and send.

**See it working:** [`output/triage.md`](output/triage.md) (the result of the latest run)

## The problem

Most business owners I talk to open dozens of emails a day just to find the few that actually need them. Newsletters, notifications, spam, and somewhere in the middle there is a client waiting for an answer... and it's so easy to miss that one.

## How it works

```mermaid
flowchart LR
    A[Inbox] --> B[Claude reads each email]
    B --> C{What is it?}
    C -- needs a reply --> D[Reply draft, waiting for approval]
    C -- needs an action --> E[Next step listed]
    C -- newsletter / fyi / spam --> F[Logged, no action]
    D & E & F --> G[One table, sorted by priority]
```

1. Each email goes to Claude with clear rules: five categories and three levels of priority.
2. The answer comes back as structured data that the code checks (a Pydantic schema), so nothing breaks because the AI answered in a weird format.
3. Replies are only drafted. Nothing is sent without you.
4. At the end you get one table sorted by priority, and the drafts ready to review.

## A few things I made sure of

- **You always have the last word.** The agent writes, you approve.
- **It doesn't make things up.** It's not allowed to confirm a date, a price or a payment it can't see.
- **Spam never gets an answer.** Anything that looks like phishing gets flagged, and that's it.

## Run it

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your-key
python 01-inbox-zero-agent/run.py
```

The sample inbox in [`data/emails.json`](data/emails.json) is fictional. In real use, the same logic reads Gmail through its API.
