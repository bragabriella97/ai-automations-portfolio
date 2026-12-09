# 05 · Content Idea Generator

This one finds content ideas from real questions. Every time it runs, it reads what founders and freelancers asked recently in public communities, finds the real problem behind each question, and keeps only the ideas that are worth making, with an angle, a hook and a format.

**See it working:** [`output/latest.md`](output/latest.md) (real posts from the latest run)

## The problem

Most content calendars are filled by guessing what people want to hear. But the questions your audience really has are already out there, in public... the thing is, nobody has the time to read them all.

## How it works

```mermaid
flowchart LR
    A[Run] --> B[Ask HN + Freelancing Stack Exchange]
    B --> C{Seen before?}
    C -- no --> D[Claude scores the batch]
    D --> E{Score 7+?}
    E -- yes --> F[Idea bank]
    F --> G[Saved as seen]
```

1. It pulls this week's Ask HN threads and this month's top questions on Freelancing Stack Exchange, through their public APIs (no key needed).
2. It skips anything it already read before, using `output/seen.json` as its memory.
3. It sends the whole batch to Claude in **one request**, and gets back a score, the pain, an angle, a hook and a format for each post.
4. It only keeps the ideas that score 7 or more, with a link to the original discussion.

## A few things I made sure of

- **Real questions, not trends.** The ideas come from people describing their own problems.
- **It doesn't pay twice for the same post.** It checks what it already read before calling the AI.
- **A few good ideas, not a long list.** A short list of strong ideas is way more useful than a long list of noise.

## Run it

```bash
python 05-content-idea-generator/run.py
```

To add a new source, you just write one more small function that returns posts in the same shape, and change the audience line in the prompt to fit another brand.
