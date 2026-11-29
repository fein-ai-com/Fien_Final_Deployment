# Observability and SRE

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Signals

| Signal | Examples |
| --- | --- |
| Logs | Structured application, provider, audit and security logs with request ID. |
| Metrics | Latency, error rate, provider failures, webhook retries, order rejects, AI policy blocks. |
| Traces | Cross-service traces for order, payment, KYC and AI flows. |
| Alerts | SLO burn, provider outage, webhook verification failures, reconciliation mismatch, security anomaly. |
| Dashboards | Executive health, integration health, financial operations, AI quality, support queue. |


## SLO candidates

- Auth and dashboard availability.
- Payment webhook processing delay.
- Order state sync delay.
- Market data freshness.
- AI safety policy pass/fail health.
- Support response time for money/order issues.
