import argparse
import logging
import sys
import time
from pathlib import Path

from src.config import ConfigError, load_config
from src.scraper import fetch_articles
from src.store import GeminiStore
from src.sync import prepare, sync

log = logging.getLogger("main")


def save_local_copies(items, out_dir: str) -> None:
    path = Path(out_dir)
    path.mkdir(parents=True, exist_ok=True)
    for item in items:
        (path / f"{item.slug}.md").write_text(item.markdown, encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="OptiSigns scraper & sync")
    parser.add_argument(
        "--scrape-only",
        action="store_true",
        help="Chỉ scrape và lưu bản sao local, không sync lên Gemini store.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    logging.basicConfig(
        level=logging.INFO,
        stream=sys.stdout,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    try:
        cfg = load_config()
    except ConfigError as exc:
        log.error("%s", exc)
        return 2

    started = time.monotonic()
    items = prepare(fetch_articles(cfg))

    if args.scrape_only:
        if not cfg.output_dir:
            log.warning(
                "--scrape-only được bật nhưng output_dir chưa cấu hình; "
                "sẽ không lưu bản sao local."
            )
        else:
            save_local_copies(items, cfg.output_dir)
        log.info(
            "SCRAPE-ONLY SUMMARY articles=%d duration_s=%.1f",
            len(items),
            time.monotonic() - started,
        )
        return 0

    if cfg.output_dir:
        save_local_copies(items, cfg.output_dir)

    stats = sync(items, GeminiStore(cfg), cfg, full_scrape=cfg.max_articles == 0)
    log.info(
        "SUMMARY articles=%d added=%d updated=%d skipped=%d removed=%d failed=%d "
        "chunks_estimated=%d duration_s=%.1f",
        len(items), stats.added, stats.updated, stats.skipped, stats.removed,
        stats.failed, stats.chunks_estimated, time.monotonic() - started,
    )
    return 1 if stats.failed else 0


if __name__ == "__main__":
    sys.exit(main())