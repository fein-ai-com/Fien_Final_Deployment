# User Journey Maps

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Key journeys

| Journey | Steps | Moments of truth |
| --- | --- | --- |
| New user to demo value | Landing -> register -> consent -> onboarding checklist -> market search -> demo order -> simulated portfolio. | User understands this is practice and sees outcome immediately. |
| Financial health report | Dashboard -> health assessment -> input income/expenses/debt/savings -> report -> action plan. | User trusts the score and knows next action. |
| KYC and broker readiness | Account setup -> KYC initiate -> provider callback -> broker link -> readiness review. | Failure states are clear and support is reachable. |
| Add funds | Funds -> amount -> payment provider -> webhook verify -> ledger -> receipt. | Money is never ambiguously credited. |
| Place live order | Instrument detail -> order ticket -> preview -> risk/fee disclosure -> confirmation -> order status. | User can cancel/back out before final submit. |
| Ask AI assistant | Chat -> question -> source retrieval -> safe answer -> optional next action. | AI is helpful without overstating certainty. |


## Pain points to eliminate from prototype-stage thinking

- Hidden differences between demo and live state.
- Ambiguous provider failures.
- AI responses without source or uncertainty.
- Long flows without progress indicators.
- Lack of support/admin visibility into user problems.
