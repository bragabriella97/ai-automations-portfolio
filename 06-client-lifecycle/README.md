# 06 · Client Lifecycle Engine

This one takes care of everything between the first call with a client and the money in your account. You keep one client list, and every time it runs it does the next step for each client: the proposal, the onboarding, the deposit invoice, and a payment reminder if a week goes by and nothing was paid.

**See it working:** [`output/pipeline.md`](output/pipeline.md) · email drafts in [`output/outbox/`](output/outbox)

## The problem

Between the client saying yes and the first payment, there are a lot of small admin tasks. Write the proposal, send the welcome email, list who does what, send the invoice, remember to chase it... They are so easy to forget, and they eat your hours before you even start the real work.

## How it works

```mermaid
flowchart LR
    A[Client list] --> B{Which stage?}
    B -- lead --> C[Proposal + cover email]
    B -- signed --> D[Welcome email, kickoff agenda, checklist]
    D --> E[Deposit invoice PDF + email]
    B -- invoiced --> F{Paid?}
    F -- no, 1 day late --> G[Friendly reminder]
    F -- no, 8 days late --> H[Second reminder]
    H --> I[Flag: call the client]
    F -- yes --> J[Nothing to chase]
    C & E & G & H --> K[Outbox: drafts for approval]
```

1. It reads [`data/clients.json`](data/clients.json): who the client is, the price, and three dates (first call, signed, paid) that a CRM or an e-signature tool would normally fill in.
2. **Lead:** Claude turns the meeting notes into a proposal and a cover email. The price part is added by the code.
3. **Signed:** Claude writes the welcome email, the kickoff agenda and the project checklist. The welcome email ends with a checklist of what we need from the client (each access, each piece of information), with dates set by code. The code creates the deposit invoice (50%, due in 7 days) as a PDF, with the date of the day it was created.
4. **Invoiced and not paid:** the day after the due date, Claude drafts a light reminder. A week later, a clearer one. After that, the board tells you to call. Each reminder thanks the client for what she already sent and asks only for what is still missing (the `received` list in `clients.json`, which an inbox agent would fill from her replies).
5. At the end you get a pipeline board with every client, their stage and the next step.

## A few things I made sure of

- **The numbers are done by code, never by the AI.** Prices, deposits, due dates and invoice numbers are all calculated in Python, and Claude only writes the words. So it can never get an amount wrong.
- **It remembers what it already did.** `output/state.json` keeps track, so it never creates the same proposal or reminder twice.
- **Nothing is sent.** Every email is a draft in `outbox/` until you approve it.
- **The proposal says what you'll get, not how to do it.** It describes the result for the client, never a recipe they could follow alone.
- **The reminders stay kind.** Two emails and then a call, never an endless chase.

## Run it

```bash
python 06-client-lifecycle/run.py
TODAY=2026-11-27 python 06-client-lifecycle/run.py   # pretend it is another day
```

The sample output comes from four runs (05, 13, 20 and 23 Nov 2026), so you can see every stage. The clients are fictional. Bloom Bakery and Maia Yoga use the same meeting notes as [04 · Report Builder](../04-report-builder), so the two automations connect: the report goes to the client, and then the proposal comes next.
