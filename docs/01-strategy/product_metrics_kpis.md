# Product Metrics and KPIs

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Metric hierarchy

| Level | Metric | Why it matters |
| --- | --- | --- |
| North star | Users making informed, safe financial decisions | Balances engagement with trust and suitability. |
| Activation | Onboarding completion, demo first trade, first watchlist item | Shows user reached value without live risk. |
| Engagement | Weekly active users, AI sessions, market views, portfolio checks | Shows continued usefulness. |
| Trust | Support tickets per active user, complaint rate, disclaimer comprehension, successful confirmations | Shows product is understandable. |
| Financial operations | Payment reconciliation rate, order error rate, broker connection uptime | Shows production correctness. |
| AI quality | Citation coverage, policy pass rate, thumbs-up/down, escalation rate | Shows AI is safe and useful. |
| Reliability | API latency, error budget burn, incident count, MTTR | Shows operational health. |


## Guardrail metrics

- Do not optimize only for order volume or trading frequency.
- Track risky behavior indicators: repeated failed KYC, impulsive high-value orders, user confusion, support escalations, risky AI prompt categories.
- Track financial health improvements separately from trading engagement.
