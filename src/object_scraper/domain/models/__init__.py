"""Pure domain models and value objects."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from object_scraper.domain.enums import (
    BrowserStatus,
    ProfileLockState,
    ScrapingQualityStatus,
)


@dataclass(frozen=True, slots=True)
class ProductImageData:
    image_url: str
    alt_text: str | None = None
    is_primary: bool = False
    position: int = 0
    source: str = "html"


@dataclass(frozen=True, slots=True)
class ProductDraft:
    """Raw extracted product attributes prior to canonical normalization."""

    initial_url: str
    final_url: str
    page_title: str | None = None
    meta_description: str | None = None
    main_text: str | None = None
    product_name: str | None = None
    description: str | None = None
    category: str | None = None
    material: str | None = None
    dimensions: str | None = None
    weight: str | None = None
    color: str | None = None
    product_features: list[str] = field(default_factory=list)
    raw_attributes: dict[str, Any] = field(default_factory=dict)
    attribute_sources: dict[str, str] = field(default_factory=dict)
    json_ld: list[dict[str, Any]] = field(default_factory=list)
    og_metadata: dict[str, str] = field(default_factory=dict)
    images: list[ProductImageData] = field(default_factory=list)
    http_status: int | None = None
    raw_html: str = ""


@dataclass(frozen=True, slots=True)
class NormalizedProduct:
    """Canonical product payload ready for SQLite upsert."""

    product_key: str
    source_url: str
    final_url: str
    product_name: str | None
    description: str | None
    category: str | None
    material: str | None
    dimensions: str | None
    weight: str | None
    color: str | None
    product_features: list[str]
    raw_attributes: dict[str, Any]
    attribute_sources: dict[str, str]
    primary_image_url: str | None
    images: list[ProductImageData]
    scraping_status: ScrapingQualityStatus
    content_hash: str


@dataclass(frozen=True, slots=True)
class BrowserProfileInfo:
    profile_name: str
    profile_dir: str
    exists: bool
    is_locked: bool
    lock_state: ProfileLockState = ProfileLockState.AVAILABLE
    lock_reason: str | None = None


@dataclass(frozen=True, slots=True)
class BrowserHealth:
    status: BrowserStatus
    browser_name: str
    executable_path: str | None
    browser_version: str | None
    profile_name: str
    profile_path: str
    verified_profile_path: str | None
    session_mode: str = "Persistent"
    active_context: bool = False
    profile_locked: bool = False
    lock_state: ProfileLockState = ProfileLockState.UNKNOWN
    sandbox_enabled: bool | None = None
    has_no_sandbox_flag: bool | None = None
    launch_args: list[str] = field(default_factory=list)
    last_verified_at: str | None = None
    error_message: str | None = None
    remediation_hint: str | None = None


@dataclass(frozen=True, slots=True)
class PageFetchResult:
    initial_url: str
    final_url: str
    http_status: int | None
    html: str
    page_title: str | None = None


@dataclass(frozen=True, slots=True)
class SyncResult:
    status: str
    spreadsheet_id: str
    worksheet_name: str
    total_candidates: int = 0
    inserted_count: int = 0
    updated_count: int = 0
    skipped_count: int = 0
    failed_count: int = 0
    error_message: str | None = None
