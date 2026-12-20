from dataclasses import replace

import pytest

from src.models import RemoteDoc
from src.sync import estimate_chunks, prepare, sync
from tests.conftest import make_article


class FakeStore:
    def __init__(self, fail_upload_for=()):
        self.docs: dict[str, str] = {}  # doc name -> display name
        self.fail_upload_for = set(fail_upload_for)

    def list_documents(self):
        return [RemoteDoc(name=n, display_name=d) for n, d in self.docs.items()]

    def upload(self, filename, markdown):
        if filename.split("-")[0] in self.fail_upload_for:
            raise RuntimeError("boom")
        self.docs[f"docs/{filename}"] = filename

    def delete(self, doc_name):
        del self.docs[doc_name]


def run(articles, store, cfg, full=True):
    return sync(prepare(articles), store, cfg, full_scrape=full)


def test_first_run_adds_everything(cfg):
    store = FakeStore()
    stats = run([make_article(1), make_article(2)], store, cfg)
    assert (stats.added, stats.updated, stats.skipped) == (2, 0, 0)
    assert len(store.docs) == 2


def test_second_run_is_idempotent(cfg):
    store, articles = FakeStore(), [make_article(1), make_article(2)]
    run(articles, store, cfg)
    stats = run(articles, store, cfg)
    assert (stats.added, stats.updated, stats.skipped) == (0, 0, 2)


def test_changed_body_updates_and_removes_old_version(cfg):
    store = FakeStore()
    run([make_article(1, body="<p>old</p>")], store, cfg)
    stats = run([make_article(1, body="<p>new</p>")], store, cfg)
    assert (stats.added, stats.updated, stats.skipped) == (0, 1, 0)
    assert len(store.docs) == 1  # old version gone, no duplicates


def test_metadata_only_change_is_skipped(cfg):
    # votes/position etc. never reach `prepare`, so they cannot change the hash
    store = FakeStore()
    run([make_article(1)], store, cfg)
    stats = run([make_article(1, vote_sum=50, position=3)], store, cfg)
    assert stats.skipped == 1 and stats.updated == 0


def test_removed_article_is_deleted_on_full_scrape(cfg):
    store = FakeStore()
    run([make_article(1), make_article(2)], store, cfg)
    stats = run([make_article(1)], store, cfg)
    assert stats.removed == 1 and len(store.docs) == 1


def test_partial_scrape_never_deletes(cfg):
    store = FakeStore()
    run([make_article(1), make_article(2)], store, cfg)
    stats = run([make_article(1)], store, replace(cfg, max_articles=1), full=False)
    assert stats.removed == 0 and len(store.docs) == 2


def test_empty_scrape_is_refused(cfg):
    store = FakeStore()
    run([make_article(1)], store, cfg)
    with pytest.raises(ValueError):
        run([], store, cfg)
    assert len(store.docs) == 1


def test_foreign_documents_are_left_alone(cfg):
    store = FakeStore()
    store.docs["docs/other"] = "somebody-elses-file.pdf"
    run([make_article(1)], store, cfg)
    assert "docs/other" in store.docs


def test_leftover_duplicate_version_is_cleaned_up(cfg):
    store = FakeStore()
    run([make_article(1, body="<p>a</p>")], store, cfg)
    store.docs["docs/1-aaaaaaaaaaaa.md"] = "1-aaaaaaaaaaaa.md"  # stale leftover
    stats = run([make_article(1, body="<p>a</p>")], store, cfg)
    assert stats.skipped == 1 and len(store.docs) == 1


def test_one_failed_upload_does_not_stop_the_rest(cfg):
    store = FakeStore(fail_upload_for={"1"})
    stats = run([make_article(1), make_article(2)], store, cfg)
    assert stats.failed == 1 and stats.added == 1


def test_estimate_chunks():
    assert estimate_chunks("word " * 10, 300, 40) == 1
    assert estimate_chunks("word " * 1000, 300, 40) > 1


def test_parallel_upload_counts_are_correct(cfg):
    cfg = replace(cfg, upload_workers=4)
    store = FakeStore(fail_upload_for={"7"})
    articles = [make_article(i) for i in range(1, 21)]
    stats = run(articles, store, cfg)
    assert (stats.added, stats.failed) == (19, 1)
    assert len(store.docs) == 19
