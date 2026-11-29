# C4 Container Diagram

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

```mermaid
flowchart TB
  User((Retail user)) --> Web[Frontend app]
  Admin((Admin/support)) --> AdminWeb[Admin console]
  Web --> BFF[Backend API / BFF]
  AdminWeb --> BFF
  BFF --> Domain[Domain services]
  Domain --> DB[(PostgreSQL / primary store)]
  Domain --> Cache[(Redis cache)]
  Domain --> Queue[(Job queue)]
  Domain --> Audit[(Audit/event store)]
  Domain --> Vector[(Vector DB)]
  Domain --> Broker[Broker API]
  Domain --> Pay[Payment gateway]
  Domain --> KYC[KYC/document provider]
  Domain --> Market[Market/news provider]
  Domain --> LLM[LLM provider]
  Domain --> Obs[Observability stack]
```

## Container responsibilities

| Container | Responsibilities |
| --- | --- |
| Frontend app | User journeys, forms, data display, accessibility, safe confirmation UX. |
| Admin console | Support workflows, issue investigation, audit/search with RBAC. |
| Backend API/BFF | Auth, authorization, request validation, orchestration and API contracts. |
| Domain services | Financial records, onboarding, provider adapters, AI and reports. |
| Primary store | Transactional user, ledger, order, portfolio and consent data. |
| Cache | Market data and low-risk read caching. |
| Queue | Webhooks, reconciliation, AI/report jobs, notifications. |
| Audit/event store | Append-only operational and compliance evidence. |
