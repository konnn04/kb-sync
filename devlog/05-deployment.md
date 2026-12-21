# 05 - Deployment (6.38 PM - 7.29 PM)

- Wrote `src/sync.py`. Each run compares the store with the new scrape and sorts articles into added, updated, skipped and removed.
- The file name in the store is `<article-id>-<hash>.md`, so the store itself keeps the state. No database is needed.
- Wrote `main.py`. It runs once and exits. It prints a `SUMMARY` line. Exit codes: 0 ok, 1 some failed, 2 bad config.
- Wrote the `Dockerfile` and `.github/workflows/daily-sync.yml` (cron `0 19 * * *` UTC, which is 02:00 in Vietnam).
- Keys are in GitHub Secrets. They are not in the code.

**Delete rules:** a partial scrape never deletes missing articles. An empty scrape is refused. Old versions of updated articles are deleted only after the new upload works.

**Runs**
- First run: `added=399 skipped=0 duration_s=599.2`.
- Second run: `added=0 updated=0 skipped=399 duration_s=7.1`.

**Problem:** the first run is slow, because each file waits for indexing. My estimate for a sequential upload was about 3200 s (not measured). The workflow timeout was 30 minutes, so I raised it to 90.
