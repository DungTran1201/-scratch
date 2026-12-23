---
name: web-scraping
description: Implements safe, resilient Playwright sync_api automation, BeautifulSoup4 HTML extraction, image extraction/downloading, product normalization, duplicate detection, and retry/rate-limit worker logic. Use for scraping, parsing, normalization, and job worker modules.
metadata:
  version: "2.0"
  phase: "P04-P05"
  owner: "R06"
  source_basis: "adapted-from-anthropics-webapp-testing-and-official-docs"
---

# Web Scraping (Playwright & BeautifulSoup4)

## 1. Metadata & Description
- **Skill ID**: `web-scraping`
- **Primary Roles**: `R06` (Software Engineer), hỗ trợ `R08` (fixtures/tests) & `R09` (SSRF/robots)
- **Description**: Triển khai pipeline thu thập dữ liệu sản phẩm an toàn và ổn định: URL/SSRF guard, Playwright browser automation (`playwright.sync_api` trong worker thread), BeautifulSoup4 extraction thuần hàm, chuẩn hóa 9 thuộc tính sản phẩm, dedup, và retry/cancel/rate limit.

## 2. Activation Conditions
- **Kích hoạt khi**: phát triển/debug `infrastructure/` (Playwright fetcher, BS4 extractor, image downloader), `domain/` (chuẩn hóa/dedup/job state machine), hoặc `workers/` (job runner, retry, cancel, rate limit).
- **Không kích hoạt khi**: sửa layout HTML/CSS/JS frontend hoặc logic xuất Excel/Sheets thuần.

## 3. Responsibilities
- Tách biệt hoàn toàn parser HTML thuần hàm `(html, base_url)` khỏi Playwright và mạng.
- Bảo đảm dọn sạch `page`/`context`/`browser` trong mọi nhánh (thành công, lỗi, cancel).
- Tuân thủ SSRF guard, `robots.txt` mặc định, rate limit và không vượt CAPTCHA/access control.

## 4. Inputs
- URL danh sách (từ Excel/Google Sheets/UI), cấu hình scraping (`Settings`), hoặc HTML fixture offline trong `tests/fixtures/`.

## 5. Execution Steps
1. Validate URL & chạy SSRF guard (allowlist `http`/`https`, chặn loopback/private/link-local/metadata IP kể cả redirect & ảnh); kiểm tra `robots.txt` khi bật cờ mặc định.
2. Fetch HTML qua `playwright.sync_api` trong dedicated `BrowserManager` owner thread / `workers/` (không gọi trên FastAPI event loop); tái dùng persistent Chrome context, cô lập từng `page`, đóng sạch `page` trong `finally`. Dùng `domcontentloaded` + locator/network wait có timeout rõ ràng thay vì sleep cứng.
3. Extract thuần hàm bằng BeautifulSoup4 theo thứ tự fallback: JSON-LD (`@type: Product`) → OpenGraph/meta → semantic HTML/tables (`<h1>`, `<table>`, `<dl>`, `<ul>`). Thu thập ảnh từ `src`, `srcset`, `data-src`, `<picture><source>`, resolve `urljoin`, lọc trùng.
4. Chuẩn hóa 9 nhóm thuộc tính (`Product Name`, `Description`, `Category`, `Material`, `Dimensions`, `Weight`, `Color`, `Product Features`, `Source URL`) + `raw_attributes_json`; tạo `product_key` (canonical URL) và `content_hash` (SHA-256).
5. Khi bật tải ảnh: xác minh SSRF guard, `Content-Type: image/*`, max size, và lưu tên file SHA-256 + extension an toàn.
6. Điều phối worker: semaphore concurrency, per-domain delay có jitter, exponential backoff chỉ cho `transient` errors (`TimeoutError`, HTTP `429`/`5xx`, tôn trọng `Retry-After`), dừng ngay khi cancel token kích hoạt hoặc gặp CAPTCHA/block (`blocked`).

## 6. Outputs
- Adapter Playwright/BS4/image downloader ở `infrastructure/`, normalization ở `domain/`, worker runner ở `workers/`.
- Log cấu trúc theo `job_id`/`item_id` và phân loại lỗi (`transient` vs `permanent`).

## 7. Constraints
- Zero network I/O trong parser HTML và domain normalization.
- Zero logic vượt CAPTCHA, anti-bot challenge, paywall hay access control.
- Unit tests phải chạy offline 100% trên HTML fixtures.

## 8. Quality Checklist
- [ ] Đóng browser/context/page an toàn ngay cả khi lỗi hoặc hủy job.
- [ ] Parser thuần hàm pass trên fixtures (đủ thuộc tính, thiếu thuộc tính, JSON-LD, HTML thuần, lazy images, HTML rỗng/lỗi).
- [ ] SSRF guard kiểm tra URL chính, redirect và URL ảnh.
- [ ] Retry đúng lỗi transient; không retry `400`/`401`/`403`/`404`/SSRF block.
- [ ] Ghi `blocked` rõ ràng khi gặp CAPTCHA/anti-bot.

## 9. Reference Materials
- [.agents/references/upstream/playwright-webapp-testing/SKILL.md](../../references/upstream/playwright-webapp-testing/SKILL.md)
- [.agents/policies/security-standards.md](../../policies/security-standards.md)
- [Playwright for Python Docs](https://playwright.dev/python/docs/intro)
- [BeautifulSoup4 Docs](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
- [RFC 9309 (robots.txt)](https://www.rfc-editor.org/rfc/rfc9309)
