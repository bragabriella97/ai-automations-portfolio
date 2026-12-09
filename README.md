# AI Automations Portfolio

Hi! I'm **Gabriella Braga**, but you can call me Gabi. I'm an automation and AI consultant, and I build systems that take the repetitive work off small businesses and small teams: emails, documents, research, reports, content, and so on.

The most important one here is [**00 · AIOS**](00-aios). It's basically a second brain for your business, an AI that learns how you do your tasks and then does them exactly the way you would. It's also where the other automations come together, all in one place.

Every automation here is real, working code. I ran each one on sample data and saved the results in its `output/` folder, so you can see exactly what it produced. And a GitHub Actions workflow runs them all again with one click.

## Automations

| # | Automation | What it does | Latest result |
|---|---|---|---|
| 00 | [**AIOS, AI Operating System**](00-aios) | A second brain for your business: it knows how you work, remembers every decision, and does your tasks the way you would | [what you can ask](00-aios/output/what-you-can-ask.md) |
| 01 | [Inbox Zero Agent](01-inbox-zero-agent) | Reads all your emails, sorts them, and writes the replies for you to approve | [triage](01-inbox-zero-agent/output/triage.md) |
| 02 | [Document Data Extraction](02-document-data-extraction) | Turns PDF invoices and receipts into clean rows, nobody types anything | [extracted](02-document-data-extraction/output/extracted.md) |
| 03 | [Lead Enrichment Intelligence](03-lead-enrichment) | Reads a lead's website and tells you if they're a good fit and how to start the conversation | [enriched](03-lead-enrichment/output/enriched.md) |
| 04 | [Autonomous Report Builder](04-report-builder) | Turns messy meeting notes into a client report, waiting for your ok | [reports](04-report-builder/output/pending-approval) |
| 05 | [Content Idea Generator](05-content-idea-generator) | Finds content ideas in real questions people are asking online | [ideas](05-content-idea-generator/output/latest.md) |
| 06 | [Client Lifecycle Engine](06-client-lifecycle) | From the first call to the payment: proposal, onboarding, invoice and reminders | [pipeline](06-client-lifecycle/output/pipeline.md) |
| 07 | [LinkedIn Outreach Engine](07-linkedin-outreach) | A 30 day campaign for each person, that stops on a no and tells you on a yes | [campaign](07-linkedin-outreach/output/campaign.md) |
| 08 | [Agency Operations Engine](08-agency-operations) | For agencies: every new deal becomes a full plan, around how busy the team really is | [board](08-agency-operations/output/board.md) |
| 09 | [Smart Cold Outreach](09-smart-cold-outreach) | Writes a cold email only when something real just happened, and checks every fact | [run](09-smart-cold-outreach/output/run.md) |
| 10 | [Social Media Octopus](10-social-media-octopus) | Turns ideas into carousels in your own design, plus LinkedIn posts, with one approval | [review](10-social-media-octopus/output/review.md) |

## How I build

- **The AI answers in a format the code can check.** Every call to Claude comes back as data checked against a schema, so the rest of the flow never breaks because of a weird answer.
- **A person decides where it matters.** Anything that goes to a client or a customer is a draft until someone approves it.
- **The AI only works with what it was given.** If something is missing, it leaves it empty instead of guessing.
- **Numbers and dates are done by code**, never by the AI.
- **Everything leaves a trail.** Every run saves what it did in `output/`, so you can always check.

## Stack

Python · Claude API (Anthropic SDK, structured outputs, PDF input) · Pydantic · GitHub Actions. I also build the same kind of systems in Make.com, Airtable and Gmail, for clients who prefer no-code.

## Run it yourself

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your-key
python 05-content-idea-generator/run.py
```

Without a key, each script runs in dry mode and only checks its input. All the sample data is fictional, except the public websites and community posts that automations 03 and 05 read live, and my own carousel in 10.

## Contact

[automationlogics.com](https://www.automationlogics.com)
