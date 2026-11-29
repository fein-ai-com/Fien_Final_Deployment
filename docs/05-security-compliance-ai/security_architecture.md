# Security Architecture

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Security goals

- Protect identity, financial, KYC, broker and AI data.
- Prevent unauthorized orders, money movement and admin actions.
- Detect and respond to suspicious activity.
- Maintain evidence for compliance and incident response.

## Controls

| Area | Controls |
| --- | --- |
| Identity | MFA-ready, password policy, rate limits, session rotation, device management. |
| Authorization | RBAC, scoped service accounts, step-up auth for sensitive actions. |
| Data | Encryption in transit/at rest, field classification, masking, retention rules. |
| Application | Input validation, CSRF/CORS policy, secure headers, dependency scanning. |
| Integrations | Signed webhooks, token encryption, provider allowlists where possible. |
| AI | Prompt injection controls, source restrictions, no secrets in prompts, output policy checks. |
| Admin | Least privilege, approvals for destructive actions, full audit trail. |
| Monitoring | Security alerts, anomaly detection, incident playbooks. |
