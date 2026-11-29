# Non-Functional Requirements

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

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


## Detailed targets

| Area | Target | Measurement |
| --- | --- | --- |
| API latency | Most read APIs should be fast enough for interactive use; expensive AI/report jobs must be async. | p95 latency dashboards per endpoint. |
| Availability | Core auth/dashboard should degrade gracefully even when market/broker providers fail. | SLO dashboard and error budget review. |
| Data integrity | Financial state changes must be idempotent and auditable. | Ledger reconciliation pass rate and audit trails. |
| Security | No secrets in repo; strong auth, RBAC, encryption and event monitoring. | Secret scan, SAST/DAST, access review. |
| Privacy | Collect only necessary data and store explicit purpose/consent. | Data inventory and DSAR process evidence. |
| AI safety | AI outputs must be policy-checked, source-grounded where factual and logged for evaluation. | Eval pass rate and incident review. |
| Accessibility | Core flows usable via keyboard and screen reader patterns. | Accessibility audit and component checklist. |
