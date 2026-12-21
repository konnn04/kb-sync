# kb-sync-x7

Scrapes a Zendesk Help Center, converts articles to Markdown, and keeps a Gemini
File Search store in sync. Runs once and exits, so it can be scheduled daily.

## Setup
1. Get a Gemini API key from Google AI Studio.
2. `cp .env.sample .env` and set `GEMINI_API_KEY`.
3. `pip install -r requirements.txt`
4. `python -m scripts.create_store` and copy the printed `FILE_SEARCH_STORE_NAME` into `.env`.

## Run locally
```
python main.py                       # full sync; local copies in ./out/<slug>.md
MAX_ARTICLES=30 python main.py       # quick test (never deletes anything)
python -m scripts.ask "How do I add a YouTube video?"   # sanity check with cited URLs
pip install -r requirements-dev.txt && pytest
```
Docker: `docker build -t kb-sync . && docker run --env-file .env kb-sync`
(runs once, exits 0; exits 1 if any article failed, 2 on bad config).

## How it works
- **Delta detection:** each file is uploaded as `<article-id>-<sha256[:12]>.md`; the
  hash covers the final Markdown (URL + title + body), so votes/metadata never
  trigger re-uploads. Each run lists the store, compares ids and hashes, and logs
  `added / updated / skipped / removed`. Updates upload the new version, then delete the old one.
  No external database is needed. A partial scrape (`MAX_ARTICLES`) or an empty one never deletes.
- **Chunking:** whitespace chunks of 300 tokens with 40 overlap (`CHUNK_*` env vars).
  Support articles are short and step-based, so ~300 tokens keeps one procedure in one chunk;
  the overlap avoids cutting a step in half. Each file starts with `Article URL:` so answers can cite it.
  The API does not report chunk counts, so the log shows an estimate (`chunks_estimated`).

## Daily job
- Platform / schedule: GitHub Actions, daily at 02:00 Vietnam time (19:00 UTC), runs the Docker image
- Logs: the `run-logs` branch, folder `logs/` (newest 100 runs, older ones are deleted); also in the Actions tab. Each run ends with a `SUMMARY ...` line.

## Sample answer
![alt text](screenshots/B190CBB0-901C-4AAD-90D3-167A1E65A26C.png)

## Cut / not done
- No web demo, SSE or endpoint rate limit: not part of the test requirements.
- No safety limit on deletion: if Zendesk returned too few articles without an error, a full run would remove the missing ones.
- Exact chunk counts: the API does not report them.
- Sequential upload time was not measured, so the parallel speed-up is not quantified.

## AI usage
Claude Code helped write and refactor the code, tests, workflows and docs. Checked with the
pytest suite and real GitHub Actions runs (first run: 399 added, 0 failed; reruns: 399 skipped).
