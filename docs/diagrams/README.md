# Diagrams Directory (Mermaid Diagram-as-Code)

Tuân thủ [diagram-standards.md](../../.agents/policies/diagram-standards.md).

| Nhóm | File | Mermaid Type | Mục tiêu |
| --- | --- | --- | --- |
| `business/` | [use-case-and-business-flow.md](./business/use-case-and-business-flow.md) | `flowchart TD` | Business workflow & swimlane |
| `architecture/` | [system-context-and-components.md](./architecture/system-context-and-components.md) | `flowchart TB` | System Context / Container / Component |
| `architecture/` | [application-layered-architecture.md](./architecture/application-layered-architecture.md) | `flowchart TB` | Application Architecture (MVP V0.1 subpackages) |
| `database/` | [object-scraper-erd.md](./database/object-scraper-erd.md) | `erDiagram` | Database ERD (8 entities + migrations) |
| `sequence/` | [browser-automation-seq.md](./sequence/browser-automation-seq.md) | `sequenceDiagram` | Browser Automation & `chrome://version` verify |
| `sequence/` | [scraping-job-management-seq.md](./sequence/scraping-job-management-seq.md) | `sequenceDiagram` | Scraping Job Management (Pilot) |
| `sequence/` | [google-sheets-sync-seq.md](./sequence/google-sheets-sync-seq.md) | `sequenceDiagram` | Google Sheets Integration Sequence |
| `workflows/` | [scraping-workflow-activity.md](./workflows/scraping-workflow-activity.md) | `flowchart TD` | Scraping Workflow Activity |
| `workflows/` | [job-state-machine.md](./workflows/job-state-machine.md) | `stateDiagram-v2` | Scraping Job State Machine |
