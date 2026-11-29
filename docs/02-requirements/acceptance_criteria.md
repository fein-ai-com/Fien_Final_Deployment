# Acceptance Criteria Catalogue

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Global criteria

## Common acceptance baseline

- Requirement is linked to a user story, API contract or operational control.
- Requirement has measurable acceptance criteria and negative cases.
- Security, privacy and compliance impact has been reviewed before implementation.
- Observability events exist for user-visible state changes and financial state changes.
- Feature can be disabled or degraded safely through configuration where appropriate.
- User-facing financial content includes correct disclaimers and avoids unapproved personalized advice unless the business has the required regulatory permissions.


## Feature-specific criteria

| Feature | Acceptance criteria |
| --- | --- |
| Auth | Rate-limited login; session expires; logout invalidates client session; audit events captured. |
| Consent | Cannot proceed to sensitive flows until current policy version consent is recorded. |
| KYC | Pending/success/failure/support states are explicit and provider callback is verified. |
| Payments | Webhook signature verified; duplicate events do not double-credit ledger. |
| Orders | Readiness checks, preview, confirmation and normalized status are mandatory. |
| Demo | Demo balances are visibly separate from live money at every touchpoint. |
| AI | Response contains caveats, citations when factual, policy classification and feedback capture. |
| Financial health | Input validation, report version and score explanation are stored. |
| Admin | Access is role-limited and every admin action is logged. |
