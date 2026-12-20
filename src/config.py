import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()  


class ConfigError(RuntimeError):
    pass


def _required(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise ConfigError(f"Missing required environment variable: {name}")
    return value


def _int(name: str, default: int) -> int:
    raw = os.getenv(name, "").strip()
    try:
        return int(raw) if raw else default
    except ValueError as exc:
        raise ConfigError(f"{name} must be an integer, got {raw!r}") from exc


@dataclass(frozen=True)
class Config:
    gemini_api_key: str
    store_name: str
    gemini_model: str = "gemini-flash-lite-latest"
    zendesk_base_url: str = "https://support.optisigns.com"
    locale: str = "en-us"
    per_page: int = 100
    max_articles: int = 0  
    output_dir: str = "out"  # local <slug>.md copies; empty string disables
    chunk_max_tokens: int = 300
    chunk_overlap_tokens: int = 40
    request_timeout_s: float = 30.0
    max_retries: int = 4
    backoff_base_s: float = 1.5
    upload_poll_s: float = 3.0
    upload_workers: int = 3
    upload_timeout_s: float = 300.0


def load_config() -> Config:
    defaults = Config(gemini_api_key="", store_name="")
    return Config(
        gemini_api_key=_required("GEMINI_API_KEY"),
        store_name=_required("FILE_SEARCH_STORE_NAME"),
        gemini_model=os.getenv("GEMINI_MODEL", defaults.gemini_model),
        zendesk_base_url=os.getenv("ZENDESK_BASE_URL", defaults.zendesk_base_url).rstrip("/"),
        locale=os.getenv("ZENDESK_LOCALE", defaults.locale),
        max_articles=_int("MAX_ARTICLES", defaults.max_articles),
        output_dir=os.getenv("OUTPUT_DIR", defaults.output_dir),
        upload_workers=_int("UPLOAD_WORKERS", defaults.upload_workers),
        chunk_max_tokens=_int("CHUNK_MAX_TOKENS", defaults.chunk_max_tokens),
        chunk_overlap_tokens=_int("CHUNK_OVERLAP_TOKENS", defaults.chunk_overlap_tokens),
    )
