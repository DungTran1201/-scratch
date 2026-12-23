# `.agents/` – Agent Governance & Engineering System

Hệ thống quản trị dành cho AI coding agents của **Object Scraper Dashboard**. Điểm khởi đầu bắt buộc: [AGENTS.md](../AGENTS.md).

```text
.agents/
├── README.md        # Mục lục (file này)
├── roles/           # 11 định nghĩa vai trò R01–R11 (chuẩn 11 mục)
├── skills/          # 14 skills chuẩn agentskills.io (nạp chọn lọc)
├── policies/        # 10 chính sách bắt buộc
├── templates/       # 12 mẫu tài liệu tái sử dụng
├── governance/      # 7 YAML quản trị trung tâm (single source of truth)
├── workflows/       # 6 YAML vòng đời
└── references/      # Nguồn chính thức, chuẩn kỹ thuật & 18 file upstream có provenance
```

- **Quyền hạn vai trò**: [governance/role-permissions.yaml](./governance/role-permissions.yaml)
- **Phụ thuộc module & build waves**: [governance/capability-dependencies.yaml](./governance/capability-dependencies.yaml)
- **Ma trận tài liệu theo loại thay đổi**: [governance/artifact-matrix.yaml](./governance/artifact-matrix.yaml)
- **Quality Gates**: [governance/quality-gates.yaml](./governance/quality-gates.yaml)
- **Danh mục Workflows**: [governance/workflow-registry.yaml](./governance/workflow-registry.yaml)
- **Quy tắc truy vết**: [governance/traceability-rules.yaml](./governance/traceability-rules.yaml)
- **Vòng đời tổng thể**: [governance/project-lifecycle.yaml](./governance/project-lifecycle.yaml)
