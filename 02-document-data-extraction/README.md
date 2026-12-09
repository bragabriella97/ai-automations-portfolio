# 02 · Document Data Extraction

You drop your PDF invoices and receipts in, and you get clean rows out, ready for your bookkeeping sheet. Nobody has to type anything.

**See it working:** [`output/extracted.md`](output/extracted.md) · [`output/extracted.csv`](output/extracted.csv)

## The problem

I come from finance, so I know this one very well. A lot of small teams still copy numbers from invoices by hand, one by one. It takes forever, and it's exactly where the mistakes start.

## How it works

```mermaid
flowchart LR
    A[PDF in data/] --> B[Claude reads the document]
    B --> C[Checked fields: issuer, dates, totals, line items]
    C --> D[CSV for the spreadsheet]
    C --> E[JSON for other systems]
```

1. Each PDF goes straight to Claude as a document, so there's no need for a separate OCR step.
2. The answer has to fit a strict format: type, issuer, number, dates, currency, totals, line items and a confidence flag.
3. The results are saved as CSV (for a spreadsheet) and JSON (for other tools).

## A few things I made sure of

- **It never guesses a value.** If a field is missing, it stays empty.
- **It tells you when it's not sure.** Documents with low confidence are easy to filter, so a person can double check them.
- **Same columns for everything.** Invoices and receipts from different issuers and currencies all end up in the same columns.

## Run it

```bash
python 02-document-data-extraction/make_samples.py
python 02-document-data-extraction/run.py
```

The three sample documents in [`data/`](data) are fictional and are created by [`make_samples.py`](make_samples.py).
