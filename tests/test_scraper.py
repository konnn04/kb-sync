import httpx
import pytest

from src import scraper
from src.scraper import fetch_articles
from tests.conftest import make_article


def _client(handler):
    return httpx.Client(transport=httpx.MockTransport(handler))


def _page(articles, next_page=None):
    return httpx.Response(200, json={"articles": articles, "next_page": next_page})


def test_follows_next_page_and_skips_drafts(cfg):
    pages = {
        "1": _page([make_article(1), make_article(2, draft=True)], "https://x/api?page=2"),
        "2": _page([make_article(3)], None),
    }

    def handler(request):
        return pages["2" if "page=2" in str(request.url) else "1"]

    articles = fetch_articles(cfg, _client(handler))
    assert [a["id"] for a in articles] == [1, 3]


def test_keeps_only_needed_fields(cfg):
    client = _client(lambda r: _page([make_article(1, vote_sum=99)]))
    assert "vote_sum" not in fetch_articles(cfg, client)[0]


def test_respects_max_articles(cfg):
    from dataclasses import replace

    client = _client(lambda r: _page([make_article(i) for i in range(1, 6)], "https://x/next"))
    assert len(fetch_articles(replace(cfg, max_articles=3), client)) == 3


def test_retries_on_429_then_succeeds(cfg, monkeypatch):
    monkeypatch.setattr(scraper.time, "sleep", lambda s: None)
    calls = {"n": 0}

    def handler(request):
        calls["n"] += 1
        return httpx.Response(429) if calls["n"] < 3 else _page([make_article(1)])

    assert len(fetch_articles(cfg, _client(handler))) == 1
    assert calls["n"] == 3


def test_gives_up_after_max_retries(cfg, monkeypatch):
    monkeypatch.setattr(scraper.time, "sleep", lambda s: None)
    with pytest.raises(httpx.HTTPStatusError):
        fetch_articles(cfg, _client(lambda r: httpx.Response(503)))
