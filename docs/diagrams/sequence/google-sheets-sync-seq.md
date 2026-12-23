# Google Sheets Integration Sequence Diagram

- **Diagram ID**: `DIAG-SEQ-003`
- **Category**: `sequence`
- **Mermaid Type**: `sequenceDiagram`
- **Linked Artifacts**: `FR-007`, `ADR-0003`
- **Owner**: `R04` / `R07`
- **Last Updated**: `2026-12-23`
- **Sync Status**: `CURRENT`

## Purpose
Thể hiện luồng đồng bộ Google Sheets độc lập, batch upsert idempotent và ghi `sync_history` mà không ảnh hưởng chức năng scraping cục bộ khi thiếu credentials.

## Diagram

```mermaid
sequenceDiagram
    actor Op as Operator
    participant UI as Google Sheets Page
    participant SVC as SheetsService
    participant DB as SQLite (products + sync_history)
    participant GS as GoogleSheetsClient (gspread)
    participant API as Google Sheets API v4

    Op->>UI: Click "Sync Now"
    UI->>SVC: sync_products(config, force)
    alt Missing credentials / spreadsheet ID
        SVC-->>UI: NotConfigured (core MVP unaffected)
    else Configured
        SVC->>DB: read products snapshot (short read tx)
        SVC->>GS: batch_upsert(products, force)
        GS->>API: read existing sheet rows (product_key + hash)
        GS->>API: batch_update (changed) & append_rows (new) [RAW]
        alt HTTP 429 / 5xx
            API-->>GS: Transient APIError
            GS->>GS: exponential backoff + retry
        else Success
            API-->>GS: OK
            GS-->>SVC: SyncResult (inserted/updated/skipped)
        end
        SVC->>DB: INSERT sync_history
        SVC-->>UI: Display SyncResult & history
    end
```

## Notes
- Không giữ transaction SQLite mở khi gọi `Google Sheets API v4`.
- Dùng `value_input_option="RAW"` và sanitize công thức chống formula injection.
