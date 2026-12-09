# 03 · Lead Enrichment Intelligence

You give it a list of websites, and it does the research for you. It reads each homepage and tells you what the business does, who they sell to, where they probably still do things by hand, how good of a fit they are (a score), and a first line you can use to start the conversation.

**See it working:** [`output/enriched.md`](output/enriched.md)

## The problem

Good outreach needs research, and research takes 10 to 20 minutes per lead. So most people just skip it and send the same message to everyone... and that's why nobody answers.

## How it works

```mermaid
flowchart LR
    A[leads.csv] --> B[Opens the homepage]
    B --> C[Cleans it to plain text]
    C --> D[Claude analyses it]
    D --> E[Fit score + way in, per lead]
```

1. Each website is downloaded and cleaned up (scripts, styles and menus out).
2. Claude analyses only that text and answers in a format the code checks.
3. The leads come back ranked by fit, with the signs of manual work it found and a way in that's tied to something real on their page.

## A few things I made sure of

- **Only what's on the page.** If there's not enough text to judge, the score is 0 instead of a guess.
- **A starting point, not the whole email.** You still write the message, the agent just finds the angle.
- **One broken site doesn't stop the list.** If a site doesn't load, it's reported and skipped, and the rest keeps running.

## Run it

```bash
python 03-lead-enrichment/run.py
```

Edit [`data/leads.csv`](data/leads.csv) to try your own list. The sample uses the public homepages of well-known software companies.
