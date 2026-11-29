# Test Strategy

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Testing pyramid

| Layer | Scope | Examples |
| --- | --- | --- |
| Unit | Pure business logic and validation. | Ledger math, financial health scoring, risk checks. |
| Integration | Database, queues, provider adapters, webhooks. | Payment verification, broker sandbox, KYC callback. |
| Contract | API request/response and provider contracts. | OpenAPI schemas, webhook payloads. |
| E2E | Critical user journeys. | Register -> demo order; add funds; order preview/submit. |
| Security | Auth, access control, secrets, dependency and abuse testing. | IDOR, CSRF, prompt injection. |
| AI eval | AI policy, citations, hallucination and safety behavior. | Prompt test suite. |
| UAT | Business acceptance. | Support workflows, release smoke, compliance review. |


## Quality gates

- No Sev-1/Sev-2 open at release.
- Critical flows have automated regression tests.
- Webhooks and idempotency are tested with duplicate/out-of-order events.
- AI changes pass evals before deployment.
