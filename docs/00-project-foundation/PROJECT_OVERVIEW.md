# Project Overview – Object Scraper Dashboard

- **Document ID**: `FND-OVW-001`
- **Status**: `DRAFT`
- **Date**: 2026-12-23

## 1. Mô tả giải pháp

**Object Scraper Dashboard** là hệ thống **Modular Monolith + Layered Architecture** giúp tự động hóa luồng thu thập, chuẩn hóa, quản lý và phân phối dữ liệu sản phẩm:

```text
Excel / Google Sheets (URL Input)
        │
        ▼
Dashboard (HTML/JS) ──► FastAPI (/api/v1 & /ws/events) ──► Scraping Manager (Worker Thread)
                                │
                 ┌──────────────┴──────────────┐
                 ▼                             ▼
       Browser Automation (Playwright)   HTML Extraction (BS4)
                 │                             │
                 └──────────────┬──────────────┘
                                ▼
                     Data Processing & Validation
                                │
                                ▼
                  SQLite Persistence (Source of Truth)
                     │           │             │
                     ▼           ▼             ▼
             Product Catalog  CSV/XLSX   Google Sheets Sync
```

## 2. Nhóm chức năng cốt lõi

1. **Input Ingestion**: Đọc danh sách vật phẩm/URL từ file Excel (`.xlsx`) hoặc Google Sheets.
2. **Scraping Engine**: Truy cập URL bằng Playwright (`playwright.sync_api`), trích xuất text/HTML/ảnh bằng BeautifulSoup4.
3. **Attribute Extraction & Processing**: Chuẩn hóa `Product Name`, `Description`, `Category`, `Material`, `Dimensions`, `Weight`, `Color`, `Product Features`, `Source URL`, ảnh và thuộc tính mở rộng JSON.
4. **Persistence & Catalog**: Lưu trữ tập trung trên SQLite (WAL mode), quản lý Product Catalog, tìm kiếm/lọc/xem chi tiết.
5. **Realtime Dashboard & Job Control**: Tạo job, theo dõi tiến trình, logs, errors, hủy job và retry đúng URL lỗi.
6. **Export & Sync**: Xuất CSV/XLSX (Pandas/OpenPyXL) và đồng bộ batch idempotent lên Google Sheets (`gspread`).

## 3. Liên kết tài liệu

- Phạm vi & Non-goals: [PROJECT_SCOPE.md](./PROJECT_SCOPE.md)
- Ràng buộc kỹ thuật: [CONSTRAINTS.md](./CONSTRAINTS.md)
- Lộ trình: [PROJECT_ROADMAP.md](../08-project-management/PROJECT_ROADMAP.md)
