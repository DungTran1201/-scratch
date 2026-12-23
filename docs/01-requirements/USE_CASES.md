# Use Cases Catalog – MVP V0.1

- **Document ID**: `UC-MVP-001`
- **Status**: `ACTIVE`
- **Date**: `2026-12-23`
- **Owner**: `R03` (Business Analyst)

| UC ID | Name | Actor | Related FR | Main Flow Summary | Exception / Alternate Flow |
| --- | --- | --- | --- | --- | --- |
| `UC-001` | Setup & Launch Automation Chrome Profile | Operator | `FR-001` | Detect Chrome Stable → verify/create `%LOCALAPPDATA%\ObjectScraper\BrowserProfile` → launch visible persistent Chrome → verify via `chrome://version` | Chrome missing / profile locked → show actionable error, no random fallback, no process kill |
| `UC-002` | Submit URL & Start Scraping Job | Operator | `FR-002`, `FR-003` | Validate URLs (SSRF guard) → create job (`PENDING`) → launch Chrome if needed → navigate visibly → save initial & final URL → extract HTML/images/attributes → upsert SQLite | Invalid/SSRF URL rejected; DNS/timeout/HTTP error/empty HTML/blocked recorded clearly |
| `UC-003` | Browse & Manage Product Catalog | Operator | `FR-004` | Search, filter, sort, paginate → open product detail & image preview → open source URL → trigger retry scrape | Empty state when no products; missing fields shown as `—` (never fabricated) |
| `UC-004` | Monitor & Control Scraping Jobs | Operator | `FR-005` | View KPI metrics & Browser Status → watch live progress/logs via `@st.fragment` → Pause/Resume between URLs, Cancel, Retry failed items | Browser crash/lock logged clearly; interrupted jobs recovered on restart |
| `UC-005` | Export CSV / XLSX | Operator | `FR-006` | Choose export scope (all/selected products, scraping results, image URLs, job reports) → sanitize formula payloads → download UTF-8 CSV or OpenPyXL XLSX | Empty dataset returns valid header file |
| `UC-006` | Configure & Sync Google Sheets | Operator | `FR-007` | Configure credential path, spreadsheet ID & worksheet → validate auth → batch upsert (`RAW`) → save `sync_history` | Missing credentials → disabled cleanly with setup hint (core MVP unaffected); HTTP 429/403 handled cleanly |
