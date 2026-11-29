# Frontend Architecture

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Target frontend principles

- Feature-based folder structure: auth, onboarding, market, demo, portfolio, funds, trading, ai, health, brain, admin.
- Typed API client generated from OpenAPI where possible.
- Central auth/session provider and consent/readiness provider.
- Server-state library for API cache; local state only for UI state.
- Form schemas shared with API validation where practical.
- Component library aligned to the design system.

## Route groups

| Group | Routes |
| --- | --- |
| Public | /, /login, /register, /education, /support |
| App | /dashboard, /discover, /stocks/:symbol, /watchlist |
| Practice | /demo, /demo/orders, /demo/portfolio |
| Invest | /account-setup, /kyc, /broker, /funds, /orders, /trades |
| Intelligence | /chat, /financial-health, /financial-brain, /simulations |
| Account | /settings, /consents, /security, /connected-accounts |
| Admin | /admin/users, /admin/audit, /admin/incidents |


## Frontend quality gates

- No direct provider/secret access from client.
- All protected routes check session and readiness where applicable.
- All money/order pages use typed amounts and explicit formatting.
- Demo/live state is globally visible.
