# JavaScript-Rendered Site Scraper (Playwright)

Many modern sites build their content with JavaScript in the browser, so a plain
HTTP request returns an empty shell — `requests` + `BeautifulSoup` get **nothing**.
This scraper drives a real **headless Chromium** browser via Playwright, lets the
page render, then extracts the data and writes JSON.

## Demo target

[`quotes.toscrape.com/js`](https://quotes.toscrape.com/js) — a public sandbox whose
quotes are injected by JavaScript. A simple HTTP scraper returns zero results here,
so it cleanly proves the browser-based approach. Safe and legal to run.

## Quick start

```bash
pip install -r requirements.txt
python -m playwright install chromium     # one-time browser download
python scraper.py                          # all pages -> quotes.json
python scraper.py --pages 2                # first 2 pages
python scraper.py --headed                 # watch the browser work
```

## Sample output

[`sample_output/quotes.json`](sample_output/quotes.json):

```json
{
  "text": "It is our choices, Harry, that show what we truly are...",
  "author": "J.K. Rowling",
  "tags": ["abilities", "choices"]
}
```

## What this demonstrates

- **Real browser rendering** — handles React/Vue/Angular sites, infinite scroll,
  and content that only appears after JavaScript runs.
- **Explicit waits** — waits for the target elements to actually render before
  reading the DOM (no brittle fixed sleeps).
- **Pagination** — follows "next" through every page.
- **Clean JSON output** — structured records ready for an API or database.

## When you need this (vs. a simple scraper)

| Use a browser scraper when the site… | Use plain HTTP when the site… |
|---|---|
| renders content with JavaScript | serves full HTML directly |
| needs login / clicks / scrolling | is static and public |
| has anti-bot challenges | is simple |

Got a site that "doesn't work" with normal scrapers? This is the approach I use to
get the data anyway.
