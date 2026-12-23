# Business Process & Data Flow Analysis (Baseline)

- **Document ID**: `ANL-001`
- **Status**: `DRAFT`
- **Date**: 2026-12-23
- **Owner**: `R03` (Business Analyst)

## 1. Business Process Analysis (As-Is vs To-Be)
- **Current State (As-Is)**: Thu thập thủ công từng URL sản phẩm trên trình duyệt, copy thuộc tính & ảnh sang Excel/Google Sheets — tốn thời gian, dễ trùng lặp và không có log lỗi.
- **Target State (To-Be)**: Tự động hóa theo lô qua **Object Scraper Dashboard** với kiểm tra URL/SSRF, SQLite làm nguồn chân lý duy nhất, giám sát tiến trình thời gian thực, retry cục bộ, xuất CSV/XLSX và đồng bộ Google Sheets idempotent.
- Biểu đồ swimlane: [use-case-and-business-flow.md](../diagrams/business/use-case-and-business-flow.md).

## 2. Data Flow Analysis
1. **Input**: `.xlsx` hoặc Google Sheets → URL strings + optional seed metadata.
2. **Validation**: URL syntax + SSRF guard + canonicalization (`product_key`) + deduplication.
3. **Extraction**: Playwright render → raw HTML → BS4 pure parser → `ProductDraft` + image URLs.
4. **Processing**: Normalize 9 core attributes + `raw_attributes_json` → quality flag (`complete`/`partial`) → `content_hash`.
5. **Storage**: Atomic upsert into SQLite (`products`, `product_images`, `scrape_jobs`, `scrape_job_items`, `scrape_logs`, `sync_checkpoints`).
6. **Distribution**: Product Catalog UI / CSV-XLSX sanitized export / Google Sheets idempotent batch upsert.

## 3. Business Rules (`BR-*`)
| Rule ID | Rule |
| --- | --- |
| `BR-001` | Chỉ chấp nhận URL `http`/`https` hợp lệ và vượt SSRF guard; không bypass CAPTCHA hay `robots.txt` mặc định. |
| `BR-002` | Một sản phẩm có đúng một `product_key` duy nhất; chạy lại cùng URL sẽ cập nhật thay vì nhân đôi bản ghi. |
| `BR-003` | Không tự suy diễn thuộc tính không có trong nguồn HTML; thiếu `Product Name` hoặc mô tả phải đánh dấu `partial`/`incomplete`. |
| `BR-004` | Chỉ retry tự động lỗi `transient`; lỗi `permanent`/`blocked` phải dừng và hiển thị rõ để người dùng quyết định. |
| `BR-005` | Dữ liệu xuất CSV/XLSX và đồng bộ Google Sheets phải vô hiệu hóa formula injection. |
