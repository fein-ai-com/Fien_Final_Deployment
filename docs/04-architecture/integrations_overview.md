# Integrations Overview

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## External integrations

| Integration | Purpose | Controls |
| --- | --- | --- |
| Broker | OAuth/session, account readiness, orders, trades, holdings, funds. | Sandbox/live separation, token encryption, circuit breaker, audit events. |
| Payment gateway | Add funds, verify payments, webhooks. | Signature verification, idempotency, reconciliation, refund/failed states. |
| KYC/document provider | Identity/account readiness. | Provider verification, callback security, minimal document retention. |
| Market data | Quotes, charts, instruments, indices, movers. | Cache, data source label, licensing review, delayed-data notice. |
| News provider | Market news/context. | Source attribution, deduplication, content safety. |
| LLM provider | AI explanations, summaries and report generation. | Prompt policies, no secrets, RAG, logging and evaluation. |
| Email/SMS/push | Notifications and verification. | Consent, unsubscribe, template versioning. |


## Integration readiness checklist

- [ ] Sandbox access obtained.
- [ ] API limits and error model documented.
- [ ] Security review completed.
- [ ] Webhook signature verified.
- [ ] Provider outage behavior designed.
- [ ] Reconciliation and support process documented.
- [ ] Production credentials stored in secret manager only.
