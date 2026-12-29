# Web Scraping of Hacker News Comments

## Objective

Built for **CodeAlpha Data Analytics — Task 1 (Web Scraping)**: collect structured comment data from five Hacker News discussions on AI-assisted coding so the dataset is clean, deduplicated, and ready for downstream analysis.

## Tools Used

- **Python 3.12**
- **requests** (`>=2.31.0`) — HTTP session and page fetching with error handling and timeouts
- **BeautifulSoup4** (`>=4.12.0`) — HTML parsing
- **csv** (Python standard library) — structured CSV export

## Threads Scraped

1. [OpenCode – Open source AI coding agent](https://news.ycombinator.com/item?id=47460525) (`thread_id`: `47460525`)
2. [Where's the shovelware? Why AI coding claims don't add up](https://news.ycombinator.com/item?id=45120517) (`thread_id`: `45120517`)
3. [The AI coding trap](https://news.ycombinator.com/item?id=45405177) (`thread_id`: `45405177`)
4. [The 70% problem: Hard truths about AI-assisted coding](https://news.ycombinator.com/item?id=42336553) (`thread_id`: `42336553`)
5. [AI Blindspots – Blindspots in LLMs I've noticed while AI coding](https://news.ycombinator.com/item?id=43414393) (`thread_id`: `43414393`)

## Columns Collected

Saved to `data/comments.csv`:

| Column | Description |
| --- | --- |
| `thread_id` | Hacker News thread ID from the URL |
| `thread_title` | Title of the Hacker News post |
| `comment_id` | Unique Hacker News comment ID |
| `author` | Username of the commenter |
| `posted_time` | Timestamp from `span.age` (`title` attribute) |
| `depth` | Nesting level (`0` for top-level comments) from `td.ind[indent]` |
| `comment_text` | Plain-text body of the comment with normalized whitespace |

## How to Run

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Test on the first thread only:
   ```bash
   python scraper.py --test
   ```
3. Run across all 5 threads (waits 30 seconds between HTTP requests):
   ```bash
   python scraper.py
   ```

## Results (`data/comments.csv`)

- **Total rows:** `2,182`
- **Duplicate `comment_id` count:** `0`
- **Empty values per column:** `0` across all 7 columns (`thread_id`, `thread_title`, `comment_id`, `author`, `posted_time`, `depth`, `comment_text`)

### Rows per Thread

| `thread_id` | `thread_title` | Comments |
| --- | --- | ---: |
| `47460525` | OpenCode – Open source AI coding agent | 618 |
| `45120517` | Where's the shovelware? Why AI coding claims don't add up | 482 |
| `45405177` | The AI coding trap | 409 |
| `42336553` | The 70% problem: Hard truths about AI-assisted coding | 433 |
| `43414393` | AI Blindspots – Blindspots in LLMs I've noticed while AI coding | 240 |

## Challenges Faced

- **Selector mismatch for authors:** Comment author links in the fetched Hacker News HTML did not carry `class="hnuser"`, so the parser had to select `span.comhead a[href^="user?id="]` instead.
- **Flagged/deleted comments without body tags:** Collapsed flagged/deleted rows (such as 8 rows in thread `47460525`) lacked a `div.commtext` or `span.commtext` element, so both author and comment body presence are checked before adding a row.
- **Rate-limiting wait time:** Enforcing a 30-second pause (`REQUEST_DELAY = 30`) between requests kept the scraper polite to Hacker News and meant scraping all 5 threads took 2 minutes 15 seconds.
