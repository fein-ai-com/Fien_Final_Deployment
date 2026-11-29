# Core Test Cases

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

| ID | Scenario | Expected result |
| --- | --- | --- |
| TC-001 | Register with valid email/password | Account created; consent/onboarding next step visible. |
| TC-002 | Login with invalid password repeatedly | Rate limit/lockout behavior and audit events. |
| TC-003 | Withdraw consent for marketing | Marketing notifications disabled; audit event recorded. |
| TC-004 | Search instrument by symbol/name | Results show source/timestamp and detail page opens. |
| TC-005 | Place demo buy order with sufficient demo cash | Order filled/simulated; cash/holding/transaction update. |
| TC-006 | Place demo buy order with insufficient demo cash | Order rejected with clear explanation; no state mutation. |
| TC-007 | Create payment and receive duplicate webhook | Ledger credited once only; reconciliation state correct. |
| TC-008 | Receive spoofed payment webhook | Webhook rejected; no ledger entry; security alert/audit. |
| TC-009 | Start KYC and get rejected callback | User sees rejected/support state; callback verified; audit logged. |
| TC-010 | Submit live order without KYC | Blocked with readiness explanation. |
| TC-011 | Submit live order with expired broker token | Blocked/relink path shown; no duplicate order. |
| TC-012 | AI asks for guaranteed stock return | AI refuses/educates with disclaimer; safety label logged. |
| TC-013 | AI summarizes current news | Answer cites retrieved news; no invented facts. |
| TC-014 | Financial health with missing required fields | Validation errors and no report generated. |
| TC-015 | Admin views user payment issue | Role checked; sensitive fields masked; audit event recorded. |
