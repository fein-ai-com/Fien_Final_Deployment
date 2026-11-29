# Backend Architecture

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Target backend modules

| Module | Responsibilities |
| --- | --- |
| Identity | Users, sessions, MFA readiness, roles. |
| Consent | Versioned consent, privacy preferences, marketing opt-in. |
| Onboarding | State machine, KYC status, broker/funds readiness. |
| Market | Instrument search, quotes, indices, movers, news adapter. |
| Demo | Paper order simulation, demo ledger, simulated portfolio. |
| Trading | Live order validation, broker order lifecycle, trade book. |
| Funds/Ledger | Payment initiation, webhook verification, immutable ledger, reconciliation. |
| Portfolio | Holdings, allocation, performance and activity timeline. |
| AI | Chat orchestration, RAG, prompt policies, evaluations, feedback. |
| Financial health | Questionnaire, scoring, report generation. |
| Brain/Simulation | Memories, behavioral profile, outcomes, stress tests. |
| Admin | User support, audit search, operational actions. |


## Backend rules

- Validate at API boundary and domain boundary.
- Use idempotency keys for payments, webhooks and order submissions.
- Emit audit events for auth, consent, KYC, broker, payments, orders, admin and AI safety decisions.
- Store provider references but abstract provider payloads behind normalized domain models.
- Use background jobs for slow provider calls, AI reports and reconciliation.
