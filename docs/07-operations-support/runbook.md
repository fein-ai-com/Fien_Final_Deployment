# Operations Runbook

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Critical runbooks

| Incident/playbook | First checks | Immediate action |
| --- | --- | --- |
| Auth outage | Auth error rate, DB/cache, identity provider. | Disable non-critical login experiments; escalate SRE/security. |
| Payment mismatch | Webhook logs, provider dashboard, ledger entries, idempotency keys. | Block affected balance use if needed; create reconciliation task. |
| Broker outage | Provider status, order queue, failed submissions. | Disable live order submit via feature flag; show degraded status. |
| KYC callback failures | Provider logs, signature validation, queue. | Retry safe events; route users to pending/support state. |
| Market data stale | Provider health, cache age, rate limits. | Show stale warning; stop order price assumptions. |
| AI unsafe output | AI logs, prompt category, model/prompt version. | Disable affected prompt/tool, preserve evidence, notify owner. |
| Security alert | SIEM alert, audit logs, access logs. | Follow incident response; preserve evidence. |


## Standard triage

- Identify affected users, systems and time window.
- Check recent deploys and provider status.
- Decide whether to disable a feature flag.
- Communicate internally and externally according to severity.
- Record timeline and evidence.
