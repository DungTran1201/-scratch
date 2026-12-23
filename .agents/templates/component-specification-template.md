# Component Specification: [Component Name]

- **Spec ID**: `CMP-NNN`
- **Layer / Package**: `src/object_scraper/<layer>/`
- **Capability ID**: `<id từ capability-dependencies.yaml>`
- **Related Requirements**: `FR-*`, `UC-*`
- **Owner**: `R04` (Solution Architect) / `R07` (Data Engineer)

## 1. Responsibility & Non-Responsibilities
- Làm gì và **không** làm gì.

## 2. Dependencies & Import Rules
- Allowed imports / Forbidden imports.

## 3. Public Interface & DTOs
- Signatures, parameter types, return types, exceptions (`transient` vs `permanent`).

## 4. Behavior, Edge Cases & Concurrency
- Input validation, state transitions, idempotency, thread-safety, timeout/cancel.

## 5. Security & Observability Controls
- Validation/sanitization, redaction, structured log fields.

## 6. Testability Plan
- Unit/contract/integration seams và test doubles.
