# Scraping Job State Machine (MVP V0.1)

- **Diagram ID**: `DIAG-WF-001`
- **Category**: `workflows`
- **Mermaid Type**: `stateDiagram-v2`
- **Linked Artifacts**: `FR-005`, `NFR-003`, `UC-004`
- **Owner**: `R04` (Solution Architect)
- **Last Updated**: `2026-12-23`
- **Sync Status**: `CURRENT`

## Purpose
Xác định đúng 5 trạng thái chính của `scraping_jobs` trong MVP V0.1 (`PENDING`, `RUNNING`, `COMPLETED`, `FAILED`, `CANCELLED`) và các chuyển tiếp hợp lệ.

## Diagram

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> RUNNING : Worker starts job
    PENDING --> CANCELLED : Operator cancels before start
    RUNNING --> COMPLETED : All or partial items finished cleanly
    RUNNING --> FAILED : All items failed or fatal error / restart recovery
    RUNNING --> CANCELLED : Operator cancels (safe boundary)
    FAILED --> PENDING : Operator clicks Retry Failed
    CANCELLED --> PENDING : Operator clicks Retry Remaining
    COMPLETED --> PENDING : Operator clicks Re-run / Retry
    COMPLETED --> [*]
```

## Notes
- Pause/Resume được biểu diễn bằng cờ `is_paused` khi job ở trạng thái `RUNNING` và chỉ tạm dừng giữa các URL items để không hỏng browser context.
