# Use Case & Business Workflow (Swimlane)

- **Diagram ID**: `DIAG-BUS-001`
- **Category**: `business`
- **Mermaid Type**: `flowchart`
- **Linked Artifacts**: `FR-001`..`FR-008`, `UC-001`..`UC-006`, `ANL-001`
- **Owner**: `R03` (Business Analyst)
- **Last Updated**: `2026-12-23`
- **Sync Status**: `CURRENT`

## Purpose
Minh họa luồng nghiệp vụ đầu-cuối từ lúc Operator nạp danh sách URL đến khi sản phẩm được chuẩn hóa, lưu SQLite, xuất CSV/XLSX và đồng bộ Google Sheets.

## Diagram

```mermaid
flowchart TD
    subgraph OP["Lane: Operator"]
        A["Load URLs (Excel / Google Sheets / Manual)"]
        B["Create & Start Scraping Job"]
        C["Monitor Progress & Logs"]
        D["Inspect Product Catalog"]
        E["Trigger CSV/XLSX Export or Sheets Sync"]
        R["Cancel or Retry Failed URLs"]
    end

    subgraph SYS["Lane: Object Scraper System"]
        V["Validate URLs (SSRF & Deduplicate)"]
        W["Run Background Worker (Playwright + BS4)"]
        N["Normalize 9 Attributes & content_hash"]
        DB["Persist to SQLite (WAL)"]
        EX["Sanitize & Export CSV/XLSX"]
        GS["Batch Upsert to Google Sheets (RAW)"]
    end

    subgraph EXT["Lane: External Systems"]
        WEB["Target Product Websites"]
        GOOG["Google Sheets API v4"]
    end

    A --> B --> V
    V --> W
    W <--> WEB
    W --> N --> DB
    DB --> C
    C -->|"Errors / Stuck"| R
    R --> V
    DB --> D --> E
    E --> EX
    E --> GS
    GS <--> GOOG
```

## Notes
- Các URL vi phạm SSRF guard hoặc gặp CAPTCHA sẽ dừng và hiển thị trạng thái rõ ràng cho Operator, không tự bypass.
