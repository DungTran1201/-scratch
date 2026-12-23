"""Background scraping worker with cancel, retry, and realtime event publishing."""

from __future__ import annotations

import logging
import threading
import time
from collections.abc import Callable
from typing import Any

from object_scraper.common.errors import (
    BlockedError,
    BrowserProfileLockError,
    PermanentError,
    TransientError,
    UrlValidationError,
)
from object_scraper.domain.enums import ErrorType, ItemStatus, JobStatus
from object_scraper.domain.interfaces import BrowserFetcherProtocol, HtmlParserProtocol
from object_scraper.domain.normalization import normalize_product_draft
from object_scraper.infrastructure.database.repositories import JobRepository, ProductRepository

logger = logging.getLogger("object_scraper.worker")

EventCallback = Callable[[str, dict[str, Any]], None]


class ScrapingWorker:
    """Executes scraping jobs sequentially in a background thread off HTTP request threads."""

    def __init__(
        self,
        *,
        job_repo: JobRepository,
        product_repo: ProductRepository,
        scraper: BrowserFetcherProtocol,
        parser: HtmlParserProtocol,
        max_retries: int = 2,
        domain_delay_seconds: float = 1.0,
        nav_timeout_ms: int = 30000,
        event_callback: EventCallback | None = None,
    ) -> None:
        self.job_repo = job_repo
        self.product_repo = product_repo
        self.scraper = scraper
        self.parser = parser
        self.max_retries = max_retries
        self.domain_delay_seconds = domain_delay_seconds
        self.nav_timeout_ms = nav_timeout_ms
        self._event_callback = event_callback
        self._lock = threading.Lock()
        self._threads: dict[int, threading.Thread] = {}
        self._cancel_events: dict[int, threading.Event] = {}

    def _emit(self, event_type: str, payload: dict[str, Any]) -> None:
        if self._event_callback is None:
            return
        try:
            self._event_callback(event_type, payload)
        except Exception as exc:  # pragma: no cover - monitoring must never break scraping
            logger.debug("Event emit failed for %s: %s", event_type, exc)

    def is_job_active(self, job_id: int) -> bool:
        with self._lock:
            thread = self._threads.get(job_id)
            return thread is not None and thread.is_alive()

    def start_job(self, job_id: int) -> bool:
        """Spawn a background thread for job_id if not already running."""
        with self._lock:
            existing = self._threads.get(job_id)
            if existing is not None and existing.is_alive():
                return False
            cancel_event = threading.Event()
            self._cancel_events[job_id] = cancel_event
            thread = threading.Thread(
                target=self._run_job,
                args=(job_id, cancel_event),
                name=f"scrape-job-{job_id}",
                daemon=True,
            )
            self._threads[job_id] = thread
            thread.start()
            return True

    def request_cancel(self, job_id: int) -> None:
        with self._lock:
            ev = self._cancel_events.get(job_id)
            if ev is not None:
                ev.set()
        self.job_repo.cancel_pending_items(job_id)
        self.job_repo.refresh_job_counts(job_id)
        self.job_repo.update_job_status(job_id, JobStatus.CANCELLED, mark_completed=True)
        self.job_repo.add_log(
            "INFO", "worker", f"Cancellation requested for job #{job_id}", job_id=job_id
        )
        self._emit(
            "scraping.job.failed",
            {"job_id": job_id, "status": JobStatus.CANCELLED.value, "reason": "cancelled"},
        )

    def wait_for_job(self, job_id: int, timeout: float = 60.0) -> bool:
        with self._lock:
            thread = self._threads.get(job_id)
        if thread is None:
            return True
        thread.join(timeout=timeout)
        return not thread.is_alive()

    def _run_job(self, job_id: int, cancel_event: threading.Event) -> None:
        try:
            self.job_repo.update_job_status(job_id, JobStatus.RUNNING, mark_started=True)
            self.job_repo.add_log(
                "INFO", "worker", f"Started scraping job #{job_id}", job_id=job_id
            )
            job_start = self.job_repo.get_job(job_id)
            self._emit(
                "scraping.job.started",
                {
                    "job_id": job_id,
                    "status": JobStatus.RUNNING.value,
                    "total_items": job_start.total_items if job_start else 0,
                },
            )

            items = [
                it
                for it in self.job_repo.list_job_items(job_id)
                if it.status == ItemStatus.PENDING.value
            ]
            for idx, item in enumerate(items):
                if cancel_event.is_set():
                    self.job_repo.cancel_pending_items(job_id)
                    self.job_repo.refresh_job_counts(job_id)
                    self.job_repo.update_job_status(
                        job_id, JobStatus.CANCELLED, mark_completed=True
                    )
                    return

                self.job_repo.update_job_status(
                    job_id, JobStatus.RUNNING, current_url=item.initial_url
                )
                self._emit(
                    "scraping.job.progress",
                    {
                        "job_id": job_id,
                        "status": JobStatus.RUNNING.value,
                        "current_url": item.initial_url,
                        "index": idx + 1,
                        "total_items": len(items),
                    },
                )
                self._process_item(job_id, item.id, item.initial_url, cancel_event)
                self.job_repo.refresh_job_counts(job_id)
                snap = self.job_repo.get_job(job_id)
                if snap is not None:
                    self._emit(
                        "scraping.job.progress",
                        {
                            "job_id": job_id,
                            "status": snap.status,
                            "current_url": item.initial_url,
                            "completed_items": snap.completed_items,
                            "failed_items": snap.failed_items,
                            "total_items": snap.total_items,
                        },
                    )

                if (
                    idx < len(items) - 1
                    and self.domain_delay_seconds > 0
                    and not cancel_event.is_set()
                ):
                    time.sleep(self.domain_delay_seconds)

            if cancel_event.is_set():
                return

            self.job_repo.refresh_job_counts(job_id)
            updated_job = self.job_repo.get_job(job_id)
            if updated_job is None:
                return
            if updated_job.completed_items == 0 and updated_job.failed_items > 0:
                final_status = JobStatus.FAILED
                summary = f"All {updated_job.failed_items} URL(s) failed."
                ev_name = "scraping.job.failed"
            else:
                final_status = JobStatus.COMPLETED
                suffix = (
                    f" ({updated_job.failed_items} failed/blocked)."
                    if updated_job.failed_items
                    else "."
                )
                summary = (
                    f"Completed {updated_job.completed_items}/{updated_job.total_items}"
                    f" URL(s){suffix}"
                )
                ev_name = "scraping.job.completed"
            self.job_repo.update_job_status(
                job_id, final_status, error_summary=summary, mark_completed=True
            )
            self.job_repo.add_log("INFO", "worker", f"Job #{job_id}: {summary}", job_id=job_id)
            self._emit(
                ev_name,
                {
                    "job_id": job_id,
                    "status": final_status.value,
                    "completed_items": updated_job.completed_items,
                    "failed_items": updated_job.failed_items,
                    "total_items": updated_job.total_items,
                    "summary": summary,
                },
            )
        except Exception as exc:
            logger.exception("Fatal worker error in job #%s", job_id)
            self.job_repo.add_log("ERROR", "worker", f"Fatal job error: {exc}", job_id=job_id)
            self.job_repo.refresh_job_counts(job_id)
            self.job_repo.update_job_status(
                job_id, JobStatus.FAILED, error_summary=str(exc), mark_completed=True
            )
            self._emit(
                "scraping.job.failed",
                {"job_id": job_id, "status": JobStatus.FAILED.value, "summary": str(exc)},
            )

    def _process_item(
        self,
        job_id: int,
        item_id: int,
        initial_url: str,
        cancel_event: threading.Event,
    ) -> None:
        max_attempts = max(1, self.max_retries + 1)
        for attempt in range(1, max_attempts + 1):
            if cancel_event.is_set():
                return
            self.job_repo.mark_item_running(item_id)
            self.job_repo.add_log(
                "INFO",
                "scraper",
                f"Attempt {attempt}/{max_attempts}: navigating to {initial_url}",
                job_id=job_id,
                item_id=item_id,
            )
            try:
                fetched = self.scraper.fetch_url(initial_url, timeout_ms=self.nav_timeout_ms)
                draft = self.parser.parse(
                    fetched.html,
                    initial_url=fetched.initial_url,
                    final_url=fetched.final_url,
                    http_status=fetched.http_status,
                )
                normalized = normalize_product_draft(draft)
                product_id, inserted = self.product_repo.upsert_product(normalized)
                self.job_repo.save_scraping_result(
                    item_id, product_id, draft, normalized.scraping_status.value
                )
                self.job_repo.mark_item_finished(
                    item_id,
                    ItemStatus.COMPLETED,
                    final_url=fetched.final_url,
                    product_key=normalized.product_key,
                    http_status=fetched.http_status,
                )
                verb = "Created" if inserted else "Updated"
                self.job_repo.add_log(
                    "INFO",
                    "scraper",
                    f"{verb} product '{normalized.product_name or '(untitled)'}' "
                    f"[{normalized.scraping_status.value}] -> {fetched.final_url}",
                    job_id=job_id,
                    item_id=item_id,
                )
                return
            except BlockedError as exc:
                self.job_repo.mark_item_finished(
                    item_id,
                    ItemStatus.BLOCKED,
                    error_type=ErrorType.BLOCKED.value,
                    error_message=str(exc),
                )
                self.job_repo.add_log(
                    "WARNING", "scraper", str(exc), job_id=job_id, item_id=item_id
                )
                return
            except (UrlValidationError, PermanentError) as exc:
                self.job_repo.mark_item_finished(
                    item_id,
                    ItemStatus.FAILED,
                    error_type=ErrorType.PERMANENT.value,
                    error_message=str(exc),
                )
                self.job_repo.add_log("ERROR", "scraper", str(exc), job_id=job_id, item_id=item_id)
                return
            except (TransientError, BrowserProfileLockError) as exc:
                if attempt < max_attempts and not cancel_event.is_set():
                    backoff = min(5.0, 0.5 * (2 ** (attempt - 1)))
                    self.job_repo.add_log(
                        "WARNING",
                        "scraper",
                        f"Transient error ({exc}); retrying in {backoff:.1f}s",
                        job_id=job_id,
                        item_id=item_id,
                    )
                    time.sleep(backoff)
                    continue
                self.job_repo.mark_item_finished(
                    item_id,
                    ItemStatus.FAILED,
                    error_type=ErrorType.TRANSIENT.value,
                    error_message=str(exc),
                )
                self.job_repo.add_log("ERROR", "scraper", str(exc), job_id=job_id, item_id=item_id)
                return
            except Exception as exc:
                self.job_repo.mark_item_finished(
                    item_id,
                    ItemStatus.FAILED,
                    error_type=ErrorType.PERMANENT.value,
                    error_message=str(exc),
                )
                self.job_repo.add_log(
                    "ERROR",
                    "scraper",
                    f"Unexpected error: {exc}",
                    job_id=job_id,
                    item_id=item_id,
                )
                return
