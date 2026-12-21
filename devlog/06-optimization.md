# 06 - Optimization and tests

**Optimization**
- All settings are in one place, `src/config.py`, and come from environment variables.
- No magic numbers. Timeout, retry and backoff are in the `Config` dataclass.
- Parameters: `GEMINI_MODEL`, `ZENDESK_BASE_URL`, `ZENDESK_LOCALE`, `MAX_ARTICLES`, `OUTPUT_DIR`, `CHUNK_MAX_TOKENS`, `CHUNK_OVERLAP_TOKENS`, `UPLOAD_WORKERS`.

**Parallel upload**
- `ThreadPoolExecutor` uploads files at the same time. The default is 3 workers (`UPLOAD_WORKERS`).
- I chose 3 to avoid 429 errors on the free plan.
- The counters are only added up in the main thread, so no lock is needed.
- For the daily run (mostly skipped), the benefit is small. It helps the first sync or a run with many changes.

**Tests**
- 31 unit tests with pytest: config, converter, hashing, scraper, sync. All 31 passed.
- Important tests: removed article is deleted on a full scrape, empty scrape is refused, metadata-only change is skipped.

**Security:** no hard-coded keys. `.env` is in `.gitignore`.
