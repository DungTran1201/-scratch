---
name: testing-quality
description: Plans and executes Static Analysis, Unit, Integration (SQLAlchemy/FastAPI/WebSocket), Contract, E2E (real Chrome Stable), Regression, and Security tests using pytest in .venv for Object Scraper Dashboard. Use at phase P03/P06 or for any test/defect task.
metadata:
  version: "2.0"
  phase: "P03-P06"
  owner: "R08"
  source_basis: "adapted-from-awesome-copilot-pytest-coverage-and-fastapi-e2e"
---

# Testing & Quality Engineering

## 1. Metadata & Description
- **Skill ID**: `testing-quality`
- **Primary Roles**: `R08` (QA Engineer), phối hợp `R06` (unit tests & bug fixes)
- **Description**: Xây dựng và vận hành khung kiểm thử độc lập 7 cấp độ (Static Analysis, Unit, Integration, Contract, E2E, Regression, Security) cho **Object Scraper Dashboard** dựa trên `pytest`, HTML fixtures offline, SQLAlchemy/SQLite tạm, fake adapters, FastAPI `TestClient`/WebSocket và Google Chrome Stable E2E.

## 2. Activation Conditions
- **Kích hoạt khi**: soạn `TEST_STRATEGY.md`, `TEST_PLAN.md`, `TEST_CASES.md`, `TEST_DATA.md`, viết/chạy test suites, lập Test/Defect Report, re-test và regression test, hoặc kiểm tra Quality Gate `QG-06`.
- **Không kích hoạt khi**: sửa văn bản nhỏ không tác động hành vi, dữ liệu, hay test.

## 3. Responsibilities
- Duy trì quy trình kiểm thử tách biệt với Acceptance (`R11`).
- Bảo đảm mọi `TC-*` có đầy đủ 11 trường chuẩn và liên kết `FR-*`/`AC-*`.
- Báo cáo trung thực pass/fail/skip kèm log chạy thực tế.

## 4. Inputs
- `docs/01-requirements/SRS.md`, `USE_CASES.md`, `Acceptance Criteria`.
- `SAD.md`, `DATABASE_DESIGN.md`, `INTERFACE_SPECIFICATIONS.md`, `UI_UX_SPECIFICATIONS.md`.
- `.agents/policies/testing-standards.md`, `.agents/workflows/testing-lifecycle.yaml`.

## 5. Execution Steps
1. Xác định cấp độ kiểm thử cần chạy cho thay đổi hiện tại (Static, Unit, Integration DB/FastAPI/WS, Contract, E2E `@pytest.mark.e2e`, Regression, Security).
2. Thiết kế `TC-*` đủ 11 trường bao phủ 14 nhóm kịch bản lõi (browser, URL validation, HTML extraction, image URL, normalization, dedup, SQLite tx, job management, retry/cancel, dashboard realtime, catalog, CSV/XLSX, Sheets sync, config/credentials).
3. Chuẩn bị fixtures offline đã sanitize (`tests/fixtures/`) và test doubles (fake browser/HTTP/`gspread`).
4. Thực thi trong `.venv` (Python `>=3.11`): `ruff check .`, `ruff format --check .`, `mypy src`, `python -m pytest` (tuyệt đối không gọi `pytest.exe` Python 3.8 trên PATH).
5. Ghi nhận Defect Report (`DEF-*`) cho mọi lỗi; sau khi `R06` fix phải re-test + regression test (kèm regression test case mới).
6. Đo coverage tham khảo (`--cov=object_scraper --cov-report=term-missing`); không tự khóa cứng ngưỡng bắt buộc khi `R02` chưa phê duyệt.

## 6. Outputs
- `docs/05-testing/TEST_STRATEGY.md`, `TEST_PLAN.md`, `TEST_CASES.md`, `TEST_DATA.md`, Test/Defect Reports.
- Test code tại `tests/unit/`, `tests/integration/`, `tests/contract/`, `tests/e2e/`.

## 7. Constraints
- Unit tests tuyệt đối không phụ thuộc Internet thật hoặc tài khoản Google thật.
- SQLite tests dùng DB tạm thật (`tmp_path`/`:memory:`), không mock cursor SQL.
- Không sửa code sản xuất (`src/`) để ép test pass; không xóa/skip test fail không lý do.

## 8. Quality Checklist
- [ ] Đủ 7 cấp độ kiểm thử trong chiến lược; `TC-*` đủ 11 trường chuẩn.
- [ ] Chạy bằng `.venv` + `python -m pytest`.
- [ ] Đã kiểm chứng zero dependency mạng trong Unit/Contract tests.
- [ ] Mọi bug fix đã có regression test; kết quả pass/fail/skip được lưu làm bằng chứng.
- [ ] Ngưỡng coverage/performance đề xuất được gắn trạng thái `PROPOSED` chờ `R02` duyệt.

## 9. Reference Materials
- [.agents/policies/testing-standards.md](../../policies/testing-standards.md)
- [.agents/workflows/testing-lifecycle.yaml](../../workflows/testing-lifecycle.yaml)
- [.agents/references/upstream/awesome-copilot/pytest-coverage.SKILL.md](../../references/upstream/awesome-copilot/pytest-coverage.SKILL.md)
- [.agents/skills/fastapi-backend/SKILL.md](../fastapi-backend/SKILL.md)
- [.agents/skills/frontend-html/SKILL.md](../frontend-html/SKILL.md)
