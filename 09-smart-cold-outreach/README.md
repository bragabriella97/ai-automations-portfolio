# 09 · Smart Cold Outreach

This one writes a cold email to each prospect, but only when something real just happened in her business, like a LinkedIn post or a news story from the last 30 days. Before the email goes in the queue, every single thing it says about her is checked against the sources. And every prospect is logged in the CRM, even the ones it decided to skip, with the reason why.

**See it working:** [`output/run.md`](output/run.md) · the fact check catching a draft: [`output/emails/sofia-marchetti.md`](output/emails/sofia-marchetti.md) · CRM import: [`output/crm-update.csv`](output/crm-update.csv)

## The problem

A cold email only works when it's about her, right now. But researching each prospect takes 10 to 20 minutes, so most people go back to templates that everyone ignores. And when AI writes it, it fills the gaps with things that sound right but are not true... which is even worse than a template.

## How it works

```mermaid
flowchart LR
    A[Prospects: LinkedIn posts<br/>+ company news] --> B{CRM check}
    B -- do not contact / client /<br/>contacted in last 90 days --> S[Skip, logged with the reason]
    B -- ok --> C{Something new in the<br/>last 30 days?}
    C -- no --> R[Skip, look again in 14 days]
    C -- yes --> D[Claude writes from the sources only]
    D --> E[Claude checks every statement]
    E -- fails --> F[One rewrite, then a person]
    E -- passes --> G[Send queue: her morning,<br/>her time zone]
    G & S & R --> H[CRM update with next step]
```

1. [`data/prospects.json`](data/prospects.json) has what a scraper (Apify) brings back for each prospect: her recent LinkedIn posts and news about her company. [`data/crm.csv`](data/crm.csv) is the CRM as it is today.
2. **The code checks the CRM first.** If she asked not to be contacted, is already a client, or got an email in the last 90 days, there's no email, and the reason is logged.
3. **Nothing new, no email.** A post or a story older than 30 days is not a reason to write. She goes back on the list to check again in 14 days.
4. **Claude writes from the sources.** It opens with the most recent thing that happened, connects it to one task she probably still does by hand, says how that task could run by itself, and ends with one easy question.
5. **Then Claude checks the draft, as a second step.** Everything the email says about the prospect has to be in a source. In the sample, the first draft to Sofia said her new studio was in Lisbon and that her instructors were stretched. None of that was in her post, so it was rewritten.
6. **The code schedules and logs.** Tuesday to Thursday at 9am in her own time zone, 7 minutes apart, 20 a day at most. The CRM gets which post or story was used and a follow-up date 4 working days later.

## A few things I made sure of

- **No email is better than a generic one.** Half of the sample list is skipped on purpose, and each one says why.
- **A checker, not just a better prompt.** Telling the AI "don't invent things" is not enough. A separate step that only looks for claims without a source catches what the writer misses.
- **One rewrite, then a person.** If an email fails the check twice, it waits for a person. It's never forced through.
- **The rules are in the code.** How long to wait between emails, what counts as recent, the sending window and the daily limit are numbers at the top of [`run.py`](run.py).
- **Nothing is sent.** The queue is what a sending tool (Instantly, Gmail) picks up after you approve.

## Run it

```bash
python 09-smart-cold-outreach/run.py
TODAY=2026-12-23 python 09-smart-cold-outreach/run.py   # pretend it is another day
```

The sample output is one run on 09 Dec 2026. All the prospects, companies, posts and news stories are fictional.
