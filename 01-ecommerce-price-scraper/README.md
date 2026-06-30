# E-commerce Price Scraper

Extracts a full product catalogue (title, price, currency, availability, rating,
product URL) from a paginated e-commerce site and exports it to a clean CSV —
ready to open in Excel or load into a database.

Built with **Python + requests + BeautifulSoup**. Handles pagination, retries
with backoff, polite rate-limiting, and correct currency decoding.

## Demo target

Runs against [`books.toscrape.com`](https://books.toscrape.com) — a public
sandbox built specifically for scraping practice, so the demo is safe and legal
to run. For a real client, only the URL and CSS selectors change.

## Quick start

```bash
pip install -r requirements.txt
python scraper.py                      # scrape every page -> books.csv
python scraper.py --pages 3            # first 3 pages only
python scraper.py --out data/out.csv   # custom output path
```

## Sample output

[`sample_output/books.csv`](sample_output/books.csv):

| title | price | currency | availability | rating | product_url |
|-------|-------|----------|--------------|--------|-------------|
| A Light in the Attic | 51.77 | GBP | In stock | 3 | https://books.toscrape.com/... |
| Tipping the Velvet | 53.74 | GBP | In stock | 1 | https://books.toscrape.com/... |

## What this demonstrates

- **Pagination** — follows "next" links until the catalogue ends.
- **Resilience** — automatic retries with exponential backoff on network errors.
- **Politeness** — configurable delay between requests so the target isn't hammered.
- **Clean data** — prices parsed to floats, currency normalised, encoding handled
  correctly (the site omits a charset header — a common real-world gotcha).
- **Typed structure** — each row is a `dataclass`, easy to extend with new fields.

## Adapting to your site

1. Point `BASE_URL` at the first catalogue page.
2. Update the CSS selectors in `parse_products()` to match the target's markup.
3. Add or remove fields on the `Product` dataclass.

Need a scraper for a specific site, scheduled runs, or output to Google Sheets /
a database / an API? That's exactly the kind of work I take on.
