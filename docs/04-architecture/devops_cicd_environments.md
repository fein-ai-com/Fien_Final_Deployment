# DevOps, CI/CD and Environments

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Environments

| Environment | Purpose | Data rules |
| --- | --- | --- |
| Local | Developer work. | No production data or real provider credentials. |
| Dev | Integration testing. | Synthetic data and sandbox providers. |
| Staging | Release candidate validation. | Production-like config with masked/synthetic data. |
| Sandbox provider | Provider certification and UAT. | Provider sandbox credentials only. |
| Production | Real users and money/live flows. | Strict access, monitoring and change control. |


## CI/CD pipeline

- Lint, typecheck and unit tests.
- Secret scanning and dependency scanning.
- Build artifacts and container images.
- Database migration dry run.
- Integration tests against sandbox stubs.
- Security scans.
- Manual approval for production and high-risk migrations.
- Post-deploy smoke tests and rollback readiness.
