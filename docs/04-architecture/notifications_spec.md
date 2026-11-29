# Notifications Specification

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Notification channels

- In-app alerts for product state and task completion.
- Email for account, security, reports and support updates.
- SMS/WhatsApp/push only after channel-specific consent and provider review.

## Notification taxonomy

| Type | Examples | Rules |
| --- | --- | --- |
| Security | Login alert, password reset, role change. | High priority; no marketing language. |
| Operational | KYC update, payment result, broker connection expired. | Actionable next step. |
| Financial | Order status, trade fill, ledger update. | Must be accurate and auditable. |
| Education | Learning reminders, report available. | Consent-aware; no pressure. |
| Marketing | Feature updates, offers. | Explicit opt-in and unsubscribe. |
