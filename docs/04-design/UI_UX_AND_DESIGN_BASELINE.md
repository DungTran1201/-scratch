# UI/UX & Design Baseline – V0.1

- **Frontend Stack**: Pure **HTML5 + CSS3 + Vanilla JavaScript** (xem [FRONTEND_SPECIFICATION.md](FRONTEND_SPECIFICATION.md) và [UI_UX_SPECIFICATIONS.md](UI_UX_SPECIFICATIONS.md)).

## 1. Navigation Design
6 khu vực qua sidebar cố định (responsive trên màn hình nhỏ `<=820px`):
1. Dashboard (`/pages/dashboard.html`)
2. Product Catalog (`/pages/products.html`)
3. Scraping Manager (`/pages/scraping.html`)
4. Browser Settings (`/pages/browser-settings.html`)
5. Google Sheets (`/pages/integrations.html`)
6. System Logs (`/pages/logs.html`)

## 2. UI Design Rules
- Hỗ trợ Light/Dark theme bằng CSS variables (`data-theme`).
- Đầy đủ loading, empty, error, toast và confirmation modal cho hành động quan trọng (`Cancel Job`, `Delete Product`, `Close Browser`, `Force Full Resync`).
- Zero fake/mock data trong production; chỉ hiển thị dữ liệu thật từ FastAPI `/api/v1/*`.
- Tuyệt đối không dùng DOM XSS sink hoặc external CDN/framework bắt buộc.
