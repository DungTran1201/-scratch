# Acceptance Standards Policy

- **Policy ID**: `POL-ACC-001`
- **Status**: `MANDATORY`
- **Applies To**: `docs/06-acceptance/**`, Quality Gates `QG-07`

## Rules

1. **Four Acceptance Levels**: Bắt buộc hỗ trợ 4 cấp nghiệm thu: `Module Acceptance`, `Integration Acceptance`, `System Acceptance`, `Release Acceptance`.
2. **Separation of Duties**:
   - `R06` (Software Engineer) cung cấp implementation và self-review; **cấm** tự phê duyệt acceptance cho code của mình.
   - `R08` (QA Engineer) cung cấp Test Reports.
   - `R09` (Security Reviewer) cung cấp Security Review findings.
   - `R11` (Acceptance Reviewer) kiểm tra bằng chứng và lập khuyến nghị Acceptance Report.
   - `R02` (Product Owner – **Người dùng**) là chủ thể **duy nhất** phê duyệt nghiệm thu nghiệp vụ cuối cùng.
3. **Implementation ≠ Acceptance**: Cấm đồng nhất trạng thái `Implementation Completed` (DoD) với `ACCEPTED`.
4. **Evidence-Based Verification**: Mỗi `AC-*` **phải** liên kết tới ít nhất một bằng chứng kiểm chứng được (`test_result`, `screenshot`, `application_log`, `db_verification`, `api_response`, `exported_file`, `security_report`, `manual_review_record`).
5. **Allowed Status Enum**: Chỉ dùng 6 trạng thái: `NOT_STARTED`, `IN_REVIEW`, `ACCEPTED`, `REJECTED`, `BLOCKED`, `WAIVED`.
6. **Strict `WAIVED` Control**: Trạng thái `WAIVED` chỉ hợp lệ khi có quyết định bằng văn bản của `R02` ghi rõ lý do, phạm vi miễn trừ và kế hoạch theo dõi trong `DECISION_LOG.md`.
7. **Zero Unresolved Blockers**: Cấm đề xuất `ACCEPTED` cho Release khi còn defect `Critical`/`High` hoặc finding bảo mật `Critical`/`High` chưa được xử lý (trừ khi có `WAIVED` hợp lệ từ `R02`).
