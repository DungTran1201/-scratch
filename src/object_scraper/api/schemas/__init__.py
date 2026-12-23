"""Pydantic v2 API request/response schemas (never expose ORM entities)."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = "ok"
    app: str = "Object Scraper Dashboard"
    version: str = "0.1.0"
    timestamp: str


class SystemInfoResponse(BaseModel):
    app: str = "Object Scraper Dashboard"
    version: str = "0.1.0"
    python_version: str
    database_engine: str = "SQLite (SQLAlchemy 2.x, WAL)"
    frontend_stack: str = "HTML5 + CSS3 + Vanilla JavaScript"
    api_host: str
    api_port: int
    browser_profile_name: str
    browser_profile_dir: str
    scraper_headless: bool
    google_sheets_configured: bool


class BrowserConfigResponse(BaseModel):
    browser_name: str
    profile_name: str
    profile_path: str
    profile_exists: bool
    profile_locked: bool
    lock_state: str = "AVAILABLE"
    lock_reason: str | None = None
    session_mode: str
    headless: bool


class ChromeDetectResponse(BaseModel):
    found: bool
    executable_path: str | None = None
    version: str | None = None
    error: str | None = None


class ProfileInitResponse(BaseModel):
    initialized: bool
    profile_name: str
    profile_path: str
    is_locked: bool
    lock_state: str = "AVAILABLE"
    lock_reason: str | None = None


class BrowserStatusResponse(BaseModel):
    status: str
    browser_name: str
    executable_path: str | None = None
    browser_version: str | None = None
    profile_name: str
    profile_path: str
    verified_profile_path: str | None = None
    session_mode: str
    active_context: bool
    profile_locked: bool = False
    lock_state: str = "UNKNOWN"
    sandbox_enabled: bool | None = None
    has_no_sandbox_flag: bool | None = None
    launch_args: list[str] = Field(default_factory=list)
    last_verified_at: str | None = None
    error_message: str | None = None
    remediation_hint: str | None = None


class CreateJobRequest(BaseModel):
    urls: list[str] = Field(..., min_length=1, max_length=200)


class RetryJobRequest(BaseModel):
    include_permanent: bool = False


class JobItemResponse(BaseModel):
    id: int
    job_id: int
    initial_url: str
    final_url: str | None = None
    product_key: str | None = None
    status: str
    attempts: int
    http_status: int | None = None
    error_type: str | None = None
    error_message: str | None = None
    started_at: str | None = None
    completed_at: str | None = None


class JobResponse(BaseModel):
    id: int
    status: str
    total_items: int
    completed_items: int
    failed_items: int
    current_url: str | None = None
    created_at: str
    started_at: str | None = None
    completed_at: str | None = None
    error_summary: str | None = None


class JobLogResponse(BaseModel):
    id: int
    job_id: int | None = None
    item_id: int | None = None
    level: str
    component: str
    message: str
    created_at: str


class JobDetailResponse(BaseModel):
    job: JobResponse
    items: list[JobItemResponse]
    logs: list[JobLogResponse]


class ProductImageResponse(BaseModel):
    image_url: str
    alt_text: str | None = None
    is_primary: bool
    position: int
    source: str


class ProductResponse(BaseModel):
    id: int
    product_key: str
    source_url: str
    final_url: str
    product_name: str | None = None
    description: str | None = None
    category: str | None = None
    material: str | None = None
    dimensions: str | None = None
    weight: str | None = None
    color: str | None = None
    product_features: list[str]
    raw_attributes: dict[str, Any]
    attribute_sources: dict[str, str]
    primary_image_url: str | None = None
    scraping_status: str
    content_hash: str
    created_at: str
    updated_at: str
    images: list[ProductImageResponse]


class ProductListResponse(BaseModel):
    items: list[ProductResponse]
    total: int
    page: int
    page_size: int
    categories: list[str]


class DashboardSummaryResponse(BaseModel):
    total_products: int
    total_jobs: int
    successful_jobs: int
    running_jobs: int
    pending_jobs: int
    failed_jobs: int
    success_rate: float
    browser_status: BrowserStatusResponse


class SheetsConfigRequest(BaseModel):
    spreadsheet_id: str = ""
    worksheet_name: str = "Products"
    credentials_path: str = ""


class SheetsConfigResponse(BaseModel):
    configured: bool
    spreadsheet_id: str
    worksheet_name: str
    credentials_path: str


class SyncHistoryResponse(BaseModel):
    id: int
    spreadsheet_id: str
    worksheet_name: str
    sync_mode: str
    total_candidates: int
    inserted_count: int
    updated_count: int
    skipped_count: int
    failed_count: int
    status: str
    error_message: str | None = None
    started_at: str
    completed_at: str | None = None


class SheetsSyncResponse(BaseModel):
    status: str
    spreadsheet_id: str
    worksheet_name: str
    total_candidates: int
    inserted_count: int
    updated_count: int
    skipped_count: int
    failed_count: int
    error_message: str | None = None
