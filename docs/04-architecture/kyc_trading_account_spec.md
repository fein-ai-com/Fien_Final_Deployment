# KYC and Trading Account Specification

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## KYC state model

```mermaid
stateDiagram-v2
  [*] --> NotStarted
  NotStarted --> Initiated
  Initiated --> PendingProvider
  PendingProvider --> Verified
  PendingProvider --> Rejected
  PendingProvider --> NeedsManualReview
  Rejected --> RetryAllowed
  NeedsManualReview --> SupportResolved
  SupportResolved --> Verified
```

## Requirements

- Store only required KYC metadata unless business/legal approves document retention.
- Verify provider callback authenticity.
- Separate KYC completion from broker session/linking.
- Display exact next action to the user.
- Allow support to see status timeline without overexposing sensitive documents.
