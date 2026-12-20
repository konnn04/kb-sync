import logging
import random
import tempfile
import time
from pathlib import Path

from google import genai

from .config import Config
from .models import RemoteDoc

log = logging.getLogger(__name__)


class GeminiStore:
    def __init__(self, cfg: Config, client: genai.Client | None = None):
        self._cfg = cfg
        self._client = client or genai.Client(api_key=cfg.gemini_api_key)

    def list_documents(self) -> list[RemoteDoc]:
        pager = self._client.file_search_stores.documents.list(parent=self._cfg.store_name)
        return [RemoteDoc(name=d.name, display_name=d.display_name or "") for d in pager]

    def upload(self, filename: str, markdown: str) -> None:
        cfg = self._cfg
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / filename
            path.write_text(markdown, encoding="utf-8")
            for attempt in range(cfg.max_retries + 1):
                try:
                    op = self._client.file_search_stores.upload_to_file_search_store(
                        file=str(path),
                        file_search_store_name=cfg.store_name,
                        config={
                            "display_name": filename,
                            "chunking_config": {
                                "white_space_config": {
                                    "max_tokens_per_chunk": cfg.chunk_max_tokens,
                                    "max_overlap_tokens": cfg.chunk_overlap_tokens,
                                }
                            },
                        },
                    )
                    self._wait(op)
                    return
                except Exception as exc:  
                    if attempt == cfg.max_retries:
                        raise
                    log.warning("upload of %s failed (%s), retry %d", filename, exc, attempt + 1)
                    delay = cfg.backoff_base_s * 2**attempt
                    time.sleep(delay + random.uniform(0, delay * 0.5))  # jitter: threads don't retry in lockstep

    def delete(self, doc_name: str) -> None:
        self._client.file_search_stores.documents.delete(
            name=doc_name, config={"force": True}
        )

    def _wait(self, op) -> None:
        deadline = time.monotonic() + self._cfg.upload_timeout_s
        while not op.done:
            if time.monotonic() > deadline:
                raise TimeoutError("indexing did not finish in time")
            time.sleep(self._cfg.upload_poll_s)
            op = self._client.operations.get(op)
        if getattr(op, "error", None):
            raise RuntimeError(f"indexing failed: {op.error}")
