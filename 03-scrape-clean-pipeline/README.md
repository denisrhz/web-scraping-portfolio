# Scrape → Clean → Deliver Pipeline

A **productised** data deliverable, not just a script. It scrapes a catalogue,
cleans and enriches the data with **pandas**, and exports a polished **Excel
workbook** with three sheets:

- **Data** — clean rows (title, price, currency, rating, in-stock, price band, URL)
- **Summary** — totals, averages, min/max at a glance
- **By price band** — counts and average rating per price bracket

This is what clients actually pay for: a finished file they can open and use, not
raw output they have to wrangle.

## Demo target

[`books.toscrape.com`](https://books.toscrape.com) — public scraping sandbox, safe
and legal to run.

## Quick start

```bash
pip install -r requirements.txt
python pipeline.py                          # -> output/books_clean.xlsx
python pipeline.py --pages 5 --out out.xlsx
```

## Sample output

[`sample_output/books_clean.xlsx`](sample_output/books_clean.xlsx) — 60 products,
3 sheets.

## What this demonstrates

- **Full pipeline** — scrape → clean → enrich → deliver, cleanly separated functions.
- **Data cleaning with pandas** — price parsing, deduplication, derived columns
  (boolean stock flag, price bands), aggregation.
- **Client-ready delivery** — multi-sheet Excel with a summary, via `openpyxl`.
- **Extensible delivery** — a documented Google Sheets stub (`to_gsheet`) shows how
  the same data ships to a live Sheet when credentials are configured.

## Real-world variants I build

- Output to **Google Sheets** (live, auto-updating) or a **database** / API.
- **Scheduled** runs (cron / GitHub Actions) that email or Slack the fresh file.
- Charts and pivot tables baked into the workbook.

Want your data delivered as a ready-to-use Excel/Sheet on a schedule? That's a
typical job for me.
