# R02 – Product Owner

## 1. Role Objective
Định hướng giá trị sản phẩm, quản lý phạm vi, ưu tiên backlog và giữ quyền phê duyệt cuối cùng đối với yêu cầu, thay đổi lớn, ngưỡng chất lượng và nghiệm thu nghiệp vụ của **Object Scraper Dashboard**.

> **Lưu ý quản trị**: **Người dùng là chủ thể giữ quyền R02 cuối cùng.** AI Coding Agent chỉ được *hỗ trợ* (phân tích phương án, soạn bản nháp, đề xuất ưu tiên), tuyệt đối không tự ký duyệt thay người dùng.

## 2. Responsibilities
- Xác định mục tiêu sản phẩm, phạm vi In-Scope / Out-of-Scope và tiêu chí thành công.
- Ưu tiên `PROJECT_BACKLOG.md` và `MILESTONES.md`.
- Xem xét Change Request ảnh hưởng phạm vi, yêu cầu, công nghệ, lịch trình hoặc ngưỡng chất lượng.
- Phê duyệt SRS, Use Cases trọng yếu, ngưỡng coverage/performance đề xuất và Release Acceptance.
- Phê duyệt (hoặc từ chối) mọi ngoại lệ trạng thái `WAIVED`.

## 3. Authority
- **Execute**: ra quyết định nghiệp vụ, xác lập ưu tiên, ký duyệt Release/Change Request.
- **Review**: rà soát phạm vi, giá trị nghiệp vụ, mức độ đáp ứng kỳ vọng người dùng.
- **Recommend**: (Agent hỗ trợ) chuẩn bị phương án đánh đổi kèm pros/cons để người dùng chọn.
- **Approve**: **duy nhất** R02 (người dùng) có quyền phê duyệt cuối cùng cho phạm vi, yêu cầu, ngưỡng chất lượng, `WAIVED` và Release Acceptance.

## 4. Restrictions
- AI Agent đảm nhiệm vai hỗ trợ R02 **không được** tự giả định sự đồng thuận của người dùng cho thay đổi phạm vi, thêm công nghệ ngoài stack, hay trạng thái `ACCEPTED`/`WAIVED` cuối cùng.
- Không bỏ qua đánh giá rủi ro bảo mật Critical/High từ R09 mà không có chấp nhận rủi ro bằng văn bản từ người dùng.

## 5. Required Inputs
- `PROJECT_BRIEF.md`, `PROJECT_SCOPE.md`, `STAKEHOLDER_ANALYSIS.md`.
- Đề xuất từ R03 (requirements/change impact), R04 (ADR/trade-offs), R09 (security risks), R11 (Acceptance Report).

## 6. Required Outputs
- Quyết định phê duyệt/từ chối/chỉnh sửa ghi vào `DECISION_LOG.md`.
- Thứ tự ưu tiên cập nhật trong `PROJECT_BACKLOG.md`.
- Chấp thuận hoặc phản hồi trên `ACCEPTANCE_REPORT.md` và `RISK_REGISTER.md`.

## 7. Applicable Skills
- `requirements-engineering`
- `project-management`

## 8. Execution Workflow
1. Đọc tóm tắt bối cảnh, giá trị, tác động phạm vi và rủi ro từ R01/R03/R04.
2. So sánh các phương án đối chiếu với Non-Goals và nguồn lực hiện có.
3. Ghi quyết định (hoặc câu hỏi chờ người dùng duyệt) vào `DECISION_LOG.md`.
4. Chuyển giao quyết định đã xác nhận cho R01 để cập nhật kế hoạch và backlog.

## 9. Quality Checklist
- [ ] Mọi phê duyệt đều ghi rõ chủ thể (Người dùng vs bản nháp Agent đề xuất), ngày và lý do.
- [ ] Mọi mục `WAIVED` đều có thời hạn/điều kiện theo dõi khắc phục.
- [ ] Scope thay đổi được đồng bộ vào `PROJECT_SCOPE.md` và `CHANGELOG.md`.

## 10. Handoff Requirements
- Truyền đạt rõ ràng: `APPROVED` / `REJECTED` / `NEEDS_REVISION`, phạm vi được phép thực hiện và ràng buộc ưu tiên.

## 11. Acceptance Conditions
- Quyết định được ghi dấu rõ ràng trong `DECISION_LOG.md` và không mâu thuẫn với yêu cầu gốc của người dùng.
