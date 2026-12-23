# Project Management Standards Policy

- **Policy ID**: `POL-PM-001`
- **Status**: `MANDATORY`
- **Applies To**: `docs/08-project-management/**`, task transitions & change control

## Rules

1. **Markdown/YAML as Initial PM Source**: Mọi trạng thái dự án, backlog, milestones, tasks, rủi ro, issues, quyết định, dependencies và changelog được quản lý minh bạch trong `docs/08-project-management/` (có thể ánh xạ sang GitHub Issues sau này).
2. **Task Required Fields (13)**: `Task ID`, `Title`, `Description`, `Related Requirement IDs`, `Assigned Role`, `Priority`, `Status`, `Dependencies`, `Planned Phase`, `Acceptance Criteria`, `Evidence`, `Created Date`, `Updated Date`.
3. **Strict Task Status Enum**: Chỉ dùng 9 trạng thái: `BACKLOG`, `READY`, `IN_PROGRESS`, `IN_REVIEW`, `BLOCKED`, `TESTING`, `ACCEPTANCE`, `COMPLETED`, `CANCELLED`.
4. **Transition Guards**:
   - `BACKLOG → READY`: đủ trường task và đạt DoR.
   - `READY → IN_PROGRESS`: dependencies đã xong hoặc có protocol/stub rõ ràng.
   - `IN_PROGRESS → IN_REVIEW`: hoàn tất tự kiểm tra và có kết quả static/unit tests (nếu là code).
   - `IN_REVIEW → TESTING`: qua review kỹ thuật/bảo mật ban đầu.
   - `TESTING → ACCEPTANCE`: QA pass và lưu Test Report.
   - `ACCEPTANCE → COMPLETED`: đạt DoD và có bằng chứng nghiệm thu hợp lệ (lưu rõ người duyệt R02 cho Release).
   - Cấm nhảy cóc bỏ qua `TESTING` hoặc `ACCEPTANCE` đối với feature task.
5. **No Fabricated Dates**: Cấm tự đặt deadline/ETA không có căn cứ; dùng thứ tự ưu tiên (`P1`–`P3`) và dependencies cho tới khi `R02` phê duyệt lịch trình.
6. **Change Management**: Mọi thay đổi tác động Scope, Requirements, Architecture, Technology, Database, Interface, hoặc Acceptance Criteria **phải** đi qua chuỗi: `Change Request → Impact Analysis → Affected Artifacts → Decision → Approval (R02) → Implementation → Testing → Documentation Update`.
7. **Risk Register Coverage**: Bắt buộc duy trì các rủi ro đặc thù: HTML đổi layout, website chặn automation, website cấm scraping, matching sai, thiếu ảnh/thông số, Google Sheets quota, lộ credentials, dữ liệu trùng lặp, worker treo, Dashboard hiển thị sai job status.
