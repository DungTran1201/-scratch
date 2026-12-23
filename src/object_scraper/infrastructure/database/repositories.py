"""SQLAlchemy 2.x repositories mapping ORM entities strictly to pure domain dataclasses."""

from __future__ import annotations

import json
from typing import Any, cast

from sqlalchemy import ColumnElement, CursorResult, delete, func, or_, select, update

from object_scraper.common.sanitizers import redact_secrets, truncate_utf8_bytes
from object_scraper.common.time_utils import utc_now_iso
from object_scraper.domain.entities import (
    JobLogEntity,
    ProductEntity,
    ScrapingJobEntity,
    ScrapingJobItemEntity,
    ScrapingResultEntity,
    SyncHistoryEntity,
)
from object_scraper.domain.enums import ItemStatus, JobStatus
from object_scraper.domain.models import NormalizedProduct, ProductDraft
from object_scraper.infrastructure.database.connection import DatabaseManager
from object_scraper.infrastructure.database.orm_models import (
    AppConfigurationORM,
    JobLogORM,
    ProductImageORM,
    ProductORM,
    ScrapingJobItemORM,
    ScrapingJobORM,
    ScrapingResultORM,
    SyncHistoryORM,
)

_SORT_MAP = {
    "updated_at": ProductORM.updated_at,
    "created_at": ProductORM.created_at,
    "product_name": ProductORM.product_name,
    "category": ProductORM.category,
    "scraping_status": ProductORM.scraping_status,
}


def _to_product(row: ProductORM) -> ProductEntity:
    images = [
        {
            "image_url": img.image_url,
            "alt_text": img.alt_text,
            "is_primary": img.is_primary,
            "position": img.position,
            "source": img.source,
        }
        for img in row.images
    ]
    return ProductEntity(
        id=row.id,
        product_key=row.product_key,
        source_url=row.source_url,
        final_url=row.final_url,
        product_name=row.product_name,
        description=row.description,
        category=row.category,
        material=row.material,
        dimensions=row.dimensions,
        weight=row.weight,
        color=row.color,
        product_features=json.loads(row.product_features_json or "[]"),
        raw_attributes=json.loads(row.raw_attributes_json or "{}"),
        attribute_sources=json.loads(row.attribute_sources_json or "{}"),
        primary_image_url=row.primary_image_url,
        scraping_status=row.scraping_status,
        content_hash=row.content_hash,
        created_at=row.created_at,
        updated_at=row.updated_at,
        images=images,
    )


def _to_job(row: ScrapingJobORM) -> ScrapingJobEntity:
    return ScrapingJobEntity(
        id=row.id,
        status=row.status,
        is_paused=bool(row.is_paused),
        total_items=row.total_items,
        completed_items=row.completed_items,
        failed_items=row.failed_items,
        current_url=row.current_url,
        created_at=row.created_at,
        started_at=row.started_at,
        completed_at=row.completed_at,
        error_summary=row.error_summary,
    )


def _to_item(row: ScrapingJobItemORM) -> ScrapingJobItemEntity:
    return ScrapingJobItemEntity(
        id=row.id,
        job_id=row.job_id,
        initial_url=row.initial_url,
        final_url=row.final_url,
        product_key=row.product_key,
        status=row.status,
        attempts=row.attempts,
        http_status=row.http_status,
        error_type=row.error_type,
        error_message=row.error_message,
        started_at=row.started_at,
        completed_at=row.completed_at,
    )


class ProductRepository:
    """SQLAlchemy ORM repository for products and product images."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    def upsert_product(self, product: NormalizedProduct) -> tuple[int, bool]:
        now = utc_now_iso()
        with self.db.session() as sess:
            existing = sess.scalar(
                select(ProductORM).where(ProductORM.product_key == product.product_key)
            )
            if existing is None:
                row = ProductORM(
                    product_key=product.product_key,
                    source_url=product.source_url,
                    final_url=product.final_url,
                    product_name=product.product_name,
                    description=product.description,
                    category=product.category,
                    material=product.material,
                    dimensions=product.dimensions,
                    weight=product.weight,
                    color=product.color,
                    product_features_json=json.dumps(product.product_features, ensure_ascii=False),
                    raw_attributes_json=json.dumps(product.raw_attributes, ensure_ascii=False),
                    attribute_sources_json=json.dumps(
                        product.attribute_sources, ensure_ascii=False
                    ),
                    primary_image_url=product.primary_image_url,
                    scraping_status=product.scraping_status.value,
                    content_hash=product.content_hash,
                    created_at=now,
                    updated_at=now,
                )
                sess.add(row)
                sess.flush()
                inserted = True
            else:
                row = existing
                row.source_url = product.source_url
                row.final_url = product.final_url
                row.product_name = product.product_name
                row.description = product.description
                row.category = product.category
                row.material = product.material
                row.dimensions = product.dimensions
                row.weight = product.weight
                row.color = product.color
                row.product_features_json = json.dumps(product.product_features, ensure_ascii=False)
                row.raw_attributes_json = json.dumps(product.raw_attributes, ensure_ascii=False)
                row.attribute_sources_json = json.dumps(
                    product.attribute_sources, ensure_ascii=False
                )
                row.primary_image_url = product.primary_image_url
                row.scraping_status = product.scraping_status.value
                row.content_hash = product.content_hash
                row.updated_at = now
                sess.execute(delete(ProductImageORM).where(ProductImageORM.product_id == row.id))
                inserted = False

            seen_urls: set[str] = set()
            for idx, img in enumerate(product.images):
                if img.image_url in seen_urls:
                    continue
                seen_urls.add(img.image_url)
                sess.add(
                    ProductImageORM(
                        product_id=row.id,
                        image_url=img.image_url,
                        alt_text=img.alt_text,
                        is_primary=1 if img.is_primary else 0,
                        position=img.position or idx,
                        source=img.source,
                        created_at=now,
                    )
                )
            sess.flush()
            return row.id, inserted

    def list_products(
        self,
        *,
        search: str = "",
        category: str | None = None,
        status: str | None = None,
        sort_by: str = "updated_at",
        sort_desc: bool = True,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[ProductEntity], int]:
        stmt = select(ProductORM)
        cnt_stmt = select(func.count(ProductORM.id))
        if search.strip():
            like = f"%{search.strip()}%"
            cond = or_(
                ProductORM.product_name.ilike(like),
                ProductORM.description.ilike(like),
                ProductORM.material.ilike(like),
                ProductORM.category.ilike(like),
                ProductORM.source_url.ilike(like),
                ProductORM.final_url.ilike(like),
            )
            stmt = stmt.where(cond)
            cnt_stmt = cnt_stmt.where(cond)
        if category and category != "All":
            stmt = stmt.where(ProductORM.category == category)
            cnt_stmt = cnt_stmt.where(ProductORM.category == category)
        if status and status != "All":
            stmt = stmt.where(ProductORM.scraping_status == status)
            cnt_stmt = cnt_stmt.where(ProductORM.scraping_status == status)

        sort_col = _SORT_MAP.get(sort_by, ProductORM.updated_at)
        stmt = stmt.order_by(sort_col.desc() if sort_desc else sort_col.asc())
        stmt = stmt.limit(limit).offset(offset)

        with self.db.session() as sess:
            total = int(sess.scalar(cnt_stmt) or 0)
            rows = list(sess.scalars(stmt).all())
            return [_to_product(r) for r in rows], total

    def get_product_by_id(self, product_id: int) -> ProductEntity | None:
        with self.db.session() as sess:
            row = sess.get(ProductORM, product_id)
            return _to_product(row) if row is not None else None

    def delete_product(self, product_id: int) -> bool:
        with self.db.session() as sess:
            row = sess.get(ProductORM, product_id)
            if row is None:
                return False
            sess.delete(row)
            return True

    def list_categories(self) -> list[str]:
        with self.db.session() as sess:
            rows = sess.scalars(
                select(ProductORM.category)
                .where(ProductORM.category.is_not(None), ProductORM.category != "")
                .distinct()
                .order_by(ProductORM.category.asc())
            ).all()
            return [str(c) for c in rows if c]

    def list_all_for_export(self, product_ids: list[int] | None = None) -> list[ProductEntity]:
        stmt = select(ProductORM).order_by(ProductORM.updated_at.desc())
        if product_ids:
            stmt = stmt.where(ProductORM.id.in_(product_ids))
        with self.db.session() as sess:
            rows = list(sess.scalars(stmt).all())
            return [_to_product(r) for r in rows]

    def count_products(self) -> int:
        with self.db.session() as sess:
            return int(sess.scalar(select(func.count(ProductORM.id))) or 0)


class JobRepository:
    """SQLAlchemy ORM repository for jobs, items, results, logs, and dashboard metrics."""

    def __init__(self, db: DatabaseManager, *, raw_html_max_bytes: int = 512 * 1024) -> None:
        self.db = db
        self.raw_html_max_bytes = raw_html_max_bytes

    def create_job(self, urls: list[str]) -> int:
        now = utc_now_iso()
        with self.db.session() as sess:
            job = ScrapingJobORM(
                status=JobStatus.PENDING.value,
                is_paused=0,
                total_items=len(urls),
                completed_items=0,
                failed_items=0,
                created_at=now,
            )
            sess.add(job)
            sess.flush()
            for url in urls:
                sess.add(
                    ScrapingJobItemORM(
                        job_id=job.id,
                        initial_url=url,
                        status=ItemStatus.PENDING.value,
                        attempts=0,
                    )
                )
            sess.flush()
            return job.id

    def get_job(self, job_id: int) -> ScrapingJobEntity | None:
        with self.db.session() as sess:
            row = sess.get(ScrapingJobORM, job_id)
            return _to_job(row) if row is not None else None

    def list_jobs(self, *, limit: int = 50) -> list[ScrapingJobEntity]:
        with self.db.session() as sess:
            rows = sess.scalars(
                select(ScrapingJobORM).order_by(ScrapingJobORM.id.desc()).limit(limit)
            ).all()
            return [_to_job(r) for r in rows]

    def list_job_items(self, job_id: int) -> list[ScrapingJobItemEntity]:
        with self.db.session() as sess:
            rows = sess.scalars(
                select(ScrapingJobItemORM)
                .where(ScrapingJobItemORM.job_id == job_id)
                .order_by(ScrapingJobItemORM.id.asc())
            ).all()
            return [_to_item(r) for r in rows]

    def update_job_status(
        self,
        job_id: int,
        status: JobStatus,
        *,
        current_url: str | None = None,
        error_summary: str | None = None,
        is_paused: bool | None = None,
        mark_started: bool = False,
        mark_completed: bool = False,
    ) -> None:
        now = utc_now_iso()
        with self.db.session() as sess:
            job = sess.get(ScrapingJobORM, job_id)
            if job is None:
                return
            job.status = status.value
            if current_url is not None:
                job.current_url = current_url
            if error_summary is not None:
                job.error_summary = redact_secrets(error_summary)
            if is_paused is not None:
                job.is_paused = 1 if is_paused else 0
            if mark_started:
                job.started_at = now
            if mark_completed:
                job.completed_at = now
                job.current_url = None

    def refresh_job_counts(self, job_id: int) -> None:
        with self.db.session() as sess:
            items = sess.scalars(
                select(ScrapingJobItemORM).where(ScrapingJobItemORM.job_id == job_id)
            ).all()
            job = sess.get(ScrapingJobORM, job_id)
            if job is None:
                return
            job.total_items = len(items)
            job.completed_items = sum(1 for i in items if i.status == ItemStatus.COMPLETED.value)
            job.failed_items = sum(
                1 for i in items if i.status in {ItemStatus.FAILED.value, ItemStatus.BLOCKED.value}
            )

    def set_job_paused(self, job_id: int, paused: bool) -> None:
        with self.db.session() as sess:
            sess.execute(
                update(ScrapingJobORM)
                .where(ScrapingJobORM.id == job_id, ScrapingJobORM.status == "RUNNING")
                .values(is_paused=1 if paused else 0)
            )

    def mark_item_running(self, item_id: int) -> None:
        with self.db.session() as sess:
            item = sess.get(ScrapingJobItemORM, item_id)
            if item is None:
                return
            item.status = ItemStatus.RUNNING.value
            item.attempts += 1
            item.started_at = utc_now_iso()

    def mark_item_finished(
        self,
        item_id: int,
        status: ItemStatus,
        *,
        final_url: str | None = None,
        product_key: str | None = None,
        http_status: int | None = None,
        error_type: str | None = None,
        error_message: str | None = None,
    ) -> None:
        with self.db.session() as sess:
            item = sess.get(ScrapingJobItemORM, item_id)
            if item is None:
                return
            item.status = status.value
            if final_url is not None:
                item.final_url = final_url
            if product_key is not None:
                item.product_key = product_key
            if http_status is not None:
                item.http_status = http_status
            item.error_type = error_type
            item.error_message = redact_secrets(error_message) if error_message else None
            item.completed_at = utc_now_iso()

    def cancel_pending_items(self, job_id: int) -> None:
        with self.db.session() as sess:
            sess.execute(
                update(ScrapingJobItemORM)
                .where(
                    ScrapingJobItemORM.job_id == job_id,
                    ScrapingJobItemORM.status.in_(["PENDING", "RUNNING"]),
                )
                .values(status="CANCELLED", completed_at=utc_now_iso())
            )

    def reset_items_for_retry(self, job_id: int, *, include_permanent: bool = False) -> int:
        with self.db.session() as sess:
            cond: ColumnElement[bool]
            if include_permanent:
                cond = ScrapingJobItemORM.status.in_(["FAILED", "CANCELLED", "PENDING"])
            else:
                cond = or_(
                    ScrapingJobItemORM.status.in_(["CANCELLED", "PENDING"]),
                    (ScrapingJobItemORM.status == "FAILED")
                    & (func.coalesce(ScrapingJobItemORM.error_type, "transient") == "transient"),
                )
            res = sess.execute(
                update(ScrapingJobItemORM)
                .where(ScrapingJobItemORM.job_id == job_id, cond)
                .values(
                    status="PENDING",
                    error_type=None,
                    error_message=None,
                    started_at=None,
                    completed_at=None,
                )
            )
            count = int(cast(CursorResult[Any], res).rowcount or 0)
            if count > 0:
                job = sess.get(ScrapingJobORM, job_id)
                if job is not None:
                    job.status = JobStatus.PENDING.value
                    job.is_paused = 0
                    job.completed_at = None
                    job.error_summary = None
            return count

    def save_scraping_result(
        self,
        job_item_id: int,
        product_id: int | None,
        draft: ProductDraft,
        status: str,
    ) -> int:
        clipped_html, orig_bytes, sha = truncate_utf8_bytes(draft.raw_html, self.raw_html_max_bytes)
        extracted_fields = {
            "product_name": draft.product_name,
            "description": draft.description,
            "category": draft.category,
            "material": draft.material,
            "dimensions": draft.dimensions,
            "weight": draft.weight,
            "color": draft.color,
            "product_features": draft.product_features,
            "raw_attributes": draft.raw_attributes,
            "attribute_sources": draft.attribute_sources,
            "image_count": len(draft.images),
        }
        with self.db.session() as sess:
            row = ScrapingResultORM(
                job_item_id=job_item_id,
                product_id=product_id,
                initial_url=draft.initial_url,
                final_url=draft.final_url,
                page_title=draft.page_title,
                meta_description=draft.meta_description,
                main_text=(draft.main_text or "")[:20000],
                raw_html_truncated=clipped_html,
                raw_html_bytes=orig_bytes,
                raw_html_sha256=sha,
                json_ld_json=json.dumps(draft.json_ld, ensure_ascii=False),
                og_metadata_json=json.dumps(draft.og_metadata, ensure_ascii=False),
                extracted_fields_json=json.dumps(extracted_fields, ensure_ascii=False),
                status=status,
                scraped_at=utc_now_iso(),
            )
            sess.add(row)
            sess.flush()
            return row.id

    def list_results_for_export(self, *, limit: int = 500) -> list[ScrapingResultEntity]:
        with self.db.session() as sess:
            rows = sess.scalars(
                select(ScrapingResultORM).order_by(ScrapingResultORM.id.desc()).limit(limit)
            ).all()
            return [
                ScrapingResultEntity(
                    id=r.id,
                    job_item_id=r.job_item_id,
                    product_id=r.product_id,
                    initial_url=r.initial_url,
                    final_url=r.final_url,
                    page_title=r.page_title,
                    meta_description=r.meta_description,
                    main_text=r.main_text,
                    raw_html_bytes=r.raw_html_bytes,
                    raw_html_sha256=r.raw_html_sha256,
                    json_ld=json.loads(r.json_ld_json or "[]"),
                    og_metadata=json.loads(r.og_metadata_json or "{}"),
                    extracted_fields=json.loads(r.extracted_fields_json or "{}"),
                    status=r.status,
                    scraped_at=r.scraped_at,
                )
                for r in rows
            ]

    def add_log(
        self,
        level: str,
        component: str,
        message: str,
        *,
        job_id: int | None = None,
        item_id: int | None = None,
    ) -> None:
        with self.db.session() as sess:
            sess.add(
                JobLogORM(
                    job_id=job_id,
                    item_id=item_id,
                    level=level.upper(),
                    component=component,
                    message=redact_secrets(message),
                    created_at=utc_now_iso(),
                )
            )

    def list_logs(
        self,
        *,
        job_id: int | None = None,
        level: str | None = None,
        limit: int = 200,
    ) -> list[JobLogEntity]:
        stmt = select(JobLogORM)
        if job_id is not None:
            stmt = stmt.where(JobLogORM.job_id == job_id)
        if level and level != "ALL":
            stmt = stmt.where(JobLogORM.level == level.upper())
        stmt = stmt.order_by(JobLogORM.id.desc()).limit(limit)
        with self.db.session() as sess:
            rows = sess.scalars(stmt).all()
            return [
                JobLogEntity(
                    id=r.id,
                    job_id=r.job_id,
                    item_id=r.item_id,
                    level=r.level,
                    component=r.component,
                    message=r.message,
                    created_at=r.created_at,
                )
                for r in rows
            ]

    def get_dashboard_metrics(self) -> dict[str, Any]:
        with self.db.session() as sess:
            prod_cnt = int(sess.scalar(select(func.count(ProductORM.id))) or 0)
            grouped = sess.execute(
                select(ScrapingJobORM.status, func.count(ScrapingJobORM.id)).group_by(
                    ScrapingJobORM.status
                )
            ).all()
            by_status = {str(st): int(cnt) for st, cnt in grouped}
            total_jobs = sum(by_status.values())
            succeeded = by_status.get(JobStatus.COMPLETED.value, 0)
            running = by_status.get(JobStatus.RUNNING.value, 0)
            pending = by_status.get(JobStatus.PENDING.value, 0)
            failed = by_status.get(JobStatus.FAILED.value, 0)
            finished = succeeded + failed
            success_rate = round((succeeded / finished) * 100.0, 1) if finished > 0 else 0.0
            return {
                "total_products": prod_cnt,
                "total_jobs": total_jobs,
                "successful_jobs": succeeded,
                "running_jobs": running,
                "pending_jobs": pending,
                "failed_jobs": failed,
                "success_rate": success_rate,
            }


class SyncHistoryRepository:
    """SQLAlchemy ORM repository tracking Google Sheets synchronization runs."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    def record_sync(
        self,
        *,
        spreadsheet_id: str,
        worksheet_name: str,
        sync_mode: str,
        total_candidates: int,
        inserted_count: int,
        updated_count: int,
        skipped_count: int,
        failed_count: int,
        status: str,
        error_message: str | None = None,
        started_at: str | None = None,
    ) -> int:
        now = utc_now_iso()
        with self.db.session() as sess:
            row = SyncHistoryORM(
                spreadsheet_id=spreadsheet_id,
                worksheet_name=worksheet_name,
                sync_mode=sync_mode,
                total_candidates=total_candidates,
                inserted_count=inserted_count,
                updated_count=updated_count,
                skipped_count=skipped_count,
                failed_count=failed_count,
                status=status,
                error_message=redact_secrets(error_message) if error_message else None,
                started_at=started_at or now,
                completed_at=now,
            )
            sess.add(row)
            sess.flush()
            return row.id

    def list_history(self, *, limit: int = 50) -> list[SyncHistoryEntity]:
        with self.db.session() as sess:
            rows = sess.scalars(
                select(SyncHistoryORM).order_by(SyncHistoryORM.id.desc()).limit(limit)
            ).all()
            return [
                SyncHistoryEntity(
                    id=r.id,
                    spreadsheet_id=r.spreadsheet_id,
                    worksheet_name=r.worksheet_name,
                    sync_mode=r.sync_mode,
                    total_candidates=r.total_candidates,
                    inserted_count=r.inserted_count,
                    updated_count=r.updated_count,
                    skipped_count=r.skipped_count,
                    failed_count=r.failed_count,
                    status=r.status,
                    error_message=r.error_message,
                    started_at=r.started_at,
                    completed_at=r.completed_at,
                )
                for r in rows
            ]


class AppConfigRepository:
    """Stores non-sensitive application configuration (never secrets/passwords/cookies)."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    def get(self, key: str, default: Any = None) -> Any:
        with self.db.session() as sess:
            row = sess.get(AppConfigurationORM, key)
            if row is None:
                return default
            return json.loads(row.config_value_json)

    def set(self, key: str, value: Any) -> None:
        now = utc_now_iso()
        serialized = json.dumps(value, ensure_ascii=False)
        with self.db.session() as sess:
            row = sess.get(AppConfigurationORM, key)
            if row is None:
                sess.add(
                    AppConfigurationORM(
                        config_key=key, config_value_json=serialized, updated_at=now
                    )
                )
            else:
                row.config_value_json = serialized
                row.updated_at = now
