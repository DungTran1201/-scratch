"""SQLAlchemy 2.x ORM models for all 8 Object Scraper Dashboard entities + schema_migrations."""

from __future__ import annotations

from sqlalchemy import (
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Declarative base for Object Scraper SQLite ORM schema."""


class SchemaMigrationORM(Base):
    __tablename__ = "schema_migrations"

    version: Mapped[str] = mapped_column(String(100), primary_key=True)
    applied_at: Mapped[str] = mapped_column(String(40), nullable=False)


class ProductORM(Base):
    __tablename__ = "products"
    __table_args__ = (
        Index("idx_products_status", "scraping_status"),
        Index("idx_products_category", "category"),
        Index("idx_products_updated_at", "updated_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    product_key: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    source_url: Mapped[str] = mapped_column(Text, nullable=False)
    final_url: Mapped[str] = mapped_column(Text, nullable=False)
    product_name: Mapped[str | None] = mapped_column(Text, nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    category: Mapped[str | None] = mapped_column(String(255), nullable=True)
    material: Mapped[str | None] = mapped_column(Text, nullable=True)
    dimensions: Mapped[str | None] = mapped_column(Text, nullable=True)
    weight: Mapped[str | None] = mapped_column(String(120), nullable=True)
    color: Mapped[str | None] = mapped_column(String(120), nullable=True)
    product_features_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]")
    raw_attributes_json: Mapped[str] = mapped_column(Text, nullable=False, default="{}")
    attribute_sources_json: Mapped[str] = mapped_column(Text, nullable=False, default="{}")
    primary_image_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    scraping_status: Mapped[str] = mapped_column(String(32), nullable=False)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[str] = mapped_column(String(40), nullable=False)
    updated_at: Mapped[str] = mapped_column(String(40), nullable=False)

    images: Mapped[list[ProductImageORM]] = relationship(
        back_populates="product",
        cascade="all, delete-orphan",
        order_by="ProductImageORM.position.asc()",
    )


class ProductImageORM(Base):
    __tablename__ = "product_images"
    __table_args__ = (UniqueConstraint("product_id", "image_url", name="uq_product_image_url"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), nullable=False
    )
    image_url: Mapped[str] = mapped_column(Text, nullable=False)
    alt_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_primary: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    position: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    source: Mapped[str] = mapped_column(String(64), nullable=False, default="html")
    created_at: Mapped[str] = mapped_column(String(40), nullable=False)

    product: Mapped[ProductORM] = relationship(back_populates="images")


class ScrapingJobORM(Base):
    __tablename__ = "scraping_jobs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    is_paused: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_items: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    completed_items: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    failed_items: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    current_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[str] = mapped_column(String(40), nullable=False)
    started_at: Mapped[str | None] = mapped_column(String(40), nullable=True)
    completed_at: Mapped[str | None] = mapped_column(String(40), nullable=True)
    error_summary: Mapped[str | None] = mapped_column(Text, nullable=True)

    items: Mapped[list[ScrapingJobItemORM]] = relationship(
        back_populates="job",
        cascade="all, delete-orphan",
        order_by="ScrapingJobItemORM.id.asc()",
    )


class ScrapingJobItemORM(Base):
    __tablename__ = "scraping_job_items"
    __table_args__ = (Index("idx_job_items_job_status", "job_id", "status"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    job_id: Mapped[int] = mapped_column(
        ForeignKey("scraping_jobs.id", ondelete="CASCADE"), nullable=False
    )
    initial_url: Mapped[str] = mapped_column(Text, nullable=False)
    final_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    product_key: Mapped[str | None] = mapped_column(String(64), nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    attempts: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    http_status: Mapped[int | None] = mapped_column(Integer, nullable=True)
    error_type: Mapped[str | None] = mapped_column(String(32), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    started_at: Mapped[str | None] = mapped_column(String(40), nullable=True)
    completed_at: Mapped[str | None] = mapped_column(String(40), nullable=True)

    job: Mapped[ScrapingJobORM] = relationship(back_populates="items")


class ScrapingResultORM(Base):
    __tablename__ = "scraping_results"
    __table_args__ = (Index("idx_scraping_results_product", "product_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    job_item_id: Mapped[int] = mapped_column(
        ForeignKey("scraping_job_items.id", ondelete="CASCADE"), nullable=False
    )
    product_id: Mapped[int | None] = mapped_column(
        ForeignKey("products.id", ondelete="SET NULL"), nullable=True
    )
    initial_url: Mapped[str] = mapped_column(Text, nullable=False)
    final_url: Mapped[str] = mapped_column(Text, nullable=False)
    page_title: Mapped[str | None] = mapped_column(Text, nullable=True)
    meta_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    main_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    raw_html_truncated: Mapped[str] = mapped_column(Text, nullable=False, default="")
    raw_html_bytes: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    raw_html_sha256: Mapped[str] = mapped_column(String(64), nullable=False, default="")
    json_ld_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]")
    og_metadata_json: Mapped[str] = mapped_column(Text, nullable=False, default="{}")
    extracted_fields_json: Mapped[str] = mapped_column(Text, nullable=False, default="{}")
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    scraped_at: Mapped[str] = mapped_column(String(40), nullable=False)


class JobLogORM(Base):
    __tablename__ = "job_logs"
    __table_args__ = (Index("idx_job_logs_job_created", "job_id", "created_at"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    job_id: Mapped[int | None] = mapped_column(
        ForeignKey("scraping_jobs.id", ondelete="CASCADE"), nullable=True
    )
    item_id: Mapped[int | None] = mapped_column(
        ForeignKey("scraping_job_items.id", ondelete="SET NULL"), nullable=True
    )
    level: Mapped[str] = mapped_column(String(16), nullable=False)
    component: Mapped[str] = mapped_column(String(64), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[str] = mapped_column(String(40), nullable=False)


class SyncHistoryORM(Base):
    __tablename__ = "sync_history"
    __table_args__ = (Index("idx_sync_history_started", "started_at"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    spreadsheet_id: Mapped[str] = mapped_column(String(255), nullable=False)
    worksheet_name: Mapped[str] = mapped_column(String(255), nullable=False)
    sync_mode: Mapped[str] = mapped_column(String(64), nullable=False)
    total_candidates: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    inserted_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    updated_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    skipped_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    failed_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    started_at: Mapped[str] = mapped_column(String(40), nullable=False)
    completed_at: Mapped[str | None] = mapped_column(String(40), nullable=True)


class AppConfigurationORM(Base):
    __tablename__ = "app_configuration"

    config_key: Mapped[str] = mapped_column(String(120), primary_key=True)
    config_value_json: Mapped[str] = mapped_column(Text, nullable=False)
    updated_at: Mapped[str] = mapped_column(String(40), nullable=False)
