"""
Scrape -> clean -> deliver pipeline.

Demonstrates a *productised* deliverable rather than a raw script: it scrapes a
catalogue, cleans and enriches the data with pandas, then exports a polished
Excel workbook (with a summary sheet) — the kind of finished artefact a client
actually wants. Optional Google Sheets upload is stubbed and documented.

Target: https://books.toscrape.com (public scraping sandbox — safe & legal).

Usage:
    python pipeline.py                       # -> output/books_clean.xlsx
    python pipeline.py --pages 5 --out out.xlsx
"""
from __future__ import annotations

import argparse
import time
from urllib.parse import urljoin

import pandas as pd
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/catalogue/page-1.html"
HEADERS = {"User-Agent": "Mozilla/5.0 (portfolio-demo) data-pipeline/1.0"}
RATING_WORDS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


# ---------- 1. SCRAPE ----------
def scrape(max_pages: int | None = None, delay: float = 0.4) -> pd.DataFrame:
    session = requests.Session()
    rows: list[dict] = []
    url: str | None = BASE_URL
    page = 0
    while url:
        page += 1
        resp = session.get(url, headers=HEADERS, timeout=20)
        resp.raise_for_status()
        resp.encoding = "utf-8"  # site omits charset; force UTF-8 for the £ sign
        soup = BeautifulSoup(resp.text, "html.parser")
        for card in soup.select("article.product_pod"):
            link = card.select_one("h3 a")
            rating_class = card.select_one("p.star-rating")["class"]
            rows.append(
                {
                    "title": link["title"].strip(),
                    "price_raw": card.select_one("p.price_color").get_text(strip=True),
                    "rating": next((RATING_WORDS[c] for c in rating_class if c in RATING_WORDS), 0),
                    "availability": card.select_one("p.instock.availability").get_text(strip=True),
                    "url": urljoin(url, link["href"]),
                }
            )
        print(f"[scrape] page {page}: {len(rows)} rows total")
        if max_pages and page >= max_pages:
            break
        nxt = soup.select_one("li.next a")
        url = urljoin(url, nxt["href"]) if nxt else None
        if url:
            time.sleep(delay)
    return pd.DataFrame(rows)


# ---------- 2. CLEAN / ENRICH ----------
def clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # Parse price to float + currency.
    df["currency"] = df["price_raw"].str.extract(r"([£$€])").fillna("£")
    df["price"] = (
        df["price_raw"].str.replace(r"[^0-9.]", "", regex=True).astype(float)
    )
    # Normalise availability to a boolean.
    df["in_stock"] = df["availability"].str.contains("in stock", case=False)
    # Derive a simple price band for quick analysis.
    df["price_band"] = pd.cut(
        df["price"], bins=[0, 20, 40, 60, float("inf")],
        labels=["<£20", "£20-40", "£40-60", "£60+"],
    )
    df = df.drop_duplicates(subset=["title", "url"]).reset_index(drop=True)
    return df[["title", "price", "currency", "rating", "in_stock", "price_band", "url"]]


# ---------- 3. DELIVER ----------
def to_excel(df: pd.DataFrame, path: str) -> None:
    """Write a polished workbook: a Data sheet + a Summary sheet."""
    summary = pd.DataFrame(
        {
            "metric": ["total products", "avg price", "min price", "max price", "avg rating", "in stock"],
            "value": [
                len(df),
                round(df["price"].mean(), 2),
                df["price"].min(),
                df["price"].max(),
                round(df["rating"].mean(), 2),
                int(df["in_stock"].sum()),
            ],
        }
    )
    by_band = df.groupby("price_band", observed=True).agg(
        count=("title", "size"), avg_rating=("rating", "mean")
    ).round(2).reset_index()

    with pd.ExcelWriter(path, engine="openpyxl") as xl:
        df.to_excel(xl, sheet_name="Data", index=False)
        summary.to_excel(xl, sheet_name="Summary", index=False)
        by_band.to_excel(xl, sheet_name="By price band", index=False)
    print(f"[deliver] wrote {path}  ({len(df)} rows, 3 sheets)")


# ---------- (optional) Google Sheets ----------
def to_gsheet(df: pd.DataFrame, sheet_name: str) -> None:
    """
    Stub for Google Sheets delivery. In a real client job:
        pip install gspread google-auth
        - create a service account, share the sheet with its email
        - gc = gspread.service_account(filename="creds.json")
        - ws = gc.open(sheet_name).sheet1
        - ws.update([df.columns.tolist()] + df.astype(str).values.tolist())
    Kept as a stub here so the demo has no secret dependencies.
    """
    raise NotImplementedError("Configure gspread credentials to enable Sheets upload.")


def main() -> None:
    ap = argparse.ArgumentParser(description="Scrape -> clean -> Excel pipeline.")
    ap.add_argument("--pages", type=int, default=None)
    ap.add_argument("--out", default="output/books_clean.xlsx")
    args = ap.parse_args()

    import os
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)

    raw = scrape(max_pages=args.pages)
    cleaned = clean(raw)
    to_excel(cleaned, args.out)
    print("\n✓ pipeline complete")
    print(cleaned.head(5).to_string(index=False))


if __name__ == "__main__":
    main()
