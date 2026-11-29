# Backup and Disaster Recovery

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Recovery objectives

Define RPO/RTO per data class before production. Financial ledgers, orders, payments, consent and audit events need the strictest treatment.

## Backup strategy

| Data | Backup/DR requirement |
| --- | --- |
| Primary database | Automated backups, point-in-time recovery, restore drills. |
| Audit/event logs | Append-only durable storage and export capability. |
| Object storage | Versioning and lifecycle policies. |
| Vector store | Rebuildable from source corpus where possible. |
| Secrets | Managed secret backup/rotation process, not file backup. |
| Infrastructure | Infrastructure-as-code state protection and recovery process. |


## DR drills

Run restore drills before beta and after major schema changes. Record evidence in release readiness notes.
