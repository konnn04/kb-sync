import pytest

from src.config import ConfigError, load_config


def test_missing_api_key_raises(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setenv("FILE_SEARCH_STORE_NAME", "fileSearchStores/x")
    with pytest.raises(ConfigError, match="GEMINI_API_KEY"):
        load_config()


def test_bad_integer_raises(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    monkeypatch.setenv("FILE_SEARCH_STORE_NAME", "fileSearchStores/x")
    monkeypatch.setenv("MAX_ARTICLES", "abc")
    with pytest.raises(ConfigError, match="MAX_ARTICLES"):
        load_config()


def test_defaults_and_overrides(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    monkeypatch.setenv("FILE_SEARCH_STORE_NAME", "fileSearchStores/x")
    monkeypatch.setenv("MAX_ARTICLES", "30")
    cfg = load_config()
    assert cfg.max_articles == 30 and cfg.chunk_max_tokens == 300
