# Admin Manual

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Admin roles

| Role | Allowed actions |
| --- | --- |
| Support | View user state, tickets, non-sensitive timeline, provider status references. |
| Compliance | Review consent/disclaimer/AI/audit evidence and export reports. |
| Operations | View integration health, incidents, reconciliation tasks. |
| Admin | Manage roles/config with approval and audit. |


## Admin rules

- Use least privilege.
- Sensitive fields are masked by default.
- Every user lookup and admin action emits an audit event.
- Manual financial adjustments require approval and documented reason.
- Admins must never ask users for passwords, OTPs or full secrets.
