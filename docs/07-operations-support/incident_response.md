# Incident Response Plan

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Severity levels

| Severity | Definition | Examples |
| --- | --- | --- |
| Sev-1 | Critical user/security/financial impact. | Unauthorized access, wrong balance/order, broad outage. |
| Sev-2 | Major degraded capability or limited financial impact. | Payment delays, broker sync issues, AI unsafe output to few users. |
| Sev-3 | Partial feature issue with workaround. | Market card failing, notification delay. |
| Sev-4 | Minor defect or internal issue. | Cosmetic/admin reporting bug. |


## Response flow

1. Detect and declare severity.
2. Assign incident commander, communications lead and technical leads.
3. Contain impact with feature flags, provider disablement or access controls.
4. Preserve logs, request IDs and audit evidence.
5. Remediate and validate.
6. Communicate status and resolution.
7. Complete postmortem and action items.
