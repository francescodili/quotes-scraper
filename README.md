# Quotes Scraper

A simple multi-page web scraper that collects quotes from https://quotes.toscrape.com/ and exports them to CSV.

## Features
- Pagination handling ("Next" pages)
- Clean extraction of:
  - quote text
  - author
  - tags
- CSV export

## Tech
- requests
- BeautifulSoup4

## Setup

```bash
pip install -r requirements.txt