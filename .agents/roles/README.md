# Agent Roles Directory (R01–R14)

Hệ thống 14 vai trò chuyên biệt cho **Object Scraper Dashboard** (cập nhật theo [ADR-0004](../../docs/03-architecture/adrs/ADR-0004-fastapi-html-frontend-migration.md): FastAPI + HTML5/CSS3/Vanilla JS). Quyền hạn chi tiết theo mô hình **Execute / Review / Recommend / Approve** được định nghĩa duy nhất tại [role-permissions.yaml](../governance/role-permissions.yaml).

> **Trung thực về môi trường thực thi**: Nếu nền tảng chỉ chạy **một AI Coding Agent**, Agent được phép đảm nhiệm tuần tự nhiều vai trò theo từng stage (`Stage-based Role Switching`), nhưng phải ghi tách biệt tên vai trò trong handoff/báo cáo. Không được tuyên bố có nhiều agent độc lập khi nền tảng thực tế không hỗ trợ. **R02 (Product Owner)** do **người dùng** giữ quyền phê duyệt cuối cùng.

| Role ID | Tên vai trò | File |
| --- | --- | --- |
| `R01` | Orchestrator | [R01-orchestrator.md](./R01-orchestrator.md) |
| `R02` | Product Owner | [R02-product-owner.md](./R02-product-owner.md) |
| `R03` | Business Analyst | [R03-business-analyst.md](./R03-business-analyst.md) |
| `R04` | Solution Architect | [R04-solution-architect.md](./R04-solution-architect.md) |
| `R05` | UI/UX Designer | [R05-ui-ux-designer.md](./R05-ui-ux-designer.md) |
| `R06` | Software Engineer | [R06-software-engineer.md](./R06-software-engineer.md) |
| `R07` | Data Engineer | [R07-data-engineer.md](./R07-data-engineer.md) |
| `R08` | QA Engineer | [R08-qa-engineer.md](./R08-qa-engineer.md) |
| `R09` | Security Reviewer | [R09-security-reviewer.md](./R09-security-reviewer.md) |
| `R10` | Technical Writer | [R10-technical-writer.md](./R10-technical-writer.md) |
| `R11` | Acceptance Reviewer | [R11-acceptance-reviewer.md](./R11-acceptance-reviewer.md) |
| `R12` | Frontend Engineer | [R12-frontend-engineer.md](./R12-frontend-engineer.md) |
| `R13` | Backend Engineer | [R13-backend-engineer.md](./R13-backend-engineer.md) |
| `R14` | Browser Automation Engineer | [R14-browser-automation-engineer.md](./R14-browser-automation-engineer.md) |
