# Business Requirements Document

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Business problem

Retail investing products often expose users to execution before they understand risk, context or fit with their personal financial situation. fien.si should solve this by combining education, discovery, demo practice, portfolio visibility, financial health and AI-assisted explanations in a controlled system.

## Business objectives

| Objective | Measure |
| --- | --- |
| Improve retail investor confidence | Activation to demo trade, educational completion, user trust score. |
| Reduce unsafe or confused actions | Lower complaint rate, fewer abandoned/failed transactions, clear confirmation metrics. |
| Create a differentiated AI-finance experience | AI retention, cited responses, financial health report completion. |
| Prepare for regulated live execution | KYC/payment/order controls, audit evidence, provider sandbox pass. |
| Enable scalable operations | Admin support tooling, runbooks, SLOs and incident processes. |


## Constraints

- Regulated activity boundaries must be decided before personalized recommendations or research/advice positioning.
- External providers may fail or change APIs; design must isolate and monitor integrations.
- Sensitive financial and identity data requires privacy, security, retention and audit controls.
- AI must not become an uncontrolled decision-maker.

## Scope summary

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
