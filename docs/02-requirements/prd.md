# Product Requirements Document

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Product goals

- Allow users to discover markets, learn safely and understand portfolio context.
- Build trust through transparent onboarding, consent and risk explanations.
- Support demo-first investing and later regulated live trading.
- Provide AI explanations, financial health insights and simulations with clear boundaries.

## Personas

| Persona | Needs | Success concerns |
| --- | --- | --- |
| New retail investor | Needs education, low-jargon discovery, safe demo mode, suitability warnings. | Confidence, plain explanations, avoid risky actions by mistake. |
| Active trader | Needs reliable market data, order status, portfolio visibility, fast but safe order flow. | Latency, reliability, transparent fees and order states. |
| Goal-based saver | Needs financial health, budgeting, goal planning, emergency-fund guidance. | Personalized goals, practical nudges, privacy. |
| Support/admin operator | Needs account lookup, audit history, payment/KYC status, incident handling. | Traceability, least privilege, clear SOPs. |
| Compliance reviewer | Needs evidence of consent, disclaimers, AI boundaries, audit logs, incident reports. | Complete records, policy alignment, review workflows. |


## Capabilities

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


## User experience requirements

- Every user should see their onboarding/live-readiness state.
- Every trade-like action should have a preview, risk notice and explicit confirmation.
- AI answers should state sources, assumptions and uncertainty.
- Users should be able to distinguish demo data from live data at all times.
- Support paths should be visible for KYC, payments, broker and order issues.

## MVP exclusions

- Fully autonomous trading.
- Unreviewed investment advice or guaranteed-return claims.
- Production live trading before compliance/security/provider gates.
- Unsupported high-risk products until business/legal approval.
