# Performance and Scalability

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## Hot paths

| Path | Scaling strategy |
| --- | --- |
| Market search/quotes | Caching, provider rate-limit handling, precomputed popular lists. |
| Dashboard | Read models and parallel API calls through BFF. |
| AI chat | Async tool calls, streaming where appropriate, response caching only for safe generic content. |
| Payments/webhooks | Queue, idempotency, retries, reconciliation jobs. |
| Orders | Low-latency validation, provider circuit breaker, clear pending states. |
| Audit logs | Append-only write path and partitioned search/indexing. |


## Performance testing

- Load test public and authenticated reads.
- Stress webhook bursts.
- Test provider slow/failure modes.
- Verify dashboard under cache miss.
- Track p50/p95/p99 per endpoint.
