"""
E-commerce price scraper.

Crawls a paginated product catalogue, extracts structured fields for every
product, and writes a clean CSV. Demonstrates: pagination handling, polite
rate-limiting, retries, and tabular export.

Target: https://books.toscrape.com — a public sandbox site built for scraping
practice, so this script is safe and legal to run as a portfolio demo. Swapping
in a real client's site is a matter of changing the URL and the CSS selectors.

Usage:
    python scraper.py                      # scrape all pages -> books.csv
    python scraper.py --pages 3            # only first 3 pages
    python scraper.py --out data/out.csv   # custom output path
"""
from __future__ import annotations

import argparse
import csv
import sys
import time
from dataclasses import dataclass, asdict, fields
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/catalogue/page-1.html"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    )
}
RATING_WORDS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


@dataclass
class Product:
    title: str
    price: float
    currency: str
    availability: str
    rating: int
    product_url: str


def get(url: str, session: requests.Session, retries: int = 3) -> requests.Response:
    """GET with simple exponential backoff so a flaky network doesn't kill the run."""
    for attempt in range(1, retries + 1):
        try:
            resp = session.get(url, headers=HEADERS, timeout=20)
            resp.raise_for_status()
            # The site omits a charset header, so requests falls back to Latin-1
            # and mangles the '£' sign. Force UTF-8 to decode prices correctly.
            resp.encoding = "utf-8"
            return resp
        except requests.RequestException as exc:
            if attempt == retries:
                raise
            wait = 2 ** attempt
            print(f"  ! {exc} — retry {attempt}/{retries} in {wait}s", file=sys.stderr)
            time.sleep(wait)
    raise RuntimeError("unreachable")


def parse_price(raw: str) -> tuple[float, str]:
    """'£51.77' -> (51.77, 'GBP'). Strips stray non-breaking junk bytes."""
    cleaned = raw.replace("\xa0", "").strip()
    currency = "GBP" if cleaned.startswith("£") else "?"
    amount = float("".join(c for c in cleaned if c.isdigit() or c == "."))
    return amount, currency


def parse_products(html: str, page_url: str) -> list[Product]:
    soup = BeautifulSoup(html, "html.parser")
    products: list[Product] = []
    for card in soup.select("article.product_pod"):
        link = card.select_one("h3 a")
        price_raw = card.select_one("p.price_color").get_text()
        price, currency = parse_price(price_raw)
        rating_class = card.select_one("p.star-rating")["class"]
        rating = next((RATING_WORDS[c] for c in rating_class if c in RATING_WORDS), 0)
        availability = card.select_one("p.instock.availability").get_text(strip=True)
        products.append(
            Product(
                title=link["title"].strip(),
                price=price,
                currency=currency,
                availability=availability,
                rating=rating,
                product_url=urljoin(page_url, link["href"]),
            )
        )
    return products


def next_page_url(html: str, current_url: str) -> str | None:
    soup = BeautifulSoup(html, "html.parser")
    nxt = soup.select_one("li.next a")
    return urljoin(current_url, nxt["href"]) if nxt else None


def scrape(start_url: str = BASE_URL, max_pages: int | None = None, delay: float = 0.5) -> list[Product]:
    session = requests.Session()
    all_products: list[Product] = []
    url: str | None = start_url
    page = 0
    while url:
        page += 1
        print(f"[page {page}] {url}")
        html = get(url, session).text
        batch = parse_products(html, url)
        all_products.extend(batch)
        print(f"          -> {len(batch)} products (total {len(all_products)})")
        if max_pages and page >= max_pages:
            break
        url = next_page_url(html, url)
        if url:
            time.sleep(delay)  # be polite
    return all_products


def write_csv(products: list[Product], path: str) -> None:
    cols = [f.name for f in fields(Product)]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=cols)
        writer.writeheader()
        for p in products:
            writer.writerow(asdict(p))


def main() -> None:
    parser = argparse.ArgumentParser(description="Scrape an e-commerce catalogue to CSV.")
    parser.add_argument("--pages", type=int, default=None, help="limit number of pages")
    parser.add_argument("--out", default="books.csv", help="output CSV path")
    parser.add_argument("--delay", type=float, default=0.5, help="seconds between requests")
    args = parser.parse_args()

    products = scrape(max_pages=args.pages, delay=args.delay)
    write_csv(products, args.out)
    print(f"\n✓ {len(products)} products written to {args.out}")


if __name__ == "__main__":
    main()
