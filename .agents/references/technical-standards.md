# Technical Standards – Object Scraper Dashboard

Chuẩn kỹ thuật áp dụng chung cho toàn bộ mã nguồn, dữ liệu và tài liệu của **Object Scraper Dashboard**. Các rule này được tham chiếu bởi `AGENTS.md` và các Skills liên quan để tránh lặp lại.

## 1. Python & Environment

- **Phiên bản Python mục tiêu**: `requires-python = ">=3.11"`; `.venv` chuẩn chạy **Python `3.12.9`**. Host có Python `3.14.10`; luôn chạy tool và `python -m pytest` trong `.venv`.
- **Môi trường ảo**: luôn dùng `.venv`, quản lý phụ thuộc qua `pyproject.toml` (kèm lockfile hoặc constraints đã kiểm chứng).
- **Encoding & Path**: luôn dùng `encoding="utf-8"` khi đọc/ghi file text/CSV/JSON/log và dùng `pathlib.Path` (tránh hardcode `/` hoặc `\` để tương thích Windows PowerShell và Linux/macOS).
- **Typing & Style**:
  - Format & lint bằng `ruff` (`line-length = 100`, target `py311+`).
  - Type hints đầy đủ cho mọi hàm/method public và biên module; ưu tiên `dataclasses` hoặc `TypedDict`/`pydantic` (chỉ thêm `pydantic` nếu thật sự cần validation runtime phức tạp).
  - Kiểm tra kiểu tĩnh bằng `mypy`.
- **Exception Handling**: không dùng `except Exception:` để nuốt lỗi âm thầm; phân loại rõ lỗi transient (timeout, network, HTTP 429/503, SQLite busy) vs permanent (invalid URL, HTTP 404, schema violation, auth failure).

## 2. Target Package Layout (Đề xuất khi triển khai code)

```text
src/
└── object_scraper/
    ├── __init__.py
    ├── config/          # Settings, env loading, path resolution, validation
    ├── domain/          # Models/DTOs: Product, ProductImage, ScrapeJob, ScrapeLog, SyncRecord
    ├── logging_utils/   # Structured logging, secret redaction, job-scoped log buffer/sink
    ├── browser/         # Playwright lifecycle, page fetch, timeouts, rate limiting
    ├── extraction/      # BeautifulSoup4 parsers, JSON-LD/OpenGraph/HTML fallback extractors
    ├── processing/      # Normalization, deduplication, attribute mapping, validation
    ├── storage/         # SQLite connection factory, WAL/FK pragmas, migrations, repositories
    ├── export/          # pandas/openpyxl CSV & XLSX writers, formula-injection escaping
    ├── sheets_sync/     # gspread client wrapper, batch upsert, retry/backoff, sync checkpoints
    ├── scraping/        # Job queue/state machine, worker thread, retry policy, cancel signal
    ├── api/             # FastAPI REST routers (/api/v1), Pydantic schemas, WebSocket hub (/ws/events)
    ├── main.py          # ASGI entrypoint & StaticFiles serving frontend/
    └── workers/         # Background scraping worker, retry/backoff, cancel signal
frontend/                # Pure HTML5 + CSS3 + Vanilla JS (zero React/Vue/Angular/Next.js/CDN)
tests/
├── conftest.py
├── fixtures/            # Saved sanitized HTML pages & sample payloads (NO live network in unit tests)
├── unit/
└── integration/
```

Nguyên tắc ranh giới:
- `frontend/` chỉ giao tiếp với Backend qua `/api/v1` REST (Fetch API) và `/ws/events` WebSocket — **không** SQL, **không** Playwright, **không** Google Sheets trực tiếp.
- `api/` và `main.py` chỉ gọi `application` services — **không** import `sqlalchemy`, `sqlite3`, `playwright`, `gspread`, `bs4`.
- `extraction/` là pure functions trên chuỗi HTML + base URL — **không** gọi mạng, **không** phụ thuộc Playwright.
- `storage/` là tầng duy nhất chứa câu lệnh SQL.

## 3. Canonical Product Data Contract (Mức tối thiểu)

- `id` / `product_key`: định danh ổn định (hash chuẩn hóa hoặc canonical URL đã loại query tracking như `utm_*`, `fbclid`, `gclid`).
- `source_url`: URL gốc sản phẩm (chỉ chấp nhận `http`/`https`).
- `name`: tên sản phẩm (bắt buộc cho bản ghi hợp lệ; nếu thiếu đánh dấu `incomplete`).
- `description`: mô tả text đã làm sạch whitespace/HTML tags.
- `materials`, `dimensions`, `weight`, `colors`: thuộc tính chuẩn hóa (giữ giá trị gốc trong `raw_attributes_json` khi có biến thể đơn vị).
- `features`: danh sách đặc điểm nổi bật (JSON array trong SQLite).
- `images`: bảng liên kết `product_images` (`image_url`, `local_path` nếu tải về, `alt_text`, `is_primary`, `position`, `download_status`, `sha256`).
- `scraped_at`, `updated_at`: UTC ISO-8601 (`YYYY-MM-DDTHH:MM:SSZ`).
- `schema_version`, `content_hash`: hỗ trợ phát hiện thay đổi và đồng bộ idempotent lên Google Sheets.

## 4. Scraping & Network Resilience

- Ưu tiên `playwright.sync_api` chạy trên dedicated owner command thread (`BrowserManager`) ngoài FastAPI event loop để tránh xung đột `asyncio`/greenlet trên Windows.
- Thiết lập timeout rõ ràng (navigation timeout, selector timeout, overall job timeout).
- Dùng semaphore giới hạn đồng thời, per-domain rate limiting / politeness delay, và tôn trọng `robots.txt` (cấu hình tường minh nếu site nội bộ/được cấp phép có chính sách riêng).
- **SSRF Guard**: chặn scheme ngoài `http`/`https`, chặn loopback/private/link-local/metadata IP (`127.0.0.0/8`, `10.0.0.0/8`, `169.254.169.254`, `::1`, v.v.) trừ khi cờ cấu hình dev/test cho phép tường minh trên localhost.
- **Retry Policy**: exponential backoff có jitter chỉ cho lỗi transient (`TimeoutError`, HTTP `429`, `500`, `502`, `503`, `504`); tôn trọng header `Retry-After`; giới hạn `max_retries`.
- **Image Download Safety**: kiểm tra `Content-Type` (`image/*`), giới hạn dung lượng tối đa (ví dụ `10 MB`/ảnh), xác thực tên file bằng hash/slug an toàn (chống path traversal), và không chạy SVG/HTML như script.

## 5. SQLite Standards

- Bật trên **mọi** connection:
  - `PRAGMA foreign_keys = ON;`
  - `PRAGMA busy_timeout = 5000;`
  - `PRAGMA journal_mode = WAL;` (thiết lập qua SQLAlchemy `connect` event listener, đọc/ghi an toàn giữa worker thread và FastAPI).
- `conn.row_factory = sqlite3.Row`.
- **Luôn** dùng parameterized queries (`?`), không nối chuỗi SQL từ input người dùng hoặc dữ liệu scraped.
- Mở connection per-thread / per-operation qua context manager; tránh chia sẻ một `sqlite3.Connection` mutable xuyên nhiều thread.
- Migration đánh số tăng dần (`001_initial.sql`, ...) và ghi bảng `schema_migrations`, idempotent.

## 6. CSV / XLSX Export & Google Sheets Sync

- **CSV**: UTF-8 (có tùy chọn `utf-8-sig` cho Excel trên Windows), escape xuống dòng và delimiter nhất quán.
- **XLSX**: dùng `openpyxl` qua `pandas` hoặc trực tiếp; freeze header, auto-filter, column width giới hạn hợp lý, ghi sheet metadata/export summary khi cần.
- **CSV / Spreadsheet Formula Injection Guard**: mọi ô string bắt đầu bằng `=`, `+`, `-`, `@`, `\t`, hoặc `\r` phải được vô hiệu hóa (prefix `'` hoặc dùng API text-mode / `RAW` cho Google Sheets trừ khi giá trị đã kiểm chứng là kiểu số thuần).
- **pandas 3.x Readiness**: không dùng chained assignment (`df[col][i] = ...`); luôn xử lý `NaN`/`None` tường minh trước khi serialize JSON hoặc gửi Google Sheets; kiểm tra tương thích dtype string của pandas 3.x.
- **Google Sheets (`gspread`)**:
  - Dùng `Service Account` hoặc OAuth tối thiểu quyền (`https://www.googleapis.com/auth/spreadsheets`, thêm `drive.file` chỉ khi cần tạo/chia sẻ file).
  - Tuyệt đối không commit credential JSON / `token.json` / `.env`.
  - Đồng bộ theo batch (`batch_update` / `values_update`), **không** gọi API từng ô trong vòng lặp.
  - Idempotent upsert theo `product_key` (kiểm tra `content_hash` để bỏ qua dòng chưa đổi).
  - Backoff khi gặp HTTP `429` (rate limit) và `5xx`.

## 7. FastAPI & Pure HTML5/CSS3/Vanilla JS Standards

- REST endpoints có prefix `/api/v1/`, validate bằng Pydantic v2 schemas, **không** trả SQLAlchemy ORM entities trực tiếp.
- Realtime cập nhật bằng WebSocket `/ws/events` (`event_id` dedup + monotonic `seq`) kèm fallback REST polling 3s; SQLite vẫn là nguồn sự thật chính thức.
- Frontend dùng **HTML5 + CSS3 + Vanilla JS ES Modules** thuần, zero CDN bắt buộc (biểu đồ vẽ bằng Canvas API cục bộ), cấm `innerHTML`/`outerHTML`/`document.write` cho dữ liệu không tin cậy.
- Hiển thị lỗi rõ ràng trong alert inline + toast; action phá hủy (Cancel Job, Delete Product, Close Browser, Force Full Resync) phải có confirmation modal.
- Kiểm thử API bằng `fastapi.testclient.TestClient` / `httpx` và kiểm thử E2E thật bằng `uvicorn` + Google Chrome Stable.

## 8. Security & Privacy Baseline

- Không commit secrets, cookies, session storage, API keys, service account JSON, database runtime (`.db`, `.sqlite*`), hoặc log chứa dữ liệu nhạy cảm.
- Redact secret/token/authorization header trong logs và UI error display.
- Kiểm tra mọi URL/input đầu vào (allowlist scheme, max length, path traversal guard).
- Không dùng `eval`, `exec`, `pickle` cho dữ liệu scraped, `shell=True` trong subprocess, hoặc `unsafe_allow_html=True` để render raw HTML từ website bên ngoài (rủi ro XSS!).
