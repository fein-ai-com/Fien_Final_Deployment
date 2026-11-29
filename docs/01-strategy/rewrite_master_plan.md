# In-depth Rewrite Master Plan

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Rewrite objective

Rebuild fien.si from prototype inspiration into a modular, secure, auditable fintech product. The rewrite should not attempt a line-by-line migration. It should re-specify the product, stabilize the platform foundation, then add regulated and AI-powered capabilities behind clear controls.

## Delivery principles

- Build a thin vertical slice before broad feature work.
- Implement deterministic financial records before AI personalization.
- Treat KYC, payments, broker sessions and order placement as controlled integrations with sandbox evidence.
- Ship demo mode before live trading.
- Maintain documentation, tests and operational runbooks in parallel with code.

## Phased plan

| Phase | Goal | Key work | Exit criteria |
| --- | --- | --- | --- |
| 0. Alignment and discovery | Agree what enhanced fien.si is and is not. | Approve BRD/PRD, define regulated posture, choose broker/payment/KYC providers, decide MVP scope, rotate any prototype secrets. | Signed scope, risk register, compliance assumptions, architecture principles. |
| 1. Platform foundation | Create secure engineering base. | Repo structure, environments, CI/CD, identity skeleton, config/secrets, logging, audit event bus, database migrations, API standards. | Hello-world vertical slice deployed with auth, audit logs, health checks and rollback. |
| 2. Onboarding and profile | Build user account foundation. | Register/login, social login policy, consent center, profile, preferences, onboarding state machine, admin view. | User can onboard to a non-trading account with consent/audit evidence. |
| 3. Discovery, demo and portfolio read models | Deliver safe core value without live risk. | Market data abstraction, instruments, watchlist, dashboard, demo trading, simulated ledger, portfolio read model. | User can learn, search, paper trade and view simulated/portfolio data reliably. |
| 4. KYC, payments and broker execution | Add controlled money/live trading flows. | KYC integration, payment order/webhook/reconciliation, broker session, pre-trade checks, order lifecycle, incident controls. | Sandbox certification evidence, live readiness checklist, reconciliation success, clear failure handling. |
| 5. AI financial intelligence | Add AI assistant and reports safely. | RAG corpus, tool-calling boundaries, answer citations, AI safety evaluator, financial health reports, scenario simulations. | AI responses are logged, evaluated, source-grounded and cannot perform unsafe actions. |
| 6. Hardening and beta | Prepare for real users. | Performance, security testing, UAT, chaos drills, support KB, runbooks, monitoring, privacy/compliance evidence. | Beta gate passed; severity-1/2 defects closed; incident process rehearsed. |
| 7. Production launch and iteration | Operate, measure and improve. | Gradual rollout, feature flags, SLO review, customer support loop, metrics analysis, roadmap refresh. | Launch metrics stable and product backlog reprioritized with evidence. |


## Workstreams

| Workstream | Owner | Main deliverables |
| --- | --- | --- |
| Product | PM/founder | BRD, PRD, roadmap, acceptance criteria, release notes. |
| Design | Product designer | IA, journeys, wireframes, design system, content patterns. |
| Frontend | Frontend lead | App shell, routes, state management, API client, accessibility. |
| Backend | Backend lead | APIs, domain services, integrations, workers, migrations. |
| Data/AI | AI lead | RAG, prompt contracts, evaluations, financial reports, simulations. |
| Security/compliance | Security + counsel | Threat model, controls, privacy, regulatory checklist, incident plan. |
| QA | QA lead | Test strategy, automation, UAT, regression gates. |
| SRE/Ops | DevOps/SRE | CI/CD, monitoring, runbooks, backups, DR, release process. |
| Support | Support lead | KB, admin manual, escalation flows, customer templates. |


## MVP recommendation

MVP should include identity, consent, onboarding state, market discovery, watchlist, dashboard, demo trading, portfolio read model, AI educational assistant, financial health v1, audit logging, admin support basics and production observability. KYC, payments and live orders can enter private beta only after security/compliance and provider sandbox gates pass.

## Rewrite backlog themes

| Theme | Representative epics |
| --- | --- |
| Trust and compliance | Consent center, disclaimer engine, audit log, policy review workflow. |
| Core platform | Auth, RBAC, API gateway conventions, job queue, event logging, environments. |
| Financial records | Ledger, payment reconciliation, order lifecycle, portfolio calculations. |
| User experience | Onboarding, dashboard, market search, demo trading, support surfaces. |
| AI intelligence | RAG, prompt templates, tool boundaries, evaluation, feedback learning. |
| Operations | Monitoring, alerting, incident response, release management, support KB. |


## Major risks

| Risk | Mitigation |
| --- | --- |
| Regulatory posture unclear | Decide licensed activities before personalized advice/research features; get counsel review. |
| Provider dependency instability | Abstract providers; support sandbox/live separation, retries, circuit breakers and fallback states. |
| AI hallucination or unsafe advice | RAG grounding, restricted tools, policies, evaluation, disclaimers and human review for sensitive flows. |
| Money/order inconsistency | Immutable ledger, idempotency keys, reconciliation jobs and manual ops tooling. |
| Security incident from prototype residue | Rotate secrets, new infrastructure, secret scanning and no reuse of prototype env files. |
| Scope creep | Phase gates, MVP scope lock and ADRs for major deviations. |
