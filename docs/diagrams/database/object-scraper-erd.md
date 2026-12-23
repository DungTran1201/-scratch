# Object Scraper Database ERD (MVP V0.1)

- **Diagram ID**: `DIAG-DB-001`
- **Category**: `database`
- **Mermaid Type**: `erDiagram`
- **Linked Artifacts**: `DB-MVP-001`, `FR-001`..`FR-007`
- **Owner**: `R07` (Data Engineer)
- **Last Updated**: `2026-12-23`
- **Sync Status**: `CURRENT`

## Purpose
Mô hình thực thể quan hệ (ERD) cho cơ sở dữ liệu SQLite cục bộ gồm đủ 8 entity MVP V0.1 và bảng `schema_migrations`.

## Diagram

```mermaid
erDiagram
    PRODUCTS {
        integer id PK
        text product_key UK
        text source_url
        text final_url
        text product_name
        text description
        text category
        text material
        text dimensions
        text weight
        text color
        text product_features_json
        text raw_attributes_json
        text attribute_sources_json
        text primary_image_url
        text scraping_status
        text content_hash
        text created_at
        text updated_at
    }
    PRODUCT_IMAGES {
        integer id PK
        integer product_id FK
        text image_url
        text alt_text
        integer is_primary
        integer position
        text source
        text created_at
    }
    SCRAPING_JOBS {
        integer id PK
        text status
        integer is_paused
        integer total_items
        integer completed_items
        integer failed_items
        text current_url
        text created_at
        text started_at
        text completed_at
        text error_summary
    }
    SCRAPING_JOB_ITEMS {
        integer id PK
        integer job_id FK
        text initial_url
        text final_url
        text product_key
        text status
        integer attempts
        integer http_status
        text error_type
        text error_message
        text started_at
        text completed_at
    }
    SCRAPING_RESULTS {
        integer id PK
        integer job_item_id FK
        integer product_id FK
        text initial_url
        text final_url
        text page_title
        text meta_description
        text main_text
        text raw_html_truncated
        integer raw_html_bytes
        text raw_html_sha256
        text json_ld_json
        text og_metadata_json
        text extracted_fields_json
        text status
        text scraped_at
    }
    JOB_LOGS {
        integer id PK
        integer job_id FK
        integer item_id FK
        text level
        text component
        text message
        text created_at
    }
    SYNC_HISTORY {
        integer id PK
        text spreadsheet_id
        text worksheet_name
        text sync_mode
        integer total_candidates
        integer inserted_count
        integer updated_count
        integer skipped_count
        integer failed_count
        text status
        text error_message
        text started_at
        text completed_at
    }
    APP_CONFIGURATION {
        text config_key PK
        text config_value_json
        text updated_at
    }
    SCHEMA_MIGRATIONS {
        text version PK
        text applied_at
    }

    PRODUCTS ||--o{ PRODUCT_IMAGES : "has"
    SCRAPING_JOBS ||--o{ SCRAPING_JOB_ITEMS : "contains"
    SCRAPING_JOB_ITEMS ||--o{ SCRAPING_RESULTS : "produces"
    PRODUCTS ||--o{ SCRAPING_RESULTS : "updated_from"
    SCRAPING_JOBS ||--o{ JOB_LOGS : "records"
    SCRAPING_JOB_ITEMS ||--o{ JOB_LOGS : "details"
```

## Notes
- `app_configuration` chỉ lưu cấu hình không nhạy cảm; tuyệt đối không lưu credentials, cookies hay passwords.
