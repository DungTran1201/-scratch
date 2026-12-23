---
name: project-management
description: Manages project status, roadmap, backlog, milestones, task tracking, risk/issue/decision/dependency registers, changelog, and change requests for Object Scraper Dashboard. Use when planning tasks, updating statuses, assessing change impacts, or producing progress/pilot reports.
metadata:
  version: "1.0"
  phase: "P00-P07"
  owner: "R01"
  source_basis: "custom-repo-skill"
---

# Project Management

## 1. Metadata & Description
- **Skill ID**: `project-management`
- **Primary Roles**: `R01` (Orchestrator), `R02` (Product Owner — hỗ trợ chuẩn bị quyết định)
- **Description**: Điều phối tiến độ, task lifecycle, milestones, rủi ro, issues, dependencies, change requests và báo cáo trạng thái dựa trên Markdown/YAML trong `docs/08-project-management/` (sẵn sàng tích hợp GitHub Issues sau này).

## 2. Activation Conditions
- **Kích hoạt khi**: khởi tạo/cập nhật task, đổi trạng thái task, đánh giá Change Request, cập nhật rủi ro/blocker/quyết định, lập progress report hoặc pilot workflow report.
- **Không kích hoạt khi**: sửa nhỏ nội bộ code không đổi trạng thái task, rủi ro, phạm vi hay quyết định.

## 3. Responsibilities
- Duy trì tính nhất quán giữa `PROJECT_STATUS.md`, `TASK_TRACKING.md`, `PROJECT_BACKLOG.md`, `MILESTONES.md`, `RISK_REGISTER.md`, `ISSUE_LOG.md`, `DECISION_LOG.md`, `DEPENDENCY_REGISTER.md`, và `CHANGELOG.md`.
- Kiểm soát điều kiện chuyển trạng thái task (DoR trước `IN_PROGRESS`, DoD trước `COMPLETED`, Acceptance độc lập trước `ACCEPTED`).
- Điều phối quy trình Change Request (Impact Analysis → Affected Artifacts → Approval của R02 → Thực thi → Kiểm thử → Cập nhật tài liệu).

## 4. Inputs
- `.agents/workflows/project-management-lifecycle.yaml`, `.agents/policies/project-management-standards.md`.
- `.agents/governance/capability-dependencies.yaml`, `quality-gates.yaml`, `role-permissions.yaml`.
- Báo cáo đầu ra từ các vai trò chuyên môn (R03–R11).

## 5. Execution Steps
1. **Task Tracking**: đảm bảo mỗi task có đủ 13 trường (`Task ID`, `Title`, `Description`, `Related Requirement IDs`, `Assigned Role`, `Priority`, `Status`, `Dependencies`, `Planned Phase`, `Acceptance Criteria`, `Evidence`, `Created Date`, `Updated Date`).
2. **Enforce Status Transitions**: chỉ chuyển `BACKLOG → READY` khi đạt DoR; `TESTING → ACCEPTANCE` khi QA pass; `ACCEPTANCE → COMPLETED` khi có bằng chứng nghiệm thu hợp lệ (không đồng nhất code xong với accepted).
3. **Milestone & Roadmap Hygiene**: sắp xếp theo thứ tự ưu tiên & dependencies; **không** tự bịa ngày hoàn thành/deadline khi chưa được R02 phê duyệt.
4. **Risk & Issue Management**: chấm `Probability × Impact → Severity`, ghi `Mitigation`, `Contingency`, `Owner`, `Status`; mở Issue ngay khi có blocker hoặc defect nghiêm trọng.
5. **Change Request Flow**: phân tích tác động lên Scope/Requirements/Architecture/DB/Interface/AC, liệt kê artifacts bị ảnh hưởng, trình R02 quyết định và ghi `DECISION_LOG.md` trước khi triển khai.
6. **Reporting**: tổng hợp báo cáo trung thực trong `PROGRESS_REPORTS/` hoặc `PROJECT_STATUS.md` (nêu rõ cái gì đã làm, đang chờ duyệt, bị chặn, và bằng chứng).

## 6. Outputs
- Cập nhật đồng bộ các sổ quản lý trong `docs/08-project-management/`.
- Progress Reports (`docs/08-project-management/PROGRESS_REPORTS/`) hoặc Pilot Report.

## 7. Constraints
- Không tự ý đặt deadline không có căn cứ.
- Không chuyển trạng thái task khi thiếu điều kiện/bằng chứng bắt buộc.
- Không tự phê duyệt thay đổi phạm vi/kiến trúc thay R02.

## 8. Quality Checklist
- [ ] Mọi task dùng đúng enum trạng thái (`BACKLOG`, `READY`, `IN_PROGRESS`, `IN_REVIEW`, `BLOCKED`, `TESTING`, `ACCEPTANCE`, `COMPLETED`, `CANCELLED`).
- [ ] Mọi rủi ro đặc thù scraper (HTML thay đổi, anti-bot, robots.txt, matching sai, thiếu ảnh, quota Sheets, lộ credentials, trùng lặp, worker treo, sai job status) đã có trong `RISK_REGISTER.md`.
- [ ] Change Requests có bản ghi Impact Analysis và quyết định R02 rõ ràng.
- [ ] `CHANGELOG.md` đồng bộ với thay đổi thực tế.

## 9. Reference Materials
- [.agents/policies/project-management-standards.md](../../policies/project-management-standards.md)
- [.agents/workflows/project-management-lifecycle.yaml](../../workflows/project-management-lifecycle.yaml)
- [.agents/templates/meeting-decision-record-template.md](../../templates/meeting-decision-record-template.md)
