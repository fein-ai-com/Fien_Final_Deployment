# Authentication and Identity Specification

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Requirements

- Support email/password and approved social identity providers.
- Build MFA-ready session architecture even if MFA launches later.
- Store passwords only with strong hashing; never store provider tokens in plaintext.
- Use roles: user, support, compliance, admin, service.
- Use step-up authentication for sensitive actions such as withdrawals, security changes and admin access.

## Session controls

| Control | Target behavior |
| --- | --- |
| Access token | Short-lived and scoped. |
| Refresh token | Rotated and revocable. |
| Device/session list | User can review and revoke sessions. |
| Rate limits | Login, password reset, OTP and admin endpoints. |
| Audit | Login success/failure, social link, password reset, role change, session revoke. |
