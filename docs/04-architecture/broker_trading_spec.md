# Broker and Trading Specification

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Trading lifecycle

```mermaid
sequenceDiagram
  participant U as User
  participant UI as Frontend
  participant API as Trading API
  participant Risk as Risk/Readiness Checks
  participant Broker as Broker Adapter
  participant Audit as Audit Log
  U->>UI: Create order ticket
  UI->>API: Preview order
  API->>Risk: Validate KYC, broker, funds, instrument, limits
  Risk-->>API: Pass or fail
  API-->>UI: Preview with charges and warnings
  U->>UI: Confirm
  UI->>API: Submit order with idempotency key
  API->>Broker: Submit normalized order
  Broker-->>API: Provider status/reference
  API->>Audit: Record order event
  API-->>UI: Normalized order state
```

## Controls

- Use order preview before submit.
- Block live orders unless readiness checks pass.
- Use idempotency for submit, modify and cancel.
- Normalize broker statuses and store raw references separately.
- Emit audit events for preview, submit, modify, cancel and provider status update.
