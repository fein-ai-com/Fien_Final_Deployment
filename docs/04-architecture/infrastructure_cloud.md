# Infrastructure and Cloud Architecture

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Infrastructure components

- Managed database with backups and point-in-time recovery.
- Cache/rate-limit layer.
- Queue/worker system for webhooks, reconciliation, reports and notifications.
- Object storage for generated reports and evidence artifacts.
- Secret manager for credentials.
- Observability stack for logs, metrics, traces and alerts.
- WAF/API gateway and network security controls.

## Production principles

- Infrastructure as code.
- Separate accounts/projects for non-prod and prod.
- Least-privilege IAM.
- No manual secrets in deployment files.
- Backups and restore drills.
