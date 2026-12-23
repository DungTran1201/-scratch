"""Persisted entity records mapped from SQLite."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True, slots=True)
class ProductEntity:
    id: int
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
    scraping_status: str
    content_hash: str
    created_at: str
    updated_at: str
    images: list[dict[str, Any]] = field(default_factory=list)


@dataclass(frozen=True, slots=True)
class ScrapingJobEntity:
    id: int
    status: str
    is_paused: bool
    total_items: int
    completed_items: int
    failed_items: int
    current_url: str | None
    created_at: str
    started_at: str | None
    completed_at: str | None
    error_summary: str | None


@dataclass(frozen=True, slots=True)
class ScrapingJobItemEntity:
    id: int
    job_id: int
    initial_url: str
    final_url: str | None
    product_key: str | None
    status: str
    attempts: int
    http_status: int | None
    error_type: str | None
    error_message: str | None
    started_at: str | None
    completed_at: str | None


@dataclass(frozen=True, slots=True)
class ScrapingResultEntity:
    id: int
    job_item_id: int
    product_id: int | None
    initial_url: str
    final_url: str
    page_title: str | None
    meta_description: str | None
    main_text: str | None
    raw_html_bytes: int
    raw_html_sha256: str
    json_ld: list[dict[str, Any]]
    og_metadata: dict[str, str]
    extracted_fields: dict[str, Any]
    status: str
    scraped_at: str


@dataclass(frozen=True, slots=True)
class JobLogEntity:
    id: int
    job_id: int | None
    item_id: int | None
    level: str
    component: str
    message: str
    created_at: str


@dataclass(frozen=True, slots=True)
class SyncHistoryEntity:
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
    error_message: str | None
    started_at: str
    completed_at: str | None
