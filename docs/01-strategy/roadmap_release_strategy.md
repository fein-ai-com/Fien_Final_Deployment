# Roadmap and Release Strategy

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Release strategy

Release incrementally through internal alpha, closed beta, limited production and broader rollout. Each release must have feature flags, rollback plan, monitoring dashboard and support notes.

| Release | Theme | Included modules | Gate |
| --- | --- | --- | --- |
| R0 Sprint zero | Foundation | Repo, CI/CD, environments, auth skeleton, audit logging, docs baseline. | Engineering standards approved. |
| R1 Internal alpha | Safe exploration | Landing, auth, profile, market discovery, watchlist, dashboard. | Internal QA and accessibility smoke pass. |
| R2 Learning beta | Demo and education | Demo trading, simulated portfolio, AI educational assistant, support KB. | No real-money risk; AI eval pass. |
| R3 Financial wellness | Health and goals | Financial health report, goals, simulations v1, notifications. | Privacy and data-retention review pass. |
| R4 Regulated beta | KYC/funds/broker sandbox | KYC, payments, broker connection, live-order sandbox. | Provider sandbox evidence and incident drills. |
| R5 Limited production | Controlled live access | Live trading for approved cohorts, ops tooling, reconciliation. | Compliance, security, SRE and support launch sign-off. |


## Release gates

- Product acceptance: all stories accepted with written criteria.
- QA acceptance: no open Sev-1/Sev-2, regression pass, UAT pass.
- Security acceptance: threat model updated, critical vulnerabilities closed.
- Compliance acceptance: disclaimers, evidence logs and user communications reviewed.
- Operations acceptance: dashboards, alerts, runbooks and rollback tested.
