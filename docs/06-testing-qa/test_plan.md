# Test Plan

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Test scope

- Identity, consent and onboarding.
- Market discovery, watchlist and dashboard.
- Demo trading and portfolio calculations.
- KYC, payments, broker and live order beta flows.
- AI chat, RAG and financial health reports.
- Admin/support, audit and incident flows.

## Test schedule by phase

| Phase | QA focus |
| --- | --- |
| Foundation | API standards, auth, CI, audit events. |
| MVP alpha | UI journeys, demo, market data stubs, accessibility. |
| V1 integrations | KYC/payment/broker sandbox, idempotency, reconciliation. |
| AI launch | Prompt evals, citations, policy guardrails, privacy. |
| Beta | Load, security, UAT, incident drills, release rehearsal. |


## Entry/exit criteria

- Entry: requirements approved, environments ready, test data available, mocks/stubs documented.
- Exit: planned tests executed, defects triaged, release risks accepted, evidence archived.
