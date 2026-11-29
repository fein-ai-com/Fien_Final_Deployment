# Test Automation Strategy

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Automation targets

| Area | Automation |
| --- | --- |
| Backend | Unit tests, API contract tests, integration tests with local DB/queue. |
| Frontend | Component tests, route smoke tests, critical E2E flows. |
| Providers | Mock servers and sandbox contract tests. |
| Payments/orders | Duplicate, delayed and out-of-order event simulations. |
| AI | Prompt eval CI, citation checks, refusal tests, regression scorecard. |
| Security | SAST, dependency scan, secret scan, DAST on staging. |


## Test data

- Synthetic users with different readiness states.
- Synthetic instruments and market snapshots.
- Simulated broker/payment/KYC payloads.
- Prompt test sets tagged by risk category.
