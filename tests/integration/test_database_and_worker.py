"""Integration tests for SQLite WAL persistence, migrations, worker, retry, cancel, and recovery."""

from __future__ import annotations

import threading
import time
from pathlib import Path

import pytest
from sqlalchemy import text

from object_scraper.common.errors import BlockedError, PermanentError, TransientError
from object_scraper.domain.enums import ItemStatus, JobStatus
from object_scraper.domain.models import PageFetchResult
from object_scraper.infrastructure.database.connection import DatabaseManager
from object_scraper.infrastructure.database.repositories import (
    AppConfigRepository,
    JobRepository,
    ProductRepository,
    SyncHistoryRepository,
)
from object_scraper.infrastructure.parsers.html_parser import HtmlProductParser
from object_scraper.workers.scraping_worker import ScrapingWorker

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"


class _FakeFetcher:
    def __init__(self, behavior: dict[str, object]) -> None:
        self.behavior = behavior
        self.calls: list[str] = []

    def fetch_url(self, url: str, *, timeout_ms: int) -> PageFetchResult:
        self.calls.append(url)
        action = self.behavior.get(url)
        if isinstance(action, Exception):
            raise action
        if callable(action):
            return action(url)  # type: ignore[no-any-return]
        html = (FIXTURES / "product_jsonld.html").read_text(encoding="utf-8")
        return PageFetchResult(
            initial_url=url,
            final_url=url + "/final",
            http_status=200,
            html=html,
            page_title="Ghế Công Thái Học X1",
        )


@pytest.mark.integration
def test_sqlite_migrations_idempotent_wal_and_worker_retry_rules(tmp_path: Path) -> None:
    db_path = tmp_path / "test_os.db"
    db = DatabaseManager(db_path)
    db.initialize()
    # Second init must remain idempotent
    db.initialize()

    with db.session() as sess:
        mode = sess.execute(text("PRAGMA journal_mode;")).scalar_one()
        fk = sess.execute(text("PRAGMA foreign_keys;")).scalar_one()
    assert str(mode).lower() == "wal"
    assert int(fk) == 1

    product_repo = ProductRepository(db)
    job_repo = JobRepository(db)
    sync_repo = SyncHistoryRepository(db)
    cfg_repo = AppConfigRepository(db)

    cfg_repo.set("browser_profile", {"profile_name": "Test"})
    assert cfg_repo.get("browser_profile")["profile_name"] == "Test"
    sync_id = sync_repo.record_sync(
        spreadsheet_id="s1",
        worksheet_name="Products",
        sync_mode="IDEMPOTENT_UPSERT",
        total_candidates=1,
        inserted_count=1,
        updated_count=0,
        skipped_count=0,
        failed_count=0,
        status="SUCCESS",
    )
    assert sync_id > 0

    fetcher = _FakeFetcher(
        {
            "https://shop.test/ok": "ok",
            "https://shop.test/transient": TransientError("HTTP 503"),
            "https://shop.test/perm": PermanentError("HTTP 404"),
            "https://shop.test/captcha": BlockedError("CAPTCHA detected"),
        }
    )
    worker = ScrapingWorker(
        job_repo=job_repo,
        product_repo=product_repo,
        scraper=fetcher,
        parser=HtmlProductParser(),
        max_retries=1,
        domain_delay_seconds=0.0,
    )
    job_id = job_repo.create_job(
        [
            "https://shop.test/ok",
            "https://shop.test/transient",
            "https://shop.test/perm",
            "https://shop.test/captcha",
        ]
    )
    worker.start_job(job_id)
    assert worker.wait_for_job(job_id, timeout=15.0) is True

    job = job_repo.get_job(job_id)
    assert job is not None
    assert job.status == JobStatus.COMPLETED.value
    assert job.completed_items == 1
    assert job.failed_items == 3

    items = {it.initial_url: it for it in job_repo.list_job_items(job_id)}
    assert items["https://shop.test/ok"].final_url == "https://shop.test/ok/final"
    assert items["https://shop.test/transient"].error_type == "transient"
    assert items["https://shop.test/transient"].attempts == 2
    assert items["https://shop.test/perm"].error_type == "permanent"
    assert items["https://shop.test/perm"].attempts == 1
    assert items["https://shop.test/captcha"].status == ItemStatus.BLOCKED.value

    # Default retry resets ONLY transient failed item (never blocked or permanent!)
    reset_cnt = job_repo.reset_items_for_retry(job_id, include_permanent=False)
    assert reset_cnt == 1
    after_reset = {it.initial_url: it for it in job_repo.list_job_items(job_id)}
    assert after_reset["https://shop.test/transient"].status == ItemStatus.PENDING.value
    assert after_reset["https://shop.test/perm"].status == ItemStatus.FAILED.value
    assert after_reset["https://shop.test/captcha"].status == ItemStatus.BLOCKED.value

    # Re-running the same URL updates existing product instead of duplicating
    fetcher.behavior["https://shop.test/ok"] = "ok"
    job2 = job_repo.create_job(["https://shop.test/ok"])
    worker.start_job(job2)
    assert worker.wait_for_job(job2, timeout=10.0) is True
    assert product_repo.count_products() == 1

    # Delete product removes record cleanly
    items_list, total = product_repo.list_products()
    assert total == 1
    assert product_repo.delete_product(items_list[0].id) is True
    assert product_repo.delete_product(items_list[0].id) is False
    assert product_repo.count_products() == 0


@pytest.mark.integration
def test_worker_cancel_and_startup_recovery(tmp_path: Path) -> None:
    db = DatabaseManager(tmp_path / "cancel.db")
    db.initialize()
    product_repo = ProductRepository(db)
    job_repo = JobRepository(db)

    entered = threading.Event()

    def _slow(url: str) -> PageFetchResult:
        entered.set()
        time.sleep(0.6)
        return PageFetchResult(url, url, 200, "<html><title>Slow</title></html>")

    worker = ScrapingWorker(
        job_repo=job_repo,
        product_repo=product_repo,
        scraper=_FakeFetcher({"https://shop.test/1": _slow, "https://shop.test/2": _slow}),
        parser=HtmlProductParser(),
        max_retries=0,
        domain_delay_seconds=0.0,
    )
    job_id = job_repo.create_job(["https://shop.test/1", "https://shop.test/2"])
    worker.start_job(job_id)
    assert entered.wait(timeout=5.0)
    worker.request_cancel(job_id)
    assert worker.wait_for_job(job_id, timeout=10.0) is True
    job = job_repo.get_job(job_id)
    assert job is not None
    assert job.status == JobStatus.CANCELLED.value

    # Simulate crash recovery on stuck RUNNING job
    stuck = job_repo.create_job(["https://shop.test/stuck"])
    job_repo.update_job_status(stuck, JobStatus.RUNNING, mark_started=True)
    recovered = db.recover_interrupted_jobs()
    assert recovered == 1
    stuck_after = job_repo.get_job(stuck)
    assert stuck_after is not None
    assert stuck_after.status == JobStatus.FAILED.value
