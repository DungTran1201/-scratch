# User Stories – MVP V0.1

- **Document ID**: `US-MVP-001`
- **Status**: `ACTIVE`
- **Date**: `2026-12-23`
- **Owner**: `R03` (Business Analyst)

| Story ID | Req ID | Priority | Statement |
| --- | --- | --- | --- |
| `US-001` | `FR-001` | `P1` | As an Operator, I want the app to detect Google Chrome Stable and launch my dedicated persistent automation profile so that I can log in once manually and reuse the session safely without touching personal Chrome profiles. |
| `US-002` | `FR-002` | `P1` | As an Operator, I want to enter product URLs, reject invalid/unsafe URLs, and record both initial and final redirected URLs so that I always know exactly which page was scraped. |
| `US-003` | `FR-003` | `P1` | As an Operator, I want Chrome to visibly navigate to each URL and extract HTML text, metadata, JSON-LD, images, and available product attributes without inventing missing values. |
| `US-004` | `FR-004` | `P1` | As an Operator, I want to search, filter, sort, paginate, inspect product details/images, open source links, and retry scraping from the Product Catalog. |
| `US-005` | `FR-005` | `P1` | As an Operator, I want a Dashboard showing live metrics, Browser Profile Status, realtime job progress, logs, cancel, pause/resume (safe boundary), and retry controls. |
| `US-006` | `FR-006` | `P1` | As an Operator, I want products saved in SQLite without unintended duplicates on retry, and to export CSV/XLSX files with intact Vietnamese Unicode and formula-injection safety. |
| `US-007` | `FR-007` | `P2` | As an Operator, I want optional Google Sheets sync configuration, batch upsert, sync history, and clear API error reporting without blocking local MVP usage when credentials are missing. |
