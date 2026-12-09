# 07 · LinkedIn Outreach Engine

This is a 30 day LinkedIn campaign, written for each person based on what she actually posts and does. And it pays attention to the answers: if she says no, it stops. If she asks a question, it pauses and drafts the answer. If she says yes, it tells you right away.

**See it working:** [`output/campaign.md`](output/campaign.md) · [`output/alerts.md`](output/alerts.md) · one timeline per lead in [`output/leads/`](output/leads)

## The problem

Good outreach needs more than one message, and each message should say something real. When you do it by hand, you either give up after the first try or you end up sending the same template to everyone. And the worst one... still following up with someone who already said no.

## How it works

```mermaid
flowchart LR
    A[Lead list] --> B[Claude writes the 30 day sequence]
    B --> C[Code schedules each step]
    C --> D[Day 0 profile view<br/>Day 1 connection note<br/>Day 3 message<br/>Day 7 email<br/>Day 14 and 21 follow-ups<br/>Day 30 goodbye]
    E[Replies] --> F[Claude reads the reply]
    F -- interested --> G[Stop + hot lead alert]
    F -- not interested --> H[Stop + do not contact]
    F -- question --> I[Pause + draft answer]
    F -- out of office --> C
```

1. For each lead in [`data/leads.json`](data/leads.json), Claude writes the whole sequence in **one request**, based on her latest post and her business.
2. The code goes through the calendar day by day and decides what's due, and on which channel.
3. Every reply is read by Claude and sorted into interested, not interested, question or out of office.
4. At the end you get a campaign board, a timeline for each lead, the hot lead alerts and a do not contact list.

## A few things I made sure of

- **Every message brings something.** An idea, a small example or a question. Never a "just checking in".
- **The channel rules are in the code.** The day 3 message waits until she accepts the connection. If she never accepts, the day 14 follow-up goes by email instead.
- **A no is a no.** She goes to `do-not-contact.json` and the sequence stops that same day.
- **A person takes over when it matters.** A yes or a question stops the automation, and the answer is a draft for you to approve.
- **Nothing is sent or clicked on LinkedIn.** Automating LinkedIn breaks its rules, so this creates a daily task list and the drafts, and a person (or an approved tool) does the sending.
- **One AI call per lead and one per reply.** The sequence is saved in `state.json`, so the next runs cost nothing.

## Run it

```bash
python 07-linkedin-outreach/run.py
TODAY=2026-11-26 python 07-linkedin-outreach/run.py   # see what's due on another day
```

The five leads and their replies are fictional. In real use they come from a lead list (Apollo, a CSV or a CRM) and the replies come from LinkedIn and the inbox.
