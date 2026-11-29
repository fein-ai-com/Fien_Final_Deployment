# RAID Log

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

| Type | Item | Owner | Mitigation/status |
| --- | --- | --- | --- |
| Risk | Regulatory posture unclear for AI recommendations. | Compliance | Get counsel memo before personalized recommendations. |
| Risk | Provider sandbox differs from production. | Backend | Contract tests and staged rollout. |
| Assumption | MVP can deliver value without live trading. | Product | Validate via demo/education beta. |
| Issue | Prototype secrets may have been exposed. | Security | Rotate all old keys; do not reuse infrastructure state. |
| Dependency | Broker, KYC, payment provider approvals. | Ops | Track contracts, sandbox keys and certification timelines. |
| Dependency | Market/news data licensing. | Product/legal | Confirm allowed use, caching and display attribution. |
