# Functional Requirements Specification

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Purpose

The FRS expands the SRS into product logic that engineers and QA can implement and test.

## Core workflows

| Workflow | Inputs | Processing rules | Outputs |
| --- | --- | --- | --- |
| Registration/login | Email, password/social token, device metadata | Validate, rate-limit, create session, emit audit event. | User session, profile state. |
| Consent capture | Purpose, policy version, user action | Store immutable consent record before downstream processing. | Consent receipt and audit event. |
| Onboarding state | Profile, consent, KYC, broker, funds statuses | Compute next best step and block live actions until ready. | Readiness checklist. |
| Market search | Query, filters, exchange | Normalize provider results and cache common lookups. | Instrument list and detail links. |
| Demo order | Symbol, side, quantity, price/order type | Validate buying power, simulate fill, update simulated ledger/holdings. | Order, trade, transaction record. |
| Payment add funds | Amount, user, provider response | Create provider order, verify signature/webhook, post ledger entry idempotently. | Payment state and balance impact. |
| Live order | Symbol, side, quantity, type, confirmation | Check KYC/broker/funds/risk, submit to broker, poll/webhook status. | Order lifecycle and audit events. |
| AI chat | Message, context, user state | Classify intent, retrieve sources, restrict tools, generate response, log safety labels. | Cited response and possible next actions. |
| Financial health | Income, expenses, debt, savings, goals | Validate inputs, calculate ratios/scores, create recommendations. | Report, score, action plan. |
| Digital twin | Scenario, time horizon, assumptions | Run deterministic/simulation model, label uncertainty, compare scenarios. | Scenario results and caveats. |


## State machines

```mermaid
stateDiagram-v2
  [*] --> NewUser
  NewUser --> ProfileComplete
  ProfileComplete --> Consented
  Consented --> KycPending
  KycPending --> KycVerified
  KycPending --> KycRejected
  KycVerified --> BrokerLinked
  BrokerLinked --> FundsReady
  FundsReady --> LiveReady
  KycRejected --> SupportReview
```

```mermaid
stateDiagram-v2
  [*] --> Created
  Created --> PaymentPending
  PaymentPending --> Verified
  PaymentPending --> Failed
  Verified --> LedgerPosted
  LedgerPosted --> Reconciled
  Failed --> UserRetry
```
