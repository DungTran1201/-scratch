# Acceptance Plan – Object Scraper Dashboard

- **Document ID**: `AP-001`
- **Status**: `DRAFT`
- **Date**: 2026-12-23
- **Owner**: `R11` (Acceptance Reviewer) | **Approver**: `R02` (Product Owner)

## 1. Four Acceptance Levels
| Level | Scope | Evidence Required | Recommender | Final Approver |
| --- | --- | --- | --- | --- |
| 1. Module Acceptance | Từng subpackage / capability | Unit/contract tests, static check, boundary check | `R11` | `R04` / `R02` (nếu đổi contract) |
| 2. Integration Acceptance | Pipeline liên module (Job → DB → Catalog → Export/Sheets) | Integration tests, SQLite verification, logs | `R11` | `R04` / `R02` |
| 3. System Acceptance | Toàn bộ ứng dụng từ giao diện Dashboard | `AppTest`/E2E screenshots, exported CSV/XLSX, security report | `R11` | `R02` |
| 4. Release Acceptance | Sẵn sàng phát hành & bàn giao vận hành | Đủ 100% RTM, Docs/Runbook, Test Report, Security Review | `R11` | **`R02` (Người dùng)** |

## 2. Allowed Acceptance Outcomes
`NOT_STARTED`, `IN_REVIEW`, `ACCEPTED`, `REJECTED`, `BLOCKED`, `WAIVED` (chỉ khi có phê duyệt bằng văn bản của `R02` trong `DECISION_LOG.md`).

## 3. Separation Rule
Tuân thủ [acceptance-standards.md](../../.agents/policies/acceptance-standards.md): `R06` (Software Engineer) **không** tự phê duyệt acceptance cho code của mình; `Implementation Completed` **không** đồng nghĩa `ACCEPTED`.
