# Issue Log – Object Scraper Dashboard

- **Document ID**: `PM-ISS-001`
- **Status**: `ACTIVE`
- **Last Updated**: `2026-12-23`
- **Owner**: `R01` (Orchestrator)

| Issue ID | Title | Type | Severity | Owner | Status | Notes / Resolution |
| --- | --- | --- | --- | --- | --- | --- |
| `ISS-001` | `.gitignore` thiếu pattern DB/credentials/logs | Security/Config | `LOW` | `R01` | `CLOSED` | Đã bổ sung cuối `.gitignore` trong P01 (2026-12-23). |
| `ISS-002` | `pytest.exe` toàn cục trỏ về Python 3.8 | Environment | `MEDIUM` | `R01` | `OPEN` | Giảm thiểu bằng quy tắc bắt buộc `.venv` + `python -m pytest` (`POL-CODE-001`, `POL-TEST-001`). Chờ tạo `.venv` ở P04. |
| `ISS-003` | Chưa có công cụ `mmdc` (Mermaid CLI) để render ảnh trực quan biểu đồ | Tooling | `LOW` | `R10` | `OPEN` | Kiểm tra cú pháp Mermaid bằng script Python validator tại P10; render ảnh sẽ kiểm tra thêm nếu cài `mmdc` sau. |
| `ISS-004` | Ngưỡng coverage/performance/poll interval chưa được `R02` phê duyệt | Governance | `LOW` | `R02` | `OPEN` | Đang để nhãn `PROPOSED` trong `quality-gates.yaml` và `TEST_STRATEGY.md`. |
