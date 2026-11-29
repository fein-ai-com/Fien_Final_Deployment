# Documentation Maintenance

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Ownership

Each document has a primary owner, but docs should be updated through the same review discipline as code.

## Maintenance rules

- Update requirements before building major features.
- Update API docs with endpoint changes.
- Update runbooks before production release.
- Update release notes for every production deploy.
- Update ADRs for major decisions.
- Archive obsolete docs instead of silently deleting rationale.

## Review cadence

| Cadence | Review |
| --- | --- |
| Weekly during rewrite | Manifest, roadmap, RAID, backlog, requirements deltas. |
| Each release | Release notes, runbook, test plan, compliance evidence. |
| Monthly | Security/compliance, AI governance, data inventory, SLOs. |
| Quarterly | Business strategy, roadmap, architecture and DR plan. |
