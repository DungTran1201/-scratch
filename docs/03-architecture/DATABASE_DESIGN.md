# Database Design & Data Dictionary – MVP V0.1

- **Document ID**: `DB-MVP-001`
- **Status**: `ACTIVE`
- **Date**: `2026-12-23`
- **Owner**: `R07` (Data Engineer)

ERD: [object-scraper-erd.md](../diagrams/database/object-scraper-erd.md).

## 1. SQLite Configuration
- `PRAGMA foreign_keys = ON;`
- `PRAGMA busy_timeout = 5000;`
- `PRAGMA journal_mode = WAL;` (file DB)
- `row_factory = sqlite3.Row`; connection per-operation qua context manager.

## 2. Schema Tables (8 MVP Entities + `schema_migrations`)

| Table | Key Columns & Constraints | Purpose |
| --- | --- | --- |
| `products` | `id` PK, `product_key` UNIQUE, `source_url`, `final_url`, `product_name`, `description`, `category`, `material`, `dimensions`, `weight`, `color`, `product_features_json`, `raw_attributes_json`, `attribute_sources_json`, `primary_image_url`, `scraping_status`, `content_hash`, `created_at`, `updated_at` | Canonical Product Catalog (upsert theo `product_key`, retry không trùng) |
| `product_images` | `id` PK, `product_id` FK (`CASCADE`), `image_url`, `alt_text`, `is_primary`, `position`, `source`, `created_at`, UNIQUE(`product_id`, `image_url`) | Danh sách ảnh sản phẩm 1–N |
| `scraping_jobs` | `id` PK, `status` (`PENDING`/`RUNNING`/`COMPLETED`/`FAILED`/`CANCELLED`), `is_paused`, `total_items`, `completed_items`, `failed_items`, `current_url`, `created_at`, `started_at`, `completed_at`, `error_summary` | Phiên scraping & theo dõi tiến trình |
| `scraping_job_items` | `id` PK, `job_id` FK (`CASCADE`), `initial_url`, `final_url`, `product_key`, `status`, `attempts`, `http_status`, `error_type`, `error_message`, `started_at`, `completed_at` | Từng URL trong job (ghi cả URL ban đầu & final sau redirect) |
| `scraping_results` | `id` PK, `job_item_id` FK (`CASCADE`), `product_id` FK nullable (`SET NULL`), `initial_url`, `final_url`, `page_title`, `meta_description`, `main_text`, `raw_html_truncated`, `raw_html_bytes`, `raw_html_sha256`, `json_ld_json`, `og_metadata_json`, `extracted_fields_json`, `status`, `scraped_at` | Lịch sử kết quả mỗi lần scrape (raw HTML giới hạn `512 KB`) |
| `job_logs` | `id` PK, `job_id` FK nullable (`CASCADE`), `item_id` FK nullable (`SET NULL`), `level`, `component`, `message` *(redacted)*, `created_at` | Logs phục vụ Dashboard & System Logs |
| `sync_history` | `id` PK, `spreadsheet_id`, `worksheet_name`, `sync_mode`, `total_candidates`, `inserted_count`, `updated_count`, `skipped_count`, `failed_count`, `status`, `error_message`, `started_at`, `completed_at` | Lịch sử đồng bộ Google Sheets & checkpoint audit |
| `app_configuration` | `config_key` PK, `config_value_json`, `updated_at` | Lưu cấu hình không nhạy cảm (vd: browser profile name/path, Google spreadsheet ID/worksheet; **không** lưu secret/cookie/password) |
| `schema_migrations` | `version` PK, `applied_at` | Theo dõi migrations idempotent |

## 3. Indexes
`idx_products_status`, `idx_products_category`, `idx_products_updated_at`, `idx_job_items_job_status`, `idx_scraping_results_product`, `idx_job_logs_job_created`, `idx_sync_history_started`.
