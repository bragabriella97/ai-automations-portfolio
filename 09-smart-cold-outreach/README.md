# 09 · Smart Cold Outreach

One email per prospect, written only when something real just happened in her business: a LinkedIn post or a news story from the last 30 days. Every statement about her is fact-checked before the email is queued, and every prospect is logged in the CRM, including the ones that were skipped and why.

**See it working:** [`output/run.md`](output/run.md) · the fact check catching a draft: [`output/emails/sofia-marchetti.md`](output/emails/sofia-marchetti.md) · CRM import: [`output/crm-update.csv`](output/crm-update.csv)

## The problem

Cold email only works when it is about her, now. Researching each prospect takes 10 to 20 minutes, so most outreach falls back on templates that everyone ignores. And when AI writes it, it fills the gaps with things that sound right and are not true, which is worse than a template.

## How it works

```mermaid
flowchart LR
    A[Prospects: LinkedIn posts<br/>+ company news] --> B{CRM gate}
    B -- do not contact / client /<br/>contacted in last 90 days --> S[Skip, logged with the reason]
    B -- ok --> C{Signal in the<br/>last 30 days?}
    C -- no --> R[Skip, look again in 14 days]
    C -- yes --> D[Claude writes from the sources only]
    D --> E[Claude fact-checks every statement]
    E -- fails --> F[One rewrite, then a person]
    E -- passes --> G[Send queue: her morning,<br/>her time zone]
    G & S & R --> H[CRM update with next action]
```

1. [`data/prospects.json`](data/prospects.json) holds what a scraper (Apify) returns for each prospect: her recent LinkedIn posts and news about her company. [`data/crm.csv`](data/crm.csv) is the existing CRM.
2. **Code gates first.** Do not contact, already a client, or written to in the last 90 days means no email, and the reason is logged.
3. **No fresh signal, no email.** A post or story older than 30 days is not a reason to write. She goes back in the list for 14 days later.
4. **Claude writes from the sources.** It opens with the freshest signal, links it to one manual job, says how that job could run by itself, and ends with one easy question.
5. **A second Claude pass fact-checks the draft.** Every statement about the prospect must be in a source. In the sample, the first draft to Sofia said her new studio was in Lisbon and her instructors were stretched. Neither was in her post, so it was rewritten.
6. **Code schedules and logs.** Tuesday to Thursday at 9:00 in her own time zone, 7 minutes apart, 20 a day at most. The CRM row gets the signal used and a follow-up date 4 working days later.

## Design choices

- **Silence beats a generic email.** Half the sample list is skipped on purpose, and each skip says why.
- **A checker, not a better prompt.** Asking the writer to "not invent things" is not enough. A separate pass that only looks for unsupported claims catches what the writer misses.
- **One rewrite, then a human.** An email that fails twice is held, never forced through.
- **Rules live in code.** Cooldown, freshness, send window and daily cap are numbers at the top of [`run.py`](run.py).
- **Nothing is sent.** The queue is what a sending tool (Instantly, Gmail) picks up after approval.

## Run it

```bash
python 09-smart-cold-outreach/run.py
TODAY=2026-12-23 python 09-smart-cold-outreach/run.py   # pretend it is another day
```

The sample output is one run on 2026-12-09. All prospects, companies, posts and news stories are fictional.
