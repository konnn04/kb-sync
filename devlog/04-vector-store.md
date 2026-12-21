# 04 - Vector store and AI (5.51 PM - 6.38 PM)

- Wrote `src/hashing.py`: normalize the text, then take the first 12 characters of sha256.
- Wrote `src/store.py`: list, upload and delete documents in the File Search store. It waits until the file is indexed.
- Wrote `scripts/create_store.py` (make the store once) and `scripts/ask.py` (ask a question).
- Chunking: 300 tokens per chunk, overlap 40. Support articles are short and go step by step, so one chunk can hold one procedure.
- Uploaded 399 files. The API does not return a chunk count, so the log only shows `chunks_estimated` (about 1476). It is an estimate.
- Test question "How do I add a YouTube video?": the bot gave 5 steps and 2 Article URL lines.

**Problem:** `ask.py` gave a 404 because the model was not on API v1. I fixed it, and it works now.
