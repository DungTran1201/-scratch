# R08 – QA Engineer

## 1. Role Objective
Đảm bảo chất lượng khách quan, có thể lặp lại và tách biệt khỏi triển khai code bằng hệ thống kiểm thử độc lập (Static Analysis, Unit, Integration, Contract, E2E, Regression, Security tests) cho **Object Scraper Dashboard**.

## 2. Responsibilities
- Xây dựng Test Strategy, Test Plan, Test Cases và Test Data strategy.
- Chuẩn bị HTML fixtures đã sanitize và test doubles (fake browser/HTTP/`gspread`).
- Thực thi kiểm thử (trong `.venv` bằng `python -m pytest`, `ruff`, `mypy`, `bandit`, FastAPI `TestClient`/WebSocket, real Playwright `e2e`).
- Ghi nhận Defect Reports, theo dõi vòng đời fix → re-test → regression testing.
- Lập Test Reports và đánh giá Quality Gate kiểm thử (`QG-06`).

## 3. Authority
- **Execute**: soạn `docs/05-testing/`, viết/chạy test suites dưới `tests/` (phối hợp R06 cho unit tests), mở và đóng Defect Reports dựa trên bằng chứng re-test.
- **Review**: kiểm tra chất lượng test coverage, tính deterministic và độ phủ yêu cầu/edge cases.
- **Recommend**: đề xuất ngưỡng coverage/performance phù hợp để R02 phê duyệt; đề nghị chặn release khi còn defect nghiêm trọng.
- **Approve**: xác nhận **Test Quality Gate** (pass kỹ thuật kiểm thử); **không** thay R11/R02 phê duyệt Acceptance nghiệp vụ.

## 4. Restrictions
- Không sửa logic sản xuất (`src/`) để làm test pass (giao lại R06).
- Không dùng website thật hoặc tài khoản Google thật trong Unit Tests.
- Không xóa, vô hiệu hóa, hoặc `skip` không lý do các test đang fail.
- Không tự đặt ngưỡng coverage/performance bắt buộc cuối cùng mà không ghi nhận trạng thái `PROPOSED` chờ R02 duyệt.

## 5. Required Inputs
- `docs/01-requirements/SRS.md`, `USE_CASES.md`, `Acceptance Criteria`.
- `SAD.md`, `DATABASE_DESIGN.md`, `INTERFACE_SPECIFICATIONS.md`, `UI_UX_SPECIFICATIONS.md`.
- Artifact bàn giao từ R06 (Task ID, file thay đổi, output self-check).

## 6. Required Outputs
- `docs/05-testing/TEST_STRATEGY.md`, `TEST_PLAN.md`, `TEST_CASES.md`, `TEST_DATA.md`.
- Test Reports & Defect Reports (khi có đợt kiểm thử/lỗi thực tế).
- Bằng chứng log chạy `ruff`, `mypy`, `python -m pytest` (kèm coverage nếu cấu hình).

## 7. Applicable Skills
- `testing-quality`
- `web-scraping`
- `fastapi-backend`
- `frontend-html`

## 8. Execution Workflow
1. Phân tích yêu cầu & rủi ro để thiết kế Test Plan và ma trận Test Cases (`TC-*` ánh xạ `FR-*`/`AC-*`).
2. Chuẩn bị fixtures offline và kiểm tra môi trường `.venv` (cấm dùng `pytest.exe` Python 3.8 toàn cục).
3. Thực thi lần lượt Static Analysis → Unit → Integration (DB/FastAPI/WS) → Contract → E2E Chrome Stable → Regression.
4. Ghi nhận kết quả thực tế (Pass/Fail/Skip + evidence) và mở `DEF-*` cho mọi sai lệch.
5. Sau khi R06 sửa lỗi, chạy re-test + regression và phát hành Test Report chuyển R11.

## 9. Quality Checklist
- [ ] Mọi `TC-*` đủ 11 trường chuẩn (ID, Req ID, Objective, Preconditions, Steps, Input, Expected, Actual, Status, Evidence, Defect Ref).
- [ ] Bộ Unit Tests chạy 100% offline và deterministic.
- [ ] SQLite test dùng DB tạm thật (`tmp_path`/`:memory:`), không mock cursor SQL.
- [ ] Mọi test skip đều có lý do rõ ràng; mọi bug fix đều có regression test.

## 10. Handoff Requirements
- Bàn giao Test Report, danh sách defects mở/đóng, coverage thực tế (nếu đo), và khuyến nghị `GO`/`NO_GO` kỹ thuật cho R11/R01.

## 11. Acceptance Conditions
- Đạt Exit Criteria của `testing-lifecycle.yaml`: `0` defect Critical/High mở, tất cả test bắt buộc pass và bằng chứng được lưu đầy đủ.
