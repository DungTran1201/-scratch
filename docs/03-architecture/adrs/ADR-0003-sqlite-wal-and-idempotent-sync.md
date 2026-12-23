# ADR-0003: SQLite WAL Persistence & Independent Google Sheets Batch Sync

- **ADR ID**: `ADR-0003`
- **Status**: `ACCEPTED`
- **Date**: `2026-12-23`
- **Owner**: `R04` / `R07`
- **Related Requirements**: `FR-006`, `FR-007`, `NFR-001`, `NFR-003`

## 1. Context
Ứng dụng chạy cục bộ cần lưu đồng thời tiến trình job từ worker thread và đọc hiển thị realtime qua FastAPI/WebSocket lên HTML Dashboard, đồng thời hỗ trợ Google Sheets sync như tính năng tùy chọn độc lập (không bắt buộc credentials).

## 2. Decision
1. SQLAlchemy 2.x + SQLite (`stdlib`) làm single source of truth với `PRAGMA journal_mode = WAL`, `PRAGMA foreign_keys = ON`, `PRAGMA busy_timeout = 5000`, session scoped per-operation qua context manager.
2. Lưu `raw_html` có giới hạn (`512 KB`/bản ghi mặc định) trong `scraping_results` để tránh phình DB.
3. Google Sheets sync (`gspread` + `google-auth`) chạy hoàn toàn độc lập với scraping: batch update/append theo chunk, `value_input_option="RAW"`, sanitize công thức, lưu `sync_history`, không giữ transaction SQLite mở khi gọi API ngoài.

## 3. Alternatives Considered
| Option | Pros | Cons | Rejection Rationale |
| --- | --- | --- | --- |
| PostgreSQL / Docker DB | Concurrent write lớn | Cài đặt nặng, ngoài stack MVP | Vi phạm Constraints / YAGNI |
| Đồng bộ trực tiếp Sheets trong loop scrape | Ít code hơn | Lỗi quota/thiếu creds làm hỏng job scraping | Vi phạm `FR-007` độc lập |

## 4. Consequences
- **Positive**: Zero infra ngoài, chạy được ngay cả khi offline/chưa cấu hình Google Sheets, retry/upsert idempotent theo `product_key`.
- **Negative / Trade-offs**: Phù hợp single-machine; cần dùng `Connection.backup()` khi backup DB đang chạy WAL.
