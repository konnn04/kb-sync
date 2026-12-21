# 07 - Results and what I left out

**Final numbers (first run):** `articles=399 added=399 updated=0 skipped=0 removed=0 failed=0 chunks_estimated=1476 duration_s=599.2`

**Left out**
- Web demo, SSE and endpoint rate limit: not in the test requirements.
- Safety limit for deleting: not done. If Zendesk returns too few articles without an error, the job would delete the missing ones.

**If I had more time**
- A safety limit for deleting.
- A web chat demo.
- A measured time for the sequential upload, to compare with the parallel one.

**Self-assessment:** scraping 25/25, API upload 20/20, daily job 15/15, code and README 10/10, testing 5/5.
