# Assumptions and Constraints

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Assumptions

- fien.si will operate in India-first context unless leadership decides otherwise.
- Broker, payment, KYC and market data providers will have separate sandbox and production credentials.
- The business will obtain legal review before launching personalized advice/research or live execution flows.
- MVP can deliver value through education, market discovery, demo trading and financial health before live trading.

## Constraints

| Constraint | Impact |
| --- | --- |
| Regulatory ambiguity | Feature copy, AI behavior and recommendation logic must be reviewed before launch. |
| Provider limits | Rate limits, outages and data licensing terms shape caching and UX. |
| Financial correctness | Ledger/order/payment logic must prioritize correctness over fast iteration. |
| AI risk | Assistant must be guarded, logged, evaluated and incapable of silent execution. |
| Team capacity | Use phased delivery and feature flags to avoid rebuilding every prototype surface at once. |
