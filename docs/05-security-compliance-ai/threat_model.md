# Threat Model

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## High-risk assets

- User identity and sessions.
- KYC/document metadata.
- Broker tokens and trading permissions.
- Payment events and internal ledger.
- Order lifecycle and trade history.
- AI prompts/responses and behavioral memories.
- Admin tools and audit logs.

## Threat scenarios

| Threat | Impact | Mitigations |
| --- | --- | --- |
| Account takeover | Unauthorized data access or orders. | MFA-ready auth, device/session management, anomaly alerts, step-up auth. |
| Webhook spoofing | False payment credit or KYC state. | Signature verification, idempotency, provider IP/rules, reconciliation. |
| Broker token misuse | Unauthorized trading/account access. | Encrypted tokens, scoped tokens, short lifetimes, revocation, audit. |
| Prompt injection | AI leaks data or follows malicious instructions. | RAG source control, tool policies, prompt firewall, output safety. |
| Admin abuse | Privacy breach or unauthorized corrections. | RBAC, approval workflows, audit and periodic access review. |
| Provider outage | Bad user state or financial confusion. | Circuit breakers, degraded UI, status pages, retry queues. |
| Ledger inconsistency | Incorrect balance or P/L. | Immutable ledger, reconciliation, double-entry style checks. |


## STRIDE coverage

Spoofing, tampering, repudiation, information disclosure, denial of service and elevation of privilege must be reviewed for every feature spec.
