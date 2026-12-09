# 10 · Social Media Octopus

One idea bank in, finished Instagram carousels in the owner's own design out, plus a LinkedIn post for each idea. The carousel is never a generic template: either she designed it herself in Claude Design and the code renders her file as it is, or Claude writes the slides and the code pours them into her design. Everything waits on one review page for a single approval.

**The sample is real.** The carousel below is the one she posted on @automationlogics on 23 Sep 2026, rendered by this code from her own Claude Design file, with her own caption. The automation scheduled it around the posts she had already booked and wrote the LinkedIn version.

**See it working:** [`output/review.md`](output/review.md) · the posting queue: [`output/buffer-queue.json`](output/buffer-queue.json) · the idea bank after the run: [`output/ideas-update.csv`](output/ideas-update.csv)

<img src="output/posts/i01/slide-01.png" width="200"> <img src="output/posts/i01/slide-02.png" width="200"> <img src="output/posts/i01/slide-05.png" width="200"> <img src="output/posts/i01/slide-09.png" width="200">

## The problem

A small business owner has plenty of ideas and no time to turn each one into a carousel, a caption and a LinkedIn post. Generic AI design tools make posts that look like everyone else's, so she ends up rebuilding them by hand in her own style. And when AI does the writing, it pads posts with details that never happened.

## How it works

```mermaid
flowchart LR
    A[Idea bank] --> B{Code picks the ideas}
    B -- draft / already posted --> L[Stays in the bank, with the reason]
    B -- she designed it --> R[Code renders her Claude Design file as is]
    R --> K[Claude adapts it for LinkedIn]
    K --> H
    B -- only an idea --> C[Claude writes the carousel slide by slide,<br/>the caption and the LinkedIn post]
    C --> D{Code checks every limit}
    D -- breaks one --> E[One rewrite with the exact problem]
    D -- ok --> F[Code pours the text into<br/>her Claude Design template]
    E --> F
    F --> G[Chrome renders each slide to PNG,<br/>flags text that does not fit]
    G --> H[Free slots in her time zone]
    H --> I[One review page: approve once]
```

1. [`data/ideas.csv`](data/ideas.csv) is the idea bank: each idea has a pillar, a status and the facts it may use. An idea marked `designed` points to the carousel she already made. [`data/brand.json`](data/brand.json) holds the voice for each channel. [`data/channels.json`](data/channels.json) holds the limits, the posting days and what is already booked.
2. [`template/claude-design-export.html`](template/claude-design-export.html) is the owner's own carousel, exported from Claude Design (the one in the sample). Fonts, colours, header, pills, highlighter and footer are hers and stay untouched.
3. **Code picks the ideas.** What she already designed goes first. Then ideas marked ready, one per pillar, the pillar that waited longest first. Every idea left out says why: still a draft, already posted, or waiting for the next run.
4. **When she designed it,** code renders her file slide by slide as it is, keeps her caption, and Claude only writes the LinkedIn version from the slides' own text.
5. **When there is only an idea, Claude writes from the idea's facts only:** cover, 4 to 6 slides (title, italic line, short text, one highlighted phrase, an example), closing slide, a short caption in Portuguese, and the same idea as a LinkedIn post in English.
6. **Code checks the limits:** words per title, per line and per slide, caption length, hashtags. A post that breaks one goes back to Claude once with the exact problem.
7. **Code builds the carousel** ([`render/carousel.mjs`](render/carousel.mjs)): it rebuilds only the slides inside her export, packs it back, opens it in Chrome and saves each slide as a 1080 x 1350 PNG. A slide where the text overflows is flagged for a person.
8. **Code schedules** into her posting days, in her time zone, around the posts she booked herself.
9. **One approval.** The review page shows every slide and every post in full. Once approved, the queue goes to Buffer and the idea bank marks those ideas as scheduled.

## Design choices

- **Her design, not a template that looks like everyone's.** She designs in Claude Design. The automation renders it, or fills it, and never redraws it.
- **Facts live on the idea.** The writer can only use what is written down, so nothing grows details nobody said.
- **Limits are counted by code, and the render is checked too.** A slide that passes the word count but still overflows is caught by Chrome, not by her followers.
- **The bank decides, not the mood.** Pillar rotation keeps the feed balanced without anyone planning it.
- **Nothing is posted.** The queue is what Buffer picks up after approval.

## Run it

```bash
cd 10-social-media-octopus && npm install && cd ..   # once: the renderer uses the Chrome already installed
python 10-social-media-octopus/run.py
```

Set `CHROME_PATH` if Chrome is not in the default place. The sample output is a run planned as of 21 Sep 2026 (`TODAY=2026-09-21`): the carousel, the caption and the posting slot match what went out on 23 Sep. The LinkedIn version was written by the automation.
