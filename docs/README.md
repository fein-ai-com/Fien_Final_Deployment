# fien.si Enhanced Rewrite Documentation Pack

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## What this pack is

This ZIP is a Markdown-only documentation pack for rebuilding fien.si as a production-grade enhanced fintech product. The old codebase is treated as a prototype signal for product modules only. Its routes, documents and features informed the scope, but the target documents do not preserve prototype implementation choices.

## How to use this pack

1. Start with `00-start-here/docs_manifest.md` and `01-strategy/rewrite_master_plan.md`.
2. Review `02-requirements/brd.md`, `02-requirements/srs.md` and `02-requirements/frs.md` before design starts.
3. Use `04-architecture/system_architecture.md`, `04-architecture/api_catalog.md` and `04-architecture/data_model_erd.md` to drive technical design.
4. Use `05-security-compliance-ai/*` before implementing KYC, broker, AI, payments or trading.
5. Use `06-testing-qa/test_plan.md` and `06-testing-qa/test_cases_core.md` during every sprint.
6. Keep `07-operations-support/runbook.md`, `incident_response.md` and `release_management.md` current for production readiness.

## Pack summary

| ID | Capability | Enhanced target | Prototype signal | Release |
| --- | --- | --- | --- | --- |
| F01 | Public landing and waitlist | Public website, waitlist capture, product education, investor-risk disclaimers, early-access funnel. | Landing page, join-waitlist endpoint. | MVP |
| F02 | Identity and access | Email/password, social login, MFA-ready sessions, device/session management, role-based access. | Register/login, Firebase login, user model. | MVP |
| F03 | User profile and preferences | Risk profile, goals, preferences, communication settings, consent and privacy choices. | Save preferences, settings page. | MVP |
| F04 | Account setup and KYC | Guided onboarding, document verification, broker account readiness, KYC status lifecycle. | Account setup, KYC initiate/callback/status. | MVP |
| F05 | Broker connection | OAuth/session handling, broker account linking, trading permissions, token lifecycle, connection health. | Angel login URL, session generation/status. | MVP |
| F06 | Market discovery | Search, indices, trending assets, movers, detail pages, fundamentals, price charting, news context. | Market, stocks, mutual funds, news. | MVP |
| F07 | Demo/paper trading | Simulated cash, orders, fills, holdings, transactions, reset/top-up, safe learning mode. | Demo account routes. | MVP |
| F08 | Live order management | Place/modify/cancel orders, order book, trade book, pre-trade risk checks, confirmations. | Orders and trades endpoints. | V1 |
| F09 | Funds and payments | Add/withdraw funds, payment order creation, webhook/signature verification, ledger reconciliation. | Razorpay funds routes and payment model. | V1 |
| F10 | Portfolio and dashboard | Holdings, performance, allocation, activity timeline, watchlist, dashboard summary. | Dashboard and portfolio routes. | MVP |
| F11 | AI financial assistant | Conversational assistant with guardrails, RAG knowledge base, explainability, handoff to deterministic data. | AI chat, RAG init/status, quick help. | V1 |
| F12 | Financial health | Budget, debt, emergency fund, risk score, recommendations, trend snapshots, downloadable report. | Financial health analyzer. | V1 |
| F13 | Financial brain and digital twin | Behavioral memory, goal outcomes, simulations, scenario comparisons, nudges. | Brain/twin modules. | V2 |
| F14 | Notifications and communications | Email, push, in-app notifications, alerts, digests, compliance-safe communication templates. | Implicit from user flows. | V1 |
| F15 | Admin and operations | User support tools, KYC review support, incident tools, content management, audit trails. | Not present; needed for production. | V1 |
| F16 | Compliance, audit, and reporting | Consent logs, investment disclaimer controls, advice boundaries, immutable audit events, exports. | Prototype has none beyond auth/payment records. | MVP |


## Non-negotiables for the rewrite

- Never carry prototype secrets, API keys or environment files into the new product. Rotate anything that may have been exposed.
- Treat money movement, order placement, KYC state, broker state and AI recommendations as auditable events.
- Keep AI suggestions explainable, source-grounded and bounded. Financial decisions must be user-confirmed and policy-checked.
- Build demo trading and education before encouraging real-money actions.
- Maintain versioned documents. Every feature must map to requirements, test cases and operational controls.
