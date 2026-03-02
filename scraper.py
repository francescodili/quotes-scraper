import csv
import time
from dataclasses import dataclass
from typing import List, Optional
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


BASE_URL = "https://quotes.toscrape.com/"
START_PATH = "/"


@dataclass
class Quote:
    text: str
    author: str
    tags: List[str]


def fetch_html(url: str, timeout: int = 15) -> str:
    """
    Scarica la pagina HTML.
    - timeout: evita di bloccarti se il sito non risponde.
    - raise_for_status: se arriva 404/500, fallisci in modo esplicito.
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; quotes-scraper/1.0; +https://github.com/)"
    }
    r = requests.get(url, headers=headers, timeout=timeout)
    r.raise_for_status()
    return r.text


def parse_quotes(html: str) -> List[Quote]:
    """
    Estrae le quote da una pagina.
    Ritorna una lista di Quote (testo, autore, tags).
    """
    soup = BeautifulSoup(html, "html.parser")
    quote_blocks = soup.select("div.quote")

    results: List[Quote] = []
    for qb in quote_blocks:
        text = qb.select_one("span.text")
        author = qb.select_one("small.author")
        tag_elements = qb.select("div.tags a.tag")

        if not text or not author:
            continue

        tags = [t.get_text(strip=True) for t in tag_elements]
        results.append(
            Quote(
                text=text.get_text(strip=True),
                author=author.get_text(strip=True),
                tags=tags
            )
        )

    return results


def find_next_page(html: str) -> Optional[str]:
    """
    Trova il link della pagina successiva (se esiste) e ritorna l'URL assoluto.
    """
    soup = BeautifulSoup(html, "html.parser")
    next_link = soup.select_one("li.next a")
    if not next_link:
        return None

    href = next_link.get("href")
    if not href:
        return None

    return urljoin(BASE_URL, href)


def scrape_all_quotes(delay_seconds: float = 0.6) -> List[Quote]:
    """
    Cicla su tutte le pagine finché non c'è più 'Next'.
    delay_seconds: pausa per non stressare il server.
    """
    url = urljoin(BASE_URL, START_PATH)
    all_quotes: List[Quote] = []

    while url:
        html = fetch_html(url)
        page_quotes = parse_quotes(html)
        all_quotes.extend(page_quotes)

        url = find_next_page(html)

        # “educazione” verso il sito
        time.sleep(delay_seconds)

    return all_quotes


def save_to_csv(quotes: List[Quote], output_path: str = "quotes.csv") -> None:
    """
    Salva in CSV. I tag li mettiamo in una stringa separata da ';'
    """
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["text", "author", "tags"])
        writer.writeheader()

        for q in quotes:
            writer.writerow({
                "text": q.text,
                "author": q.author,
                "tags": ";".join(q.tags)
            })


def main():
    quotes = scrape_all_quotes()
    save_to_csv(quotes)
    print(f"Done! Saved {len(quotes)} quotes to quotes.csv")


if __name__ == "__main__":
    main()