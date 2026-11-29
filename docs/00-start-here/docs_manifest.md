# Documentation Manifest

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Document families

| Family | Purpose | Primary readers |
| --- | --- | --- |
| Strategy | Business direction, positioning, roadmap and rewrite sequencing. | Founders, product, engineering leads, investors. |
| Requirements | BRD, PRD, SRS, FRS, user stories and acceptance criteria. | Product, engineering, QA, design. |
| Product design | IA, user journeys, wireframes, design system, accessibility and content rules. | Product, design, frontend, content. |
| Architecture | System, APIs, data model, integrations, DevOps, performance and resilience. | Engineering, security, SRE. |
| Security/compliance/AI | Threat model, privacy, Indian fintech references, AI governance and observability. | Security, compliance, product, engineering. |
| Testing/QA | Test strategy, plan, cases, automation, UAT and quality gates. | QA, engineering, product. |
| Operations/support | Runbooks, incident response, user/admin docs, support KB and release notes. | Support, SRE, operations, customer success. |
| Project management | ADRs, RACI, RAIDs, backlog, sprint zero, definitions and document maintenance. | Delivery, PMO, leadership. |
| Templates | Reusable Markdown templates for ongoing feature work. | All teams. |

## Suggested review order

1. Product leadership signs off on vision, scope and roadmap.
2. Design and engineering sign off on journeys, architecture, data model and APIs.
3. Security/compliance signs off on threat model, privacy, AI governance and fintech checklist.
4. QA signs off on test strategy, automation plan and UAT plan.
5. Operations signs off on runbooks, incident response, release and support readiness.

## Definition of a complete documentation baseline

- Every feature has a PRD/FRS entry, API or UI contract, data model impact, security/privacy note and test coverage.
- Every external integration has an owner, sandbox plan, failure handling, reconciliation process and evidence log.
- Every production process has a runbook, alert owner and rollback or remediation path.
