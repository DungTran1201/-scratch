# Tests Directory

Tổ chức kiểm thử theo cấp độ độc lập trong [TEST_STRATEGY.md](../docs/05-testing/TEST_STRATEGY.md):

| Thư mục | Cấp độ | Yêu cầu môi trường |
| --- | --- | --- |
| `unit/` | Unit tests cho domain, parser HTML, processing, sanitization, config | **100% offline**, dùng fixtures & test doubles |
| `integration/` | Kiểm thử tích hợp SQLite tạm (`tmp_path`), worker lifecycle, pipelines | Không gọi Internet thật hay Google Sheets thật |
| `contract/` | Kiểm thử schema & adapter contract (fake `gspread`, CSV/XLSX round-trip) | **100% offline** |
| `e2e/` | E2E trên FastAPI/Uvicorn thật + HTML5/CSS3/Vanilla JS + WebSocket + Google Chrome Stable thật (local controlled HTTP server) | Đánh dấu `@pytest.mark.e2e` cho browser tests |
| `fixtures/` | HTML sản phẩm đã sanitize, payload JSON/YAML mẫu (không chứa secret/PII) | Commit an toàn |

> Luôn chạy bằng `python -m pytest` trong `.venv` (Python `>=3.11`), tránh gọi `pytest.exe` toàn cục nếu `PATH` trỏ về Python 3.8.
