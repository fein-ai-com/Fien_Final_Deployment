# Configuration and Secrets Management

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Rule

Do not copy prototype `.env`, Terraform state, API keys or provider credentials into the rewrite. Assume any prototype secret may be exposed and rotate it.

## Configuration categories

| Category | Storage | Examples |
| --- | --- | --- |
| Public config | Frontend build/runtime config. | API base URL, feature flag public keys. |
| Environment config | Deployment config. | Service URLs, cache host, log level. |
| Secrets | Secret manager only. | JWT keys, database passwords, broker/payment/LLM keys. |
| Policies | Versioned config store. | Prompt policy versions, disclaimer versions, feature flags. |


## Controls

- Secret scanning in CI.
- No secrets in logs or AI prompts.
- Rotation runbook for every provider key.
- Break-glass access approval and audit.
