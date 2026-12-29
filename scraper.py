import csv
import os
import sys
import time
from urllib.parse import parse_qs, urljoin, urlparse

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://news.ycombinator.com/"
OUTPUT_FILE = os.path.join("data", "comments.csv")
REQUEST_DELAY = 30  # seconds between HTTP requests
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; HNCommentScraper/1.0)"}

THREAD_URLS = [
    "https://news.ycombinator.com/item?id=47460525",
    "https://news.ycombinator.com/item?id=45120517",
    "https://news.ycombinator.com/item?id=45405177",
    "https://news.ycombinator.com/item?id=42336553",
    "https://news.ycombinator.com/item?id=43414393",
]

FIELDNAMES = [
    "thread_id",
    "thread_title",
    "comment_id",
    "author",
    "posted_time",
    "depth",
    "comment_text",
]


def get_thread_id(url):
    """Extract the Hacker News item ID from a thread URL."""
    query = parse_qs(urlparse(url).query)
    return query.get("id", [""])[0]


def fetch_page(session, url):
    """Fetch a page and return a BeautifulSoup object, or None on error."""
    try:
        response = session.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status()
        return BeautifulSoup(response.text, "html.parser")
    except requests.RequestException as exc:
        print(f"Error fetching {url}: {exc}")
        return None


def parse_comments(soup, thread_id, thread_title, seen_ids):
    """Parse non-deleted, non-duplicate comments from one thread page."""
    rows = []

    for row in soup.select("tr.athing.comtr"):
        comment_id = row.get("id", "").strip()
        if not comment_id or comment_id in seen_ids:
            continue

        # Skip deleted or flagged comments without an author or comment body
        author_tag = row.select_one('span.comhead a[href^="user?id="]')
        text_tag = row.select_one("div.commtext, span.commtext")
        if not author_tag or not text_tag:
            continue

        comment_text = " ".join(text_tag.get_text(" ", strip=True).split())
        if not comment_text or comment_text.lower() in {"[deleted]", "[dead]", "[flagged]"}:
            continue

        age_tag = row.select_one("span.age")
        posted_time = ""
        if age_tag:
            posted_time = (age_tag.get("title") or age_tag.get_text(strip=True)).split()[0]

        ind_tag = row.select_one("td.ind")
        depth = 0
        if ind_tag and ind_tag.get("indent", "").isdigit():
            depth = int(ind_tag["indent"])

        seen_ids.add(comment_id)
        rows.append(
            {
                "thread_id": thread_id,
                "thread_title": thread_title,
                "comment_id": comment_id,
                "author": author_tag.get_text(strip=True),
                "posted_time": posted_time,
                "depth": depth,
                "comment_text": comment_text,
            }
        )

    return rows


def scrape_threads(urls):
    """Scrape all comments from the given thread URLs, following 'More' links."""
    all_rows = []
    seen_ids = set()
    first_request = True

    with requests.Session() as session:
        for start_url in urls:
            thread_id = get_thread_id(start_url)
            thread_title = ""
            next_url = start_url
            visited_pages = set()

            while next_url and next_url not in visited_pages:
                if not first_request:
                    print(f"Waiting {REQUEST_DELAY} seconds before next request...")
                    time.sleep(REQUEST_DELAY)
                first_request = False

                visited_pages.add(next_url)
                print(f"Fetching {next_url}")
                soup = fetch_page(session, next_url)
                if soup is None:
                    break

                # Read the thread title from the first page of the thread
                if not thread_title:
                    title_tag = soup.select_one("span.titleline > a")
                    if title_tag:
                        thread_title = title_tag.get_text(strip=True)

                page_rows = parse_comments(soup, thread_id, thread_title, seen_ids)
                all_rows.extend(page_rows)
                print(f"  Collected {len(page_rows)} comments (total: {len(all_rows)})")

                # Follow pagination "More" link if present
                more_link = soup.select_one("a.morelink")
                next_url = urljoin(BASE_URL, more_link["href"]) if more_link and more_link.get("href") else None

    return all_rows


def save_to_csv(rows, output_path):
    """Save scraped comments to a CSV file."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)


def main():
    test_mode = "--test" in sys.argv
    urls = THREAD_URLS[:1] if test_mode else THREAD_URLS
    if test_mode:
        print("Running in test mode (first thread only)...")

    rows = scrape_threads(urls)
    save_to_csv(rows, OUTPUT_FILE)
    print(f"Saved {len(rows)} unique comments to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
