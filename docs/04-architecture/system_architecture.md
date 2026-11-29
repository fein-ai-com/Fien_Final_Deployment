# System Architecture Document

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Target architecture

```mermaid
flowchart LR
  U[Web and mobile clients] --> G[API gateway / BFF]
  G --> A[Identity and consent service]
  G --> O[Onboarding service]
  G --> M[Market data service]
  G --> P[Portfolio service]
  G --> D[Demo trading service]
  G --> T[Trading service]
  G --> F[Funds and ledger service]
  G --> AI[AI assistant service]
  G --> H[Financial health service]
  G --> N[Notification service]
  A --> DB[(Primary database)]
  O --> DB
  P --> DB
  D --> DB
  T --> DB
  F --> DB
  AI --> V[(Vector store)]
  AI --> LLM[LLM provider]
  M --> Cache[(Cache)]
  M --> MD[Market/news providers]
  T --> BR[Broker provider]
  F --> PG[Payment gateway]
  O --> KYC[KYC provider]
  All[All services] --> AUD[Audit/event log]
  All --> OBS[Logs metrics traces]
```

## Architecture decisions

| Decision | Reason |
| --- | --- |
| Use provider adapters | Broker, KYC, payments and market APIs will change; isolate them. |
| Use immutable ledger | Money movement must be reconstructable and auditable. |
| Use event/audit log for sensitive state changes | Support compliance, support and incident response. |
| Keep AI service separate | Centralizes policies, RAG, evaluation and prompt security. |
| Use feature flags | Allows staged rollout and safe disablement. |


## Deployment units

Start with a modular monolith or small set of services if team size is limited, but preserve domain boundaries in code. Extract services only when operational complexity justifies it.
