# Software Requirements Specification

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Functional requirements

| ID | Requirement | Priority |
| --- | --- | --- |
| SRS-001 | System shall support account creation, login, logout and current-user profile retrieval. | MVP |
| SRS-002 | System shall record versioned user consent before processing sensitive financial, KYC, AI or marketing data. | MVP |
| SRS-003 | System shall maintain an onboarding state machine across profile, consent, KYC, broker and funds readiness. | MVP |
| SRS-004 | System shall provide instrument search, quote/detail views, indices, movers and news through provider abstraction. | MVP |
| SRS-005 | System shall support watchlists and dashboard summaries. | MVP |
| SRS-006 | System shall support paper trading with simulated ledger, holdings and transaction history. | MVP |
| SRS-007 | System shall generate portfolio summaries, allocation and performance from holdings/trades/ledger data. | MVP |
| SRS-008 | System shall support KYC provider initiation, callback validation and status tracking. | V1 |
| SRS-009 | System shall support payment order creation, webhook verification and ledger reconciliation. | V1 |
| SRS-010 | System shall support broker connection, session health, live order placement, modification, cancellation and books. | V1 |
| SRS-011 | System shall provide AI chat with approved retrieval sources, policy guardrails and audit logs. | V1 |
| SRS-012 | System shall generate financial health reports from user-provided data with versioned scoring logic. | V1 |
| SRS-013 | System shall support behavioral memories and decision simulations only after privacy/AI governance gates. | V2 |
| SRS-014 | System shall provide admin/search views for support, audit events and user issue investigation. | V1 |


## Non-functional requirements

| Area | Target requirement |
| --- | --- |
| Security | MFA-ready auth, encryption at rest/in transit, secrets manager, signed webhooks, strong session controls. |
| Privacy | Purpose limitation, data minimization, consent records, deletion/export process, privacy-by-design reviews. |
| Reliability | Graceful degraded mode for broker/data outages, retries, circuit breakers, idempotency keys. |
| Performance | Fast dashboard/API responses, cached market reads, async long-running AI/report jobs. |
| Scalability | Modular services, job queues, read models, cache layer, partitionable audit and event data. |
| Observability | Structured logs, metrics, traces, SLOs, runbooks, alert routing. |
| Compliance | Disclaimers, advice boundary controls, audit logs, incident reporting, evidence pack. |
| Accessibility | WCAG-oriented UI, keyboard navigation, readable financial charts, responsive layouts. |


## External interface requirements

- Broker integration through a provider adapter with sandbox/live mode separation.
- Payment gateway integration with signed webhook verification and idempotent reconciliation.
- KYC/document verification providers behind an integration interface.
- Market/news providers behind cacheable read models.
- LLM provider behind a policy-enforced AI service, not called directly from UI.

## Common acceptance baseline

- Requirement is linked to a user story, API contract or operational control.
- Requirement has measurable acceptance criteria and negative cases.
- Security, privacy and compliance impact has been reviewed before implementation.
- Observability events exist for user-visible state changes and financial state changes.
- Feature can be disabled or degraded safely through configuration where appropriate.
- User-facing financial content includes correct disclaimers and avoids unapproved personalized advice unless the business has the required regulatory permissions.
