# Design System

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Component groups

| Group | Components | Rules |
| --- | --- | --- |
| Navigation | Top bar, side nav, breadcrumbs, tabs. | Keep live actions accessible only from readiness-approved surfaces. |
| Financial cards | Balance, P/L, allocation, index, quote, risk label. | Always include timestamp/source for market data. |
| Forms | Auth, profile, KYC, financial health, order ticket. | Validate inline and show recovery steps. |
| Feedback | Toasts, banners, empty states, errors. | Errors must be actionable and support-linked for provider failures. |
| AI | Chat bubble, citation chip, safety notice, feedback buttons. | Separate AI explanation from transaction execution. |
| Admin | Audit table, user timeline, filters, status badges. | Default to masked sensitive data and require permissions. |


## Visual rules

- Use persistent mode badges for demo/live.
- Use consistent status colors and text labels; never rely on color alone.
- Use plain-language finance explanations near metrics.
- Use skeleton/loading states for provider-backed data.
