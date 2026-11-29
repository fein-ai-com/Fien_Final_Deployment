# Database Schema Specification

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Suggested storage

| Store | Use |
| --- | --- |
| PostgreSQL | Users, consent, onboarding, ledger, payments, orders, trades, portfolio, audit metadata. |
| Redis | Market cache, sessions/short-lived tokens where appropriate, rate limiting. |
| Object storage | Generated reports, export files, evidence snapshots, non-secret provider documents metadata. |
| Vector database | Approved RAG knowledge chunks and embeddings. |
| Analytics warehouse | Aggregated product metrics with privacy controls. |


## Base columns for regulated tables

- `id`, `created_at`, `updated_at`, `deleted_at` where applicable.
- `created_by`, `updated_by` for admin-mutated records.
- `version` or optimistic lock for mutable profile records.
- `request_id`, `idempotency_key` for external-effect operations.
- `provider`, `provider_reference`, `provider_status`, `normalized_status`.
- `audit_event_id` for high-risk state transitions.

## Retention policy marker

Every table must include a retention owner and deletion/export behavior in the data inventory.
