# Initial ADRs

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## ADR-001: Clean rewrite instead of prototype migration

Status: Proposed

Decision: Use the prototype only for product/domain inspiration. Rebuild architecture, data model, APIs, security, CI/CD and operations from target-state requirements.

Rationale: Financial software needs clear boundaries, auditability, security and compliance controls. Prototype shortcuts should not constrain production design.

## ADR-002: Modular monolith first

Status: Proposed

Decision: Start with a modular backend organized by domain, with extraction-ready boundaries.

Rationale: Faster delivery and simpler operations for a small team while preserving maintainability.

## ADR-003: Immutable ledger

Status: Proposed

Decision: Represent money movement through append-only ledger entries, with corrections as new entries.

Rationale: Auditability and reconciliation are more important than mutation convenience.
