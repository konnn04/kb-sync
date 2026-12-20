import logging
import math
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Protocol

from .config import Config
from .converter import build_markdown, slug
from .hashing import content_hash, normalize
from .models import Item, RemoteDoc, Stats

log = logging.getLogger(__name__)

FILENAME_RE = re.compile(r"^(?P<id>\d+)-(?P<hash>[0-9a-f]{12})\.md$")


class Store(Protocol):
    def list_documents(self) -> list[RemoteDoc]: ...
    def upload(self, filename: str, markdown: str) -> None: ...
    def delete(self, doc_name: str) -> None: ...


def prepare(articles: list[dict]) -> list[Item]:
    items: dict[int, Item] = {}
    for article in articles:
        markdown = normalize(build_markdown(article))
        items[article["id"]] = Item(
            article_id=article["id"],
            slug=slug(article),
            markdown=markdown,
            hash=content_hash(markdown),
        )
    return list(items.values())


def estimate_chunks(markdown: str, max_tokens: int, overlap: int) -> int:
    words = len(markdown.split())
    step = max(max_tokens - overlap, 1)
    return max(1, math.ceil(max(words - overlap, 1) / step))


def _index_remote(docs: list[RemoteDoc]) -> dict[int, list[tuple[str, RemoteDoc]]]:
    index: dict[int, list[tuple[str, RemoteDoc]]] = {}
    for doc in docs:
        match = FILENAME_RE.match(doc.display_name)
        if match:
            index.setdefault(int(match["id"]), []).append((match["hash"], doc))
    return index


def _sync_one(item: Item, existing: list[tuple[str, RemoteDoc]], store: Store, cfg: Config) -> str:
    """Upload one changed article, then delete its stale versions. Returns 'added' or 'updated'."""
    stale = [d for h, d in existing if h != item.hash]
    store.upload(item.filename, item.markdown)
    for doc in stale:
        store.delete(doc.name)
    return "updated" if existing else "added"


def sync(items: list[Item], store: Store, cfg: Config, full_scrape: bool) -> Stats:
    if not items:
        raise ValueError("no articles to sync; refusing to continue")

    stats = Stats()
    remote = _index_remote(store.list_documents())
    seen: set[int] = set()
    todo: list[Item] = []

    for item in items:
        seen.add(item.article_id)
        existing = remote.get(item.article_id, [])
        if any(h == item.hash for h, _ in existing):
            stats.skipped += 1
            # drop leftover older versions, if any
            for h, doc in existing:
                if h != item.hash:
                    try:
                        store.delete(doc.name)
                    except Exception:
                        log.exception("failed to delete stale version of article %s", item.article_id)
                        stats.failed += 1
        else:
            todo.append(item)

    # Workers only call the store; counters are updated here on the main thread (no locks needed).
    with ThreadPoolExecutor(max_workers=max(cfg.upload_workers, 1)) as pool:
        futures = {
            pool.submit(_sync_one, item, remote.get(item.article_id, []), store, cfg): item
            for item in todo
        }
        for future in as_completed(futures):
            item = futures[future]
            try:
                outcome = future.result()
            except Exception:
                log.exception("failed to sync article %s", item.article_id)
                stats.failed += 1
                continue
            if outcome == "added":
                stats.added += 1
            else:
                stats.updated += 1
            stats.chunks_estimated += estimate_chunks(
                item.markdown, cfg.chunk_max_tokens, cfg.chunk_overlap_tokens
            )

    if full_scrape: 
        for article_id, existing in remote.items():
            if article_id in seen:
                continue
            try:
                for _, doc in existing:
                    store.delete(doc.name)
                stats.removed += 1
            except Exception:
                log.exception("failed to remove article %s", article_id)
                stats.failed += 1
    return stats
