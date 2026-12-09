# 00 · AIOS, an AI Operating System for a small business

One place where the owner asks for anything about her business, in her own words, and the work gets done.

It knows how the business works, remembers every decision, runs the repetitive work with one command, and gets better every time she corrects it.

**Three things it is not:**

- **Not a new app.** Nothing to install, no new interface, no new password.
- **Not a chatbot.** It runs the processes of one specific business.
- **Not mine.** It lives on the owner's computer and belongs to her. If she never talks to me again, it keeps working.

This is the system that brings the other automations in this repository together: inbox, reports, client lifecycle and outreach, run from one place and set up around how one person actually works.

## See it working

The examples follow **Lumen Skin Studio**, a fictional skincare business: two studios, seven people, about 100 bookings a week, and an owner who reads everything on her phone between clients.

| Example | What it shows |
|---|---|
| [What you can ask](output/what-you-can-ask.md) | Eight real questions from a normal week, and the answers |
| [Morning inbox](output/morning-inbox.md) | 7 emails sorted, 2 reply drafts, 3 decisions for the owner |
| [Weekly report](output/weekly-report.md) | Monday numbers for both studios, side by side |
| [How it learns](output/how-it-learns.md) | One correction on Monday, applied by itself a week later |

## How it feels to use

```mermaid
flowchart LR
    A[She asks,<br/>in her words] --> B[AIOS knows the business<br/>and what was decided]
    B --> C[Drafts and a short list<br/>of what needs her]
    C --> D[She approves<br/>or corrects]
    D -- correction --> B
```

- **One command per process.** "Morning inbox", "weekly report", "check stock".
- **Memory of every decision**, with the date.
- **Her records stay in her tools.** Gmail, her calendar, her sheets.
- **Drafts, never sends.** She always has the last word.
- **Clear limits.** It never sets a price, never decides for her team, never invents a fact. When something is missing, it says so.

## About this folder

Each AIOS is built and configured for one client. The method and the folder structure behind it are not published here. What is shown are the results, on fictional data.

Interested in one for your business? [automationlogics.com](https://www.automationlogics.com)
