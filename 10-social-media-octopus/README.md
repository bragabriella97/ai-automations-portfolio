# 10 · Social Media Octopus

This one turns a bank of content ideas into finished posts: an Instagram carousel with the caption, and a LinkedIn post for each idea. And the carousel is never a generic template. Either you already designed it yourself in Claude Design and the code just turns your file into the slides, or Claude writes the slides and the code puts them into your design. Then everything waits on one page for you to approve once.

**This example is real, it's mine.** The carousel below is the one I posted on my Instagram (@automationlogics) on 23 Sep 2026. The code made the slides straight from my own Claude Design file, with my own caption. The automation scheduled it around the posts I had already booked, and wrote the LinkedIn version.

**See it working:** [`output/review.md`](output/review.md) · the posting queue: [`output/buffer-queue.json`](output/buffer-queue.json) · the idea bank after the run: [`output/ideas-update.csv`](output/ideas-update.csv)

<img src="output/posts/i01/slide-01.png" width="200"> <img src="output/posts/i01/slide-02.png" width="200"> <img src="output/posts/i01/slide-05.png" width="200"> <img src="output/posts/i01/slide-09.png" width="200">

## The problem

You probably have plenty of ideas and no time to turn each one into a carousel, a caption and a LinkedIn post. And the AI design tools out there make posts that look like everyone else's, so you end up redoing them by hand in your own style. Plus, when AI writes the text, it adds details that never happened.

## How it works

```mermaid
flowchart LR
    A[Idea bank] --> B{Code picks the ideas}
    B -- draft / already posted --> L[Stays in the bank, with the reason]
    B -- you designed it --> R[Code turns your Claude Design file into slides, as it is]
    R --> K[Claude adapts it for LinkedIn]
    K --> H
    B -- only an idea --> C[Claude writes the carousel slide by slide,<br/>the caption and the LinkedIn post]
    C --> D{Code checks every limit}
    D -- breaks one --> E[One rewrite with the exact problem]
    D -- ok --> F[Code puts the text into<br/>your Claude Design template]
    E --> F
    F --> G[Chrome saves each slide as PNG,<br/>flags text that doesn't fit]
    G --> H[Free slots in your time zone]
    H --> I[One review page: approve once]
```

1. [`data/ideas.csv`](data/ideas.csv) is the idea bank: each idea has a theme, a status and the facts it can use. An idea marked `designed` points to a carousel that's already done. [`data/brand.json`](data/brand.json) has the tone for each channel, and [`data/channels.json`](data/channels.json) has the limits, the posting days and what's already booked.
2. [`template/claude-design-export.html`](template/claude-design-export.html) is my own carousel, exported from Claude Design (the one in the example). The fonts, colours, header, pills, highlighter and footer are mine and stay exactly as they are.
3. **The code picks the ideas.** What's already designed goes first. Then the ideas that are ready, one per theme, starting with the theme that waited the longest. Every idea left out says why: still a draft, already posted, or waiting for the next run.
4. **When the carousel is already designed,** the code turns the file into slides exactly as it is, keeps the caption, and Claude only writes the LinkedIn version from what the slides say.
5. **When there's only the idea,** Claude writes it using only the facts on that idea: the cover, 4 to 6 slides (title, italic line, short text, one highlighted phrase and an example), the closing slide, a short caption in Portuguese, and the same idea as a LinkedIn post in English.
6. **The code checks the limits:** words per title, per line and per slide, caption size and hashtags. If something breaks a limit, it goes back to Claude once with the exact problem.
7. **The code builds the carousel** ([`render/carousel.mjs`](render/carousel.mjs)): it changes only the slides inside the design file, opens it in Chrome and saves each slide as a 1080 x 1350 PNG. If the text doesn't fit on a slide, it's flagged for a person.
8. **The code schedules** on the posting days, in your time zone, around the posts you booked yourself.
9. **You approve once.** The review page shows every slide and every post in full. After that, the queue goes to Buffer and the idea bank marks those ideas as scheduled.

## A few things I made sure of

- **Your design, not a template that looks like everyone's.** You design it in Claude Design, and the automation only uses it or fills it in. It never redraws it.
- **The facts live on the idea.** The AI can only use what's written there, so nothing gets details nobody said.
- **The limits are counted by code, and the slides are checked too.** If a slide passes the word count but the text still doesn't fit, Chrome catches it, not your followers.
- **The idea bank decides, not the mood of the day.** Rotating the themes keeps the feed balanced without anyone having to plan it.
- **Nothing is posted.** The queue is what Buffer picks up after you approve.

## Run it

```bash
cd 10-social-media-octopus && npm install && cd ..   # once: it uses the Chrome you already have
python 10-social-media-octopus/run.py
```

Set `CHROME_PATH` if Chrome is not in the usual place. The sample output is a run dated 21 Sep 2026 (`TODAY=2026-09-21`): the carousel, the caption and the posting day are the same as what went out on 23 Sep. The LinkedIn version was written by the automation.
