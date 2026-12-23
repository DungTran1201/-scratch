# Test Plan – Object Scraper Dashboard

- **Document ID**: `TP-001`
- **Status**: `DRAFT` *(Sẵn sàng kích hoạt khi triển khai P04–P06)*
- **Date**: 2026-12-23
- **Owner**: `R08` (QA Engineer)

## 1. Scope (14 Project-Specific Test Coverage Areas)
1. Browser Automation (`playwright.sync_api` lifecycle & cleanup)
2. URL Validation & SSRF Guard (scheme, private/metadata IP, redirects)
3. HTML Extraction (JSON-LD, OpenGraph, semantic HTML/tables, lỗi/rỗng)
4. Image URL Extraction (relative `urljoin`, `srcset`, lazy-load, dedup)
5. Product Data Normalization (9 thuộc tính chuẩn + `raw_attributes_json`)
6. Duplicate Detection (`product_key` canonical URL & `content_hash`)
7. SQLite Transactions (WAL, FK cascade, busy_timeout, concurrent R/W)
8. Job Management (create, state transitions, progress counts, startup recovery)
9. Retry and Cancellation (transient backoff vs permanent/blocked, cancel token)
10. Dashboard Realtime Updates (`@st.fragment` polling via `AppTest`)
11. Product Catalog (search, filter, detail view, empty state)
12. CSV/XLSX Export (UTF-8 tiếng Việt, openpyxl formatting, formula injection)
13. Google Sheets Synchronization (batch upsert, idempotency, `RAW` mode, 429/403)
14. Configuration & Credential Handling (env loading, fail-fast, log redaction)

## 2. Entry & Exit Criteria
- **Entry**: Task đạt `QG-05` (tích hợp xong); `.venv` có đầy đủ dev deps; fixtures offline sẵn sàng.
- **Exit (`QG-06`)**: Static analysis & test suites bắt buộc pass; `0` defect `CRITICAL`/`HIGH` mở; `SECURITY_REVIEW.md` không có finding `CRITICAL`/`HIGH` mở (trừ `WAIVED` từ R02).

## 3. Defect Handling Cycle
`OPEN → IN_PROGRESS (R06) → FIXED → RETESTING (R08) → CLOSED` (kèm regression `TC-*`).
