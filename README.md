# Web Scraping & Data Automation — Portfolio

**🔗 Live demo dashboard: https://denisrhz.github.io/web-scraping-portfolio/**
— built on 1,000 products scraped and cleaned by the pipeline below.

Three self-contained demos showing how I extract, clean, and deliver web data.
Each runs against a **public scraping sandbox** (`toscrape.com`), so everything is
safe and legal to run — only the URL and selectors change for a real client.

| # | Project | Stack | Shows |
|---|---------|-------|-------|
| 1 | [E-commerce price scraper → CSV](01-ecommerce-price-scraper) | requests + BeautifulSoup | pagination, retries, clean CSV |
| 2 | [JS-rendered site scraper → JSON](02-js-quotes-scraper) | Playwright (headless browser) | scraping JavaScript-heavy sites |
| 3 | [Scrape → clean → Excel pipeline](03-scrape-clean-pipeline) | pandas + openpyxl | productised, client-ready delivery |

## Run any demo

Each project has its own `requirements.txt` and README. Quick start:

```bash
cd 01-ecommerce-price-scraper
pip install -r requirements.txt
python scraper.py --pages 3
```

Project 2 also needs a one-time browser install:

```bash
cd 02-js-quotes-scraper
pip install -r requirements.txt
python -m playwright install chromium
python scraper.py --pages 2
```

## About me

Python & full-stack developer specialising in **web scraping, data extraction,
and automation**. I turn messy websites into clean datasets and repetitive tasks
into scripts that run themselves — delivered as CSV, Excel, Google Sheets, JSON,
or straight into your database. Text-based communication, fast turnaround.

**Need data or automation?** Message me with the target site and the fields you
need — I'll confirm feasibility and send a sample.
