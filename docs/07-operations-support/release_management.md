# Release Management

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Release process

1. Scope freeze and release branch/tag.
2. Requirements, tests and docs updated.
3. CI/CD, security and AI eval pass.
4. Staging deploy and smoke test.
5. UAT and compliance sign-off for affected flows.
6. Production approval and scheduled deploy.
7. Post-deploy monitoring and release notes.
8. Retrospective for incidents or rollback.

## Release risk levels

| Level | Examples | Approval |
| --- | --- | --- |
| Low | Copy, UI polish, non-sensitive analytics. | PM/engineering lead. |
| Medium | Dashboard, market, demo changes. | PM + QA + engineering. |
| High | Auth, payments, KYC, broker, orders, AI policy. | Leadership + security/compliance + SRE. |
