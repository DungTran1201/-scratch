# Test Strategy – Object Scraper Dashboard

- **Document ID**: `TS-001`
- **Status**: `DRAFT` *(Ngưỡng coverage/performance gắn `PROPOSED` chờ R02 phê duyệt)*
- **Date**: 2026-12-23
- **Owner**: `R08` (QA Engineer)

## 1. Purpose & Independence
Xây dựng chiến lược kiểm thử độc lập với Acceptance (`docs/06-acceptance/`). Tài liệu tuân theo [testing-standards.md](../../.agents/policies/testing-standards.md) và [testing-lifecycle.yaml](../../.agents/workflows/testing-lifecycle.yaml).

## 2. Seven Testing Levels
| Level | Tool / Runner | Môi trường | Mục tiêu |
| --- | --- | --- | --- |
| 1. Static Analysis | `ruff`, `mypy`, `bandit` | `.venv` offline | Phát hiện lỗi lint, format, security rule (`S`/`B`), type mismatch |
| 2. Unit Testing | `python -m pytest -m unit` | Offline 100% | Kiểm thử domain, parser HTML, normalization, dedup, sanitization, config |
| 3. Integration Testing | `python -m pytest -m integration` | SQLAlchemy/SQLite WAL tạm, FastAPI `TestClient`/WS | Giao dịch DB WAL, worker thread, cancel/retry, startup recovery, REST & WebSocket |
| 4. Contract Testing | `python -m pytest -m contract` | Offline (fake clients) | Schema CSV/XLSX round-trip, fake `gspread` API v4 contract |
| 5. End-to-End Testing | Playwright + Uvicorn + HTML (`-m e2e`) | Local controlled HTTP server | Luồng FastAPI → Chrome Stable thật (`chrome://version`) → WS → HTML Dashboard → XLSX |
| 6. Regression Testing | `python -m pytest` full suite | `.venv` controlled | Đảm bảo sửa lỗi/tính năng mới không phá vỡ hành vi cũ |
| 7. Security Testing | `python -m pytest -m security` + R09 review | Offline | SSRF, XSS, SQLi, formula injection, path traversal, secret redaction |

## 3. Proposed Quality Thresholds (Chờ R02 phê duyệt)
| Metric | Proposed Value | Status | Rationale |
| --- | --- | --- | --- |
| Core Logic Coverage (`domain`, parsers, storage, export, sheets sync, SSRF guard) | `>= 85%` | `PROPOSED` | Nhánh logic rủi ro cao; không ép 100% cơ học với UI glue code |
| Dashboard fragment poll interval | `2s` | `PROPOSED` | Cân bằng realtime UX và tải đọc SQLite WAL |
| Critical / High defects open at `QG-06` | `0` | `MANDATORY` | Tiêu chuẩn chất lượng nền tảng |

## 4. Environment Mandate
Luôn chạy trong `.venv` (Python `>=3.11`) bằng `python -m pytest` để tránh gọi nhầm `pytest.exe` (Python 3.8) đang có trên `PATH`.
