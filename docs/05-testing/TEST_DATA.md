# Test Data & Fixtures Strategy

- **Document ID**: `TD-001`
- **Status**: `BASELINE`
- **Date**: 2026-12-23
- **Owner**: `R08` (QA Engineer) / `R07` (Data Engineer)

## Planned Sanitized Fixtures (`tests/fixtures/`)
Khi bắt đầu P04, tạo bộ fixtures hoàn toàn offline và không chứa dữ liệu cá nhân/cookie/secret:
- `product_jsonld.html` — Trang sản phẩm đầy đủ JSON-LD + ảnh + 9 thuộc tính.
- `product_html_table.html` — Trang không có JSON-LD, thông số nằm trong `<table>`/`<dl>`.
- `product_partial_missing.html` — Thiếu vật liệu/trọng lượng/màu sắc.
- `product_lazy_images.html` — Ảnh tương đối, `srcset`, `data-src`, kèm pixel tracking cần loại bỏ.
- `product_malformed_xss.html` — Chứa `<script>`, `<img onerror>`, và chuỗi bắt đầu bằng `=`, `+`, `@`.
- `sample_urls.xlsx` — File Excel đầu vào có dòng trống, URL trùng và URL không hợp lệ.
- Fake `gspread` & fake Playwright responses (tạo trong `tests/conftest.py` / `tests/contract/`).
