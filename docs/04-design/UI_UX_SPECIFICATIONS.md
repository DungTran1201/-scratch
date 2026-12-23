# UI/UX Specifications – V0.1 (HTML5 + CSS3 + Vanilla JS)

- **Status**: `CURRENT` (thay thế hoàn toàn đặc tả UI cũ theo [ADR-0004](../03-architecture/adrs/ADR-0004-fastapi-html-frontend-migration.md))
- **Owner**: `R05` (UI/UX Designer) · **Implementer**: `R12` (Frontend Engineer)

## 1. Visual System
- Design tokens: CSS custom properties trong `frontend/css/main.css` (`--surface`, `--border`, `--primary`, `--success`, `--warning`, `--danger`, Light/Dark theme).
- Layout responsive: `frontend/css/layout.css` (`256px` sidebar + sticky topbar + grid 4/3/2 cột co gọn trên mobile/tablet).
- Components: `frontend/css/components.css` (stat cards, status badges, tables, progress bars, alerts, modals, toasts).

## 2. Accessibility & Safety
- Nhãn `<label for="...">` rõ ràng cho mọi input form.
- Thumbnail/ảnh có `alt` text.
- Không chỉ dùng màu sắc để phân biệt trạng thái — luôn hiển thị badge text (`COMPLETE`, `PARTIAL`, `RUNNING`, `FAILED`, `BLOCKED`, `Connected`).
- Mọi dữ liệu scraped/API đều gắn bằng `textContent` (không dùng raw HTML sink).

## 3. Verified Live Screenshots
- [e2e_html_dashboard.png](../05-testing/evidence/e2e_html_dashboard.png)
- [e2e_html_products.png](../05-testing/evidence/e2e_html_products.png)
