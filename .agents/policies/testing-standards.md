# Testing Standards Policy

- **Policy ID**: `POL-TEST-001`
- **Status**: `MANDATORY`
- **Applies To**: `tests/**`, `docs/05-testing/**`

## Rules

1. **Independence**: Quy trình Testing (`R08`) độc lập hoàn toàn với Acceptance (`R11`). Test pass **không** tự động đồng nghĩa Acceptance Approved.
2. **Required Levels (7)**: Static Analysis (`ruff`, `mypy`, `bandit`), Unit Testing, Integration Testing (SQLAlchemy/SQLite WAL, FastAPI `TestClient`/WebSocket), Contract Testing, End-to-End Testing (`@pytest.mark.e2e` với FastAPI + HTML + Google Chrome Stable thật), Regression Testing, và Security Testing.
3. **Offline Determinism**:
   - Toàn bộ Unit và Contract Tests **phải** chạy offline 100%, dùng HTML fixtures đã sanitize và test doubles (fake browser/HTTP/`gspread`).
   - Cấm phụ thuộc website thật hoặc tài khoản Google thật trong Unit Tests.
   - Integration Tests với SQLite **phải** dùng DB tạm thật (`tmp_path`/`:memory:`), **cấm** mock `sqlite3` cursor.
4. **Execution Command**: Trên Windows, bắt buộc chạy `python -m pytest` bên trong `.venv` (Python `>=3.11`); cấm chạy `pytest.exe` toàn cục trỏ tới Python 3.8.
5. **Test Case Completeness**: Mọi Test Case (`TC-*`) trong `TEST_CASES.md` **phải** đủ 11 trường: `Test Case ID`, `Requirement ID`, `Test Objective`, `Preconditions`, `Test Steps`, `Input Data`, `Expected Result`, `Actual Result`, `Status`, `Evidence`, `Defect Reference`.
6. **No Silent Disabling**: Cấm xóa, comment out hoặc gắn `skip` không lý do cho test đang fail. Mọi bug fix **phải** kèm regression test tái hiện lỗi cũ.
7. **Thresholds Governance**: Cấm tự khóa cứng ngưỡng coverage hoặc performance không có căn cứ. Ngưỡng đề xuất ban đầu được gắn trạng thái `PROPOSED` trong `quality-gates.yaml` và `TEST_STRATEGY.md` để `R02` (người dùng) phê duyệt.
