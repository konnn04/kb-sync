import pytest

from src.config import Config


@pytest.fixture
def cfg():
    return Config(gemini_api_key="k", store_name="fileSearchStores/t", backoff_base_s=0.0)


def make_article(id=1, title="T", body="<p>hello</p>", **extra):
    return {
        "id": id,
        "title": title,
        "html_url": f"https://support.example.com/hc/en-us/articles/{id}-T",
        "body": body,
        "updated_at": "2026-01-01T00:00:00Z",
        **extra,
    }
