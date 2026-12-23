"""Application service facades keeping Presentation cleanly decoupled from infrastructure."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from object_scraper.application.dto import JobSnapshotDTO
from object_scraper.common.errors import SheetsError, SheetsNotConfiguredError, UrlValidationError
from object_scraper.common.time_utils import utc_now_iso
from object_scraper.common.url_guard import validate_scrape_url
from object_scraper.config.settings import AppSettings, load_settings
from object_scraper.domain.entities import (
    JobLogEntity,
    ProductEntity,
    ScrapingJobEntity,
    SyncHistoryEntity,
)
from object_scraper.domain.enums import SyncStatus
from object_scraper.domain.models import BrowserHealth, SyncResult
from object_scraper.infrastructure.browser import BrowserManager
from object_scraper.infrastructure.database.connection import DatabaseManager
from object_scraper.infrastructure.database.repositories import (
    AppConfigRepository,
    JobRepository,
    ProductRepository,
    SyncHistoryRepository,
)
from object_scraper.infrastructure.exporters.export_service import DataExporter
from object_scraper.infrastructure.integrations.google_sheets.sheets_client import (
    GoogleSheetsClient,
)
from object_scraper.infrastructure.parsers.html_parser import HtmlProductParser
from object_scraper.infrastructure.scraping.playwright_scraper import PlaywrightScraper
from object_scraper.monitoring.logging_setup import configure_logging
from object_scraper.workers.scraping_worker import ScrapingWorker


class BrowserService:
    """High-level control over the single persistent Google Chrome Stable automation session."""

    def __init__(
        self,
        browser_manager: BrowserManager,
        config_repo: AppConfigRepository,
        *,
        event_callback: Callable[[str, dict[str, Any]], None] | None = None,
    ) -> None:
        self._bm = browser_manager
        self._config_repo = config_repo
        self._event_callback = event_callback

    def _emit_status(self, health: BrowserHealth) -> None:
        if self._event_callback is not None:
            self._event_callback(
                "browser.status.changed",
                {
                    "status": health.status.value,
                    "browser_name": health.browser_name,
                    "profile_name": health.profile_name,
                    "profile_path": health.profile_path,
                    "verified_profile_path": health.verified_profile_path,
                    "active_context": health.active_context,
                    "profile_locked": health.profile_locked,
                    "lock_state": health.lock_state.value,
                    "sandbox_enabled": health.sandbox_enabled,
                },
            )

    def get_config(self) -> dict[str, Any]:
        info = self._bm.get_profile_info()
        return {
            "browser_name": "Google Chrome",
            "profile_name": info.profile_name,
            "profile_path": info.profile_dir,
            "profile_exists": info.exists,
            "profile_locked": info.is_locked,
            "lock_state": info.lock_state.value,
            "lock_reason": info.lock_reason,
            "session_mode": "Persistent",
            "headless": self._bm.headless,
        }

    def list_external_profile_processes(self) -> list[dict[str, Any]]:
        return self._bm.list_external_profile_processes()

    def detect_chrome(self) -> dict[str, Any]:
        try:
            exe = self._bm.detector.detect_executable()
            ver = self._bm.detector.detect_version(exe)
            return {"found": True, "executable_path": str(exe), "version": ver, "error": None}
        except Exception as exc:
            return {"found": False, "executable_path": None, "version": None, "error": str(exc)}

    def initialize_profile(self) -> dict[str, Any]:
        profile_dir = self._bm.profile_manager.ensure_profile_dir()
        info = self._bm.get_profile_info()
        self._config_repo.set(
            "browser_profile",
            {
                "profile_name": info.profile_name,
                "profile_path": str(profile_dir),
                "browser_name": "Google Chrome",
            },
        )
        return {
            "initialized": True,
            "profile_name": info.profile_name,
            "profile_path": str(profile_dir),
            "is_locked": info.is_locked,
            "lock_state": info.lock_state.value,
            "lock_reason": info.lock_reason,
        }

    def get_health(self, *, verify_via_version_page: bool = False) -> BrowserHealth:
        return self._bm.get_health(verify_via_version_page=verify_via_version_page)

    def launch(self, *, verify_via_version_page: bool = True) -> BrowserHealth:
        health = self._bm.launch(verify_via_version_page=verify_via_version_page)
        self._config_repo.set(
            "browser_profile",
            {
                "profile_name": health.profile_name,
                "profile_path": health.profile_path,
                "browser_name": health.browser_name,
                "executable_path": health.executable_path,
                "last_status": health.status.value,
            },
        )
        self._emit_status(health)
        return health

    def close(self) -> BrowserHealth:
        self._bm.close()
        health = self._bm.get_health(verify_via_version_page=False)
        self._emit_status(health)
        return health

    def verify_profile_path(self) -> BrowserHealth:
        health = self._bm.get_health(verify_via_version_page=True)
        self._emit_status(health)
        return health


class ScrapingService:
    """URL validation, job submission, monitoring, cancel, and retry."""

    def __init__(
        self,
        *,
        settings: AppSettings,
        job_repo: JobRepository,
        worker: ScrapingWorker,
        event_callback: Callable[[str, dict[str, Any]], None] | None = None,
    ) -> None:
        self._settings = settings
        self._job_repo = job_repo
        self._worker = worker
        self._event_callback = event_callback

    def validate_urls(self, raw_lines: str) -> tuple[list[str], list[tuple[str, str]]]:
        """Return (valid_unique_urls, list_of_(raw_url, error_message))."""
        valid: list[str] = []
        seen: set[str] = set()
        errors: list[tuple[str, str]] = []
        for line in raw_lines.splitlines():
            candidate = line.strip()
            if not candidate:
                continue
            try:
                checked = validate_scrape_url(
                    candidate,
                    allow_localhost=self._settings.scraper_allow_localhost_for_tests,
                    resolve_dns=False,
                )
            except UrlValidationError as exc:
                errors.append((candidate, str(exc)))
                continue
            if checked not in seen:
                seen.add(checked)
                valid.append(checked)
        return valid, errors

    def create_and_start_job(self, urls: list[str]) -> int:
        if not urls:
            raise UrlValidationError("Provide at least one valid HTTP/HTTPS URL.")
        validated = [
            validate_scrape_url(
                u,
                allow_localhost=self._settings.scraper_allow_localhost_for_tests,
                resolve_dns=False,
            )
            for u in urls
        ]
        job_id = self._job_repo.create_job(validated)
        self._job_repo.add_log(
            "INFO",
            "scraping_service",
            f"Created job #{job_id} with {len(validated)} URL(s).",
            job_id=job_id,
        )
        if self._event_callback is not None:
            self._event_callback(
                "scraping.job.created",
                {"job_id": job_id, "status": "PENDING", "total_items": len(validated)},
            )
        self._worker.start_job(job_id)
        return job_id

    def get_job_snapshot(self, job_id: int) -> JobSnapshotDTO | None:
        job = self._job_repo.get_job(job_id)
        if job is None:
            return None
        return JobSnapshotDTO(
            job=job,
            items=self._job_repo.list_job_items(job_id),
            logs=self._job_repo.list_logs(job_id=job_id, limit=100),
        )

    def list_jobs(self, *, limit: int = 50) -> list[ScrapingJobEntity]:
        return self._job_repo.list_jobs(limit=limit)

    def get_dashboard_metrics(self) -> dict[str, Any]:
        return self._job_repo.get_dashboard_metrics()

    def cancel_job(self, job_id: int) -> None:
        self._worker.request_cancel(job_id)

    def retry_job(self, job_id: int, *, include_permanent: bool = False) -> int:
        reset_count = self._job_repo.reset_items_for_retry(
            job_id, include_permanent=include_permanent
        )
        if reset_count > 0:
            self._worker.start_job(job_id)
        return reset_count

    def wait_for_job(self, job_id: int, timeout: float = 60.0) -> bool:
        return self._worker.wait_for_job(job_id, timeout=timeout)

    def list_logs(
        self,
        *,
        job_id: int | None = None,
        level: str | None = None,
        limit: int = 200,
    ) -> list[JobLogEntity]:
        return self._job_repo.list_logs(job_id=job_id, level=level, limit=limit)


class CatalogService:
    """Product Catalog read/search/filter/pagination facade."""

    def __init__(self, product_repo: ProductRepository) -> None:
        self._repo = product_repo

    def search_products(
        self,
        *,
        search: str = "",
        category: str | None = None,
        status: str | None = None,
        sort_by: str = "updated_at",
        sort_desc: bool = True,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[ProductEntity], int]:
        offset = max(0, (max(1, page) - 1) * page_size)
        return self._repo.list_products(
            search=search,
            category=category,
            status=status,
            sort_by=sort_by,
            sort_desc=sort_desc,
            limit=page_size,
            offset=offset,
        )

    def get_product(self, product_id: int) -> ProductEntity | None:
        return self._repo.get_product_by_id(product_id)

    def delete_product(self, product_id: int) -> bool:
        return self._repo.delete_product(product_id)

    def list_categories(self) -> list[str]:
        return self._repo.list_categories()

    def count_products(self) -> int:
        return self._repo.count_products()


class ExportServiceFacade:
    """Safe CSV/XLSX export facade supporting all MVP export scopes."""

    def __init__(
        self,
        *,
        product_repo: ProductRepository,
        job_repo: JobRepository,
        exporter: DataExporter,
    ) -> None:
        self._product_repo = product_repo
        self._job_repo = job_repo
        self._exporter = exporter

    def export_products_csv(self, product_ids: list[int] | None = None) -> bytes:
        return self._exporter.export_products_csv(
            self._product_repo.list_all_for_export(product_ids)
        )

    def export_images_csv(self, product_ids: list[int] | None = None) -> bytes:
        return self._exporter.export_images_csv(self._product_repo.list_all_for_export(product_ids))

    def export_results_csv(self) -> bytes:
        return self._exporter.export_results_csv(self._job_repo.list_results_for_export())

    def export_jobs_csv(self) -> bytes:
        return self._exporter.export_jobs_csv(self._job_repo.list_jobs(limit=500))

    def export_full_xlsx(self, product_ids: list[int] | None = None) -> bytes:
        products = self._product_repo.list_all_for_export(product_ids)
        results = self._job_repo.list_results_for_export()
        jobs = self._job_repo.list_jobs(limit=500)
        return self._exporter.export_workbook_xlsx(products, results=results, jobs=jobs)


class SheetsService:
    """Optional Google Sheets configuration, testing, batch sync, and history facade."""

    def __init__(
        self,
        *,
        settings: AppSettings,
        product_repo: ProductRepository,
        sync_repo: SyncHistoryRepository,
        config_repo: AppConfigRepository,
        client: GoogleSheetsClient | None = None,
    ) -> None:
        self._settings = settings
        self._product_repo = product_repo
        self._sync_repo = sync_repo
        self._config_repo = config_repo
        self._override_client = client

    def get_config(self) -> dict[str, str]:
        stored = self._config_repo.get("google_sheets", {}) or {}
        return {
            "credentials_path": str(
                stored.get("credentials_path")
                or (
                    str(self._settings.google_credentials_path)
                    if self._settings.google_credentials_path
                    else ""
                )
            ),
            "spreadsheet_id": str(
                stored.get("spreadsheet_id") or self._settings.google_sheets_default_spreadsheet_id
            ),
            "worksheet_name": str(
                stored.get("worksheet_name")
                or self._settings.google_sheets_default_worksheet
                or "Products"
            ),
        }

    def save_config(
        self, *, spreadsheet_id: str, worksheet_name: str, credentials_path: str
    ) -> None:
        # Store only file path reference & sheet IDs — never file contents/private keys.
        self._config_repo.set(
            "google_sheets",
            {
                "spreadsheet_id": spreadsheet_id.strip(),
                "worksheet_name": worksheet_name.strip() or "Products",
                "credentials_path": credentials_path.strip(),
            },
        )

    def _build_client(self, credentials_path: str) -> GoogleSheetsClient:
        if self._override_client is not None:
            return self._override_client
        path_obj = Path(credentials_path.strip()).expanduser() if credentials_path.strip() else None
        return GoogleSheetsClient(credentials_path=path_obj)

    def is_configured(self) -> bool:
        cfg = self.get_config()
        client = self._build_client(cfg["credentials_path"])
        return client.is_configured(cfg["spreadsheet_id"])

    def test_connection(self) -> tuple[bool, str]:
        cfg = self.get_config()
        client = self._build_client(cfg["credentials_path"])
        try:
            msg = client.test_connection(cfg["spreadsheet_id"], cfg["worksheet_name"])
            return True, msg
        except (SheetsNotConfiguredError, SheetsError) as exc:
            return False, str(exc)

    def sync_now(self, *, force: bool = False) -> SyncResult:
        cfg = self.get_config()
        client = self._build_client(cfg["credentials_path"])
        started_at = utc_now_iso()
        sync_mode = "FORCE_FULL" if force else "IDEMPOTENT_UPSERT"
        try:
            products = self._product_repo.list_all_for_export()
            result = client.batch_upsert(
                spreadsheet_id=cfg["spreadsheet_id"],
                worksheet_name=cfg["worksheet_name"],
                products=products,
                force=force,
            )
            self._sync_repo.record_sync(
                spreadsheet_id=result.spreadsheet_id,
                worksheet_name=result.worksheet_name,
                sync_mode=sync_mode,
                total_candidates=result.total_candidates,
                inserted_count=result.inserted_count,
                updated_count=result.updated_count,
                skipped_count=result.skipped_count,
                failed_count=result.failed_count,
                status=result.status,
                started_at=started_at,
            )
            return result
        except SheetsNotConfiguredError as exc:
            return SyncResult(
                status=SyncStatus.NOT_CONFIGURED.value,
                spreadsheet_id=cfg["spreadsheet_id"],
                worksheet_name=cfg["worksheet_name"],
                error_message=str(exc),
            )
        except SheetsError as exc:
            self._sync_repo.record_sync(
                spreadsheet_id=cfg["spreadsheet_id"],
                worksheet_name=cfg["worksheet_name"],
                sync_mode=sync_mode,
                total_candidates=0,
                inserted_count=0,
                updated_count=0,
                skipped_count=0,
                failed_count=1,
                status=SyncStatus.FAILED.value,
                error_message=str(exc),
                started_at=started_at,
            )
            return SyncResult(
                status=SyncStatus.FAILED.value,
                spreadsheet_id=cfg["spreadsheet_id"],
                worksheet_name=cfg["worksheet_name"],
                failed_count=1,
                error_message=str(exc),
            )

    def list_history(self, *, limit: int = 50) -> list[SyncHistoryEntity]:
        return self._sync_repo.list_history(limit=limit)


class AppContainer:
    """Composition root wiring all layers cleanly."""

    def __init__(
        self,
        settings: AppSettings | None = None,
        *,
        event_callback: Callable[[str, dict[str, Any]], None] | None = None,
    ) -> None:
        self.settings = settings or load_settings()
        self.settings.ensure_runtime_dirs()
        configure_logging(self.settings.log_dir, self.settings.log_level)
        self.event_callback = event_callback

        self.db = DatabaseManager(self.settings.db_path)
        self.db.initialize()
        recovered = self.db.recover_interrupted_jobs()

        self.product_repo = ProductRepository(self.db)
        self.job_repo = JobRepository(self.db, raw_html_max_bytes=self.settings.raw_html_max_bytes)
        self.sync_repo = SyncHistoryRepository(self.db)
        self.config_repo = AppConfigRepository(self.db)

        if recovered > 0:
            self.job_repo.add_log(
                "WARNING",
                "startup",
                f"Recovered {recovered} interrupted RUNNING job(s) to FAILED after restart.",
            )

        self.browser_manager = BrowserManager(
            profile_name=self.settings.browser_profile_name,
            profile_dir=self.settings.browser_profile_dir,
            chrome_executable_path=self.settings.chrome_executable_path,
            headless=self.settings.scraper_headless,
            default_timeout_ms=self.settings.scraper_nav_timeout_ms,
        )
        self.scraper = PlaywrightScraper(
            self.browser_manager,
            allow_localhost=self.settings.scraper_allow_localhost_for_tests,
            default_timeout_ms=self.settings.scraper_nav_timeout_ms,
        )
        self.parser = HtmlProductParser()
        self.worker = ScrapingWorker(
            job_repo=self.job_repo,
            product_repo=self.product_repo,
            scraper=self.scraper,
            parser=self.parser,
            max_retries=self.settings.scraper_max_retries,
            domain_delay_seconds=self.settings.scraper_domain_delay_seconds,
            nav_timeout_ms=self.settings.scraper_nav_timeout_ms,
            event_callback=self.event_callback,
        )
        self.exporter = DataExporter()

        self.browser_service = BrowserService(
            self.browser_manager, self.config_repo, event_callback=self.event_callback
        )
        self.scraping_service = ScrapingService(
            settings=self.settings,
            job_repo=self.job_repo,
            worker=self.worker,
            event_callback=self.event_callback,
        )
        self.catalog_service = CatalogService(self.product_repo)
        self.export_service = ExportServiceFacade(
            product_repo=self.product_repo,
            job_repo=self.job_repo,
            exporter=self.exporter,
        )
        self.sheets_service = SheetsService(
            settings=self.settings,
            product_repo=self.product_repo,
            sync_repo=self.sync_repo,
            config_repo=self.config_repo,
        )
