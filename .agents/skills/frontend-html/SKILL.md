---
name: frontend-html
description: Builds pure HTML5, CSS3, and Vanilla JavaScript dashboard UI (no React/Vue/Streamlit) communicating exclusively with FastAPI REST APIs and WebSocket. Use whenever creating or editing files under frontend/.
metadata:
  version: "1.0"
  phase: "P03-P07"
  owner: "R12"
  source_basis: "custom-repo-skill"
---

# Pure HTML5 / CSS3 / Vanilla JavaScript Frontend

## 1. Metadata & Description
- **Skill ID**: `frontend-html`
- **Primary Roles**: `R12` (Frontend Engineer), `R05` (UI/UX Designer)
- **Description**: Xây dựng giao diện **Object Scraper Dashboard** bằng **HTML5 + CSS3 + Vanilla JavaScript** thuần (Fetch API + WebSocket API), hoàn toàn tách khỏi Backend FastAPI và không sử dụng Streamlit, React, Vue, Angular hay Next.js.

## 2. Activation Conditions
- **Kích hoạt khi**: tạo/sửa `frontend/` (`index.html`, `pages/`, `components/`, `css/`, `js/`, `assets/`).
- **Không kích hoạt khi**: sửa backend Python/SQLAlchemy/Playwright.

## 3. Responsibilities
- Quản lý toàn bộ giao tiếp HTTP qua duy nhất `frontend/js/api/api-client.js`.
- Quản lý kết nối realtime, dedup event, reconnect và fallback polling qua `frontend/js/websocket/ws-client.js`.
- Đảm bảo zero DOM XSS (dùng `textContent` / DOM helper an toàn cho dữ liệu scraped, không dùng `innerHTML` với dữ liệu ngoài).

## 4. Inputs
- `docs/04-design/FRONTEND_SPECIFICATION.md`, `docs/03-architecture/API_SPECIFICATION.md`.

## 5. Execution Steps
1. Tổ chức CSS theo hệ biến Light/Dark theme (`main.css`, `layout.css`, `components.css`, `pages/*.css`).
2. Dùng `api-client.js` tập trung toàn bộ base URL `/api/v1` và xử lý lỗi HTTP thống nhất.
3. Dùng `ws-client.js` lắng nghe sự kiện realtime, loại trùng theo `event_id`/`seq`, tự reconnect backoff và tự fallback polling REST khi WebSocket mất kết nối.
4. Hiển thị đủ loading, empty, error states, toast notifications, modals xác nhận hành động quan trọng, và chỉ hiển thị chức năng backend đã triển khai (không giả lập Pause/Resume nếu chưa có endpoint).
5. Không dùng CDN bắt buộc cho chức năng lõi (giữ UI & chart canvas/SVG chạy được 100% offline).

## 6. Outputs
- Static web assets dưới `frontend/`.

## 7. Constraints
- Zero Streamlit, zero React/Vue/Angular/Next.js/jQuery.
- Zero `innerHTML` chứa dữ liệu từ API/scraped HTML.
- Zero mock data giả kết quả trong production.

## 8. Quality Checklist
- [ ] Toàn bộ API URL tập trung trong `js/api/api-client.js`.
- [ ] WebSocket có reconnect, dedup `event_id`/`seq` và fallback polling.
- [ ] Responsive + Dark/Light theme hoạt động.
- [ ] Đủ empty/loading/error states và confirm dialog.
- [ ] Zero DOM XSS (`textContent` / safe URL check `http`/`https`).

## 9. Reference Materials
- [MDN Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- [MDN WebSocket API](https://developer.mozilla.org/en-US/docs/Web/API/WebSocket)
