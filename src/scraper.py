import logging
import time

import httpx

from .config import Config

log = logging.getLogger(__name__)

FIELDS = ("id", "title", "html_url", "body", "updated_at")
RETRYABLE = {429, 500, 502, 503, 504}


def _delay(cfg: Config, attempt: int, retry_after: str | None) -> float:
    if retry_after:
        try:
            return float(retry_after)
        except ValueError:
            pass  # Retry-After may be an HTTP date; fall back to backoff
    return cfg.backoff_base_s * 2**attempt


def _get_json(client: httpx.Client, url: str, cfg: Config) -> dict:
    for attempt in range(cfg.max_retries + 1):
        last = attempt == cfg.max_retries
        try:
            resp = client.get(url)
        except httpx.TransportError as exc:
            if last:
                raise
            log.warning("network error (%s), retry %d", exc, attempt + 1)
            time.sleep(_delay(cfg, attempt, None))
            continue
        if resp.status_code in RETRYABLE and not last:
            log.warning("HTTP %d from Zendesk, retry %d", resp.status_code, attempt + 1)
            time.sleep(_delay(cfg, attempt, resp.headers.get("Retry-After")))
            continue
        resp.raise_for_status()
        return resp.json()
    raise RuntimeError("unreachable")


def fetch_articles(cfg: Config, client: httpx.Client | None = None) -> list[dict]:
    """Return non-draft articles, following `next_page` until it is null."""
    url = (
        f"{cfg.zendesk_base_url}/api/v2/help_center/{cfg.locale}"
        f"/articles.json?per_page={cfg.per_page}"
    )
    own_client = client is None
    client = client or httpx.Client(
        timeout=cfg.request_timeout_s, headers={"User-Agent": "kb-sync/1.0"}
    )
    articles: list[dict] = []
    try:
        while url:
            data = _get_json(client, url, cfg)
            for article in data["articles"]:
                if article.get("draft"):
                    continue
                articles.append({k: article.get(k) for k in FIELDS})
            if cfg.max_articles and len(articles) >= cfg.max_articles:
                return articles[: cfg.max_articles]
            url = data.get("next_page")
    finally:
        if own_client:
            client.close()
    log.info("scraped %d articles", len(articles))
    return articles
