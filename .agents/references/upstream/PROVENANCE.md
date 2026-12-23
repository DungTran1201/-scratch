# Upstream Reference Provenance

Ngày tải về và xác minh: `2026-12-23`.  
Phương thức tải: `gh api` (GitHub REST API, raw content) ghim theo commit SHA chính xác.  
Chính sách an toàn: **chỉ** tải file tài liệu `.md` và file `LICENSE`; **không** tải hay chạy bất kỳ script `.py`, `.sh`, `.js` nào từ bên ngoài.

> **Lưu ý di chuyển kiến trúc (`ADR-0004`)**: Các file tham chiếu UI framework cũ đã được gỡ bỏ khi chuyển sang **FastAPI + HTML5/CSS3/Vanilla JavaScript**. Danh sách dưới đây chỉ phản ánh các tài liệu upstream **hiện có trên đĩa**.

| Local Path (từ `.agents/references/upstream/`) | Upstream Repository | Commit SHA | Upstream Path | License |
| --- | --- | --- | --- | --- |
| `playwright-webapp-testing/LICENSE.txt` | `anthropics/skills` | `719bc4d770751e89b8937629f83a2f87bcdef070` | `skills/webapp-testing/LICENSE.txt` | Apache-2.0 |
| `playwright-webapp-testing/SKILL.md` | `anthropics/skills` | `719bc4d770751e89b8937629f83a2f87bcdef070` | `skills/webapp-testing/SKILL.md` | Apache-2.0 |
| `awesome-copilot/LICENSE` | `github/awesome-copilot` | `72b50b3a8e3730d0d4f715cb8202740894414f74` | `LICENSE` | MIT |
| `awesome-copilot/documentation-writer.SKILL.md` | `github/awesome-copilot` | `72b50b3a8e3730d0d4f715cb8202740894414f74` | `skills/documentation-writer/SKILL.md` | MIT |
| `awesome-copilot/create-adr.SKILL.md` | `github/awesome-copilot` | `72b50b3a8e3730d0d4f715cb8202740894414f74` | `skills/create-architectural-decision-record/SKILL.md` | MIT |
| `awesome-copilot/create-specification.SKILL.md` | `github/awesome-copilot` | `72b50b3a8e3730d0d4f715cb8202740894414f74` | `skills/create-specification/SKILL.md` | MIT |
| `awesome-copilot/pytest-coverage.SKILL.md` | `github/awesome-copilot` | `72b50b3a8e3730d0d4f715cb8202740894414f74` | `skills/pytest-coverage/SKILL.md` | MIT |
| `awesome-copilot/security-review.SKILL.md` | `github/awesome-copilot` | `72b50b3a8e3730d0d4f715cb8202740894414f74` | `skills/security-review/SKILL.md` | MIT |

Các file trên được giữ **nguyên bản** làm tài liệu tham khảo (không chạy mã), tuân thủ nghĩa vụ giữ thông báo bản quyền/license của Apache-2.0 và MIT. Không có file nào trong thư mục này bị chỉnh sửa.

**Lưu ý khi dùng `awesome-copilot` và `playwright-webapp-testing`:**
- Các skill gốc của `awesome-copilot` dùng biến placeholder kiểu `${input:...}` hoặc tập trung MCP; các file tùy chỉnh của dự án trong `.agents/skills/*/SKILL.md` đã chuẩn hóa theo `agentskills.io` và ngữ cảnh **Object Scraper Dashboard**.
- `playwright-webapp-testing/SKILL.md` gốc có nhắc tới `scripts/with_server.py` (không tải về); khi chạy E2E UI nội bộ, dùng `pytest` fixture tự quản lý vòng đời `uvicorn` và local controlled HTTP server.
