"""
JavaScript-rendered site scraper (Playwright).

Many modern sites render their content client-side with JavaScript, so a plain
HTTP request returns an empty shell. This scraper drives a real headless browser
to let the page render, then extracts the data and writes JSON.

Target: https://quotes.toscrape.com/js — a public sandbox whose quotes are
injected by JavaScript (a plain requests+BeautifulSoup scraper returns nothing),
so it cleanly demonstrates the difference. Safe and legal to run as a demo.

Usage:
    python scraper.py                       # all pages -> quotes.json
    python scraper.py --pages 2             # first 2 pages
    python scraper.py --out data/q.json --headed   # watch the browser work
"""
from __future__ import annotations

import argparse
import json
import sys

from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

START_URL = "https://quotes.toscrape.com/js/"


def scrape(start_url: str = START_URL, max_pages: int | None = None, headed: bool = False) -> list[dict]:
    quotes: list[dict] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=not headed)
        page = browser.new_page()
        url = start_url
        page_num = 0
        while url:
            page_num += 1
            print(f"[page {page_num}] {url}")
            page.goto(url, wait_until="networkidle", timeout=30_000)
            # Wait for the JS-injected quotes to actually appear in the DOM.
            try:
                page.wait_for_selector("div.quote", timeout=10_000)
            except PWTimeout:
                print("  ! no quotes rendered — stopping", file=sys.stderr)
                break

            cards = page.query_selector_all("div.quote")
            for card in cards:
                quotes.append(
                    {
                        "text": card.query_selector("span.text").inner_text().strip("“”\" "),
                        "author": card.query_selector("small.author").inner_text().strip(),
                        "tags": [t.inner_text() for t in card.query_selector_all("a.tag")],
                    }
                )
            print(f"          -> {len(cards)} quotes (total {len(quotes)})")

            if max_pages and page_num >= max_pages:
                break
            next_link = page.query_selector("li.next a")
            url = next_link.get_attribute("href") if next_link else None
            if url and not url.startswith("http"):
                url = start_url.rstrip("/").rsplit("/", 1)[0] + "/" + url.lstrip("/")
        browser.close()
    return quotes


def main() -> None:
    parser = argparse.ArgumentParser(description="Scrape a JS-rendered site to JSON.")
    parser.add_argument("--pages", type=int, default=None, help="limit number of pages")
    parser.add_argument("--out", default="quotes.json", help="output JSON path")
    parser.add_argument("--headed", action="store_true", help="show the browser window")
    args = parser.parse_args()

    quotes = scrape(max_pages=args.pages, headed=args.headed)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(quotes, fh, ensure_ascii=False, indent=2)
    print(f"\n✓ {len(quotes)} quotes written to {args.out}")


if __name__ == "__main__":
    main()
