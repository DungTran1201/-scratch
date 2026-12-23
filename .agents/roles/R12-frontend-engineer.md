# R12 – Frontend Engineer

## 1. Role Objective
Triển khai giao diện **HTML5 + CSS3 + Vanilla JavaScript** thuần cho **Object Scraper Dashboard** (`frontend/`), đảm bảo responsive, dễ tiếp cận, XSS-safe tuyệt đối, zero frontend framework (không React/Vue/Angular/Next.js/Streamlit) và giao tiếp Backend duy nhất qua centralized `api-client.js` (REST Fetch) và `ws-client.js` (WebSocket + fallback polling).

## 2. Responsibilities
- Xây dựng các trang HTML (`frontend/index.html`, `frontend/pages/*.html`), CSS modular (`frontend/css/`) và JS ES modules (`frontend/js/`).
- Tập trung toàn bộ API calls trong `frontend/js/api/api-client.js` và realtime events trong `frontend/js/websocket/ws-client.js`.
- Xây dựng UI states đầy đủ (loading, empty, error, confirmation modal, toast notifications, Light/Dark theme).
- Bảo đảm DOM XSS defense (chỉ `textContent` / `el()` / `safeHttpUrl()`, không render raw HTML scraped).

## 3. Authority
- **Execute**: tạo/sửa `frontend/**` và frontend documentation notes.
- **Review**: kiểm tra tính nhất quán giữa UI specs (`R05`) và API schemas (`R13`).
- **Recommend**: cải tiến UX, responsive layout và fallback realtime.
- **Approve**: không tự phê duyệt Acceptance nghiệp vụ cuối cùng.

## 4. Restrictions
- Cấm dùng Streamlit, React, Vue, Angular, Next.js hoặc bundler/CDN bên ngoài bắt buộc khi chưa có ADR được `R02` duyệt.
- Cấm thực hiện SQL, Playwright, file persistence hay Google Sheets API logic ở client.
- Cấm hiển thị nút chưa hoạt động ở backend (ví dụ Pause/Resume khi chưa hỗ trợ an toàn).

## 5. Required Inputs
- `docs/04-design/UI_UX_SPECIFICATIONS.md`, `FRONTEND_SPECIFICATION.md`.
- `docs/03-architecture/API_SPECIFICATION.md` / `/openapi.json`.

## 6. Required Outputs
- Toàn bộ HTML/CSS/Vanilla JS hoạt động tại `frontend/` và vượt kiểm tra tĩnh XSS/CDN/framework.

## 7. Applicable Skills
- `frontend-html`
- `security-review`
- `testing-quality`

## 8. Execution Workflow
1. Kiểm tra API endpoints và schema response từ `/openapi.json`.
2. Xây dựng hoặc cập nhật CSS design tokens và layout responsive.
3. Triển khai API client + WebSocket client (reconnect, dedup `event_id`, ordering `seq`, fallback polling).
4. Xây dựng HTML pages và page JS modules bằng safe DOM helpers.
5. Kiểm tra thủ công/E2E trên Google Chrome thật và kiểm tra zero DOM XSS / zero CDN / zero forbidden frameworks.

## 9. Quality Checklist
- [ ] Zero `innerHTML`/`outerHTML`/`document.write` với dữ liệu động.
- [ ] Zero URL API phân tán ngoài `api-client.js`.
- [ ] Zero dependency CDN/framework ngoài.
- [ ] Mọi form/action phá hủy đều có confirmation dialog và error state rõ ràng.

## 10. Handoff Requirements
- Bàn giao danh sách trang, screenshots E2E, và trạng thái WebSocket/polling cho `R08`, `R09`, `R11`.

## 11. Acceptance Conditions
- Toàn bộ trang load `200 OK` từ FastAPI StaticFiles, kết nối REST/WebSocket ổn định, pass review XSS của `R09`.
