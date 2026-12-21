# 03 - Scraping data (5.20 PM - 5.51 PM)

- Wrote `src/scraper.py`. It reads the Zendesk API page by page with `next_page`.
- Added retry and backoff. The code respects the `Retry-After` header on 429 and 5xx errors.
- Wrote `src/converter.py`. HTML becomes Markdown. Each file starts with `Article URL: <link>`, so the bot can cite its source.
- Result: Zendesk reported 399 articles, and I scraped all 399.

**Problems and fixes**
- The HTML had non-breaking spaces and many blank lines. I replaced them with normal spaces and merged the blank lines.
- Small differences in line endings can change the hash. I normalize the text before hashing.
