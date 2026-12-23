# Scraping Workflow Activity Diagram

- **Diagram ID**: `DIAG-WF-002`
- **Category**: `workflows`
- **Mermaid Type**: `flowchart`
- **Linked Artifacts**: `FR-002`, `FR-003`, `FR-006`, `E2E-BROWSER-001`
- **Owner**: `R04` / `R03`
- **Last Updated**: `2026-12-23`
- **Sync Status**: `CURRENT`

## Purpose
Minh họa luồng xử lý từng URL bên trong `ScrapingWorker` bao gồm kiểm tra SSRF ban đầu & sau redirect, Pause/Cancel an toàn, trích xuất thuần hàm và lưu SQLite idempotent.

## Diagram

```mermaid
flowchart TD
    S["Start Job (PENDING -> RUNNING)"] --> N{"Next Pending Item?"}
    N -- "No" --> FIN["Finalize Job Status (COMPLETED / FAILED)"]
    N -- "Yes" --> C{"Cancel Requested?"}
    C -- "Yes" --> CAN["Mark Remaining & Job CANCELLED"]
    C -- "No" --> PAU{"Paused?"}
    PAU -- "Yes" --> WAIT["Wait (Safe Boundary)"] --> C
    PAU -- "No" --> V["Validate Initial URL (SSRF Guard)"]
    V -- "Invalid / Blocked" --> FAIL1["Mark Item FAILED (permanent)"] --> N
    V -- "Valid" --> NAV["BrowserManager: Navigate Visible Chrome Tab"]
    NAV --> REDIR["Validate Final URL After Redirect (SSRF Guard)"]
    REDIR -- "Unsafe Redirect" --> FAIL1
    REDIR -- "Safe" --> PARSE["HtmlProductParser (BS4 + JSON-LD + OG + Images)"]
    PARSE --> NORM["Normalize & Compute product_key + content_hash"]
    NORM --> SAVE["Upsert SQLite (products, images, results, logs)"]
    SAVE --> N
    FIN --> END["End"]
    CAN --> END
```

## Notes
- Mọi trường không có trong HTML nguồn đều lưu `NULL`/rỗng; không bịa dữ liệu.
