# API Design Standards

| Field | Value |
| --- | --- |
| Project | fien.si Enhanced Rewrite |
| Status | Draft target-state documentation for full rewrite |
| Owner | Product + Engineering |
| Updated | 2026-06-04 |
| Source posture | Prototype used only as product inspiration; target design is a clean enhanced system |

## API conventions

- Prefix target APIs with `/api/v1`.
- Use JSON request/response bodies and typed error envelopes.
- Use idempotency key header for payment, order and webhook-sensitive operations.
- Include request ID and correlation ID in responses/logs.
- Use pagination, filtering and sorting consistently for list endpoints.
- Return normalized domain statuses instead of exposing raw provider statuses directly.

## Error envelope

```json
{
  "error": {
    "code": "PAYMENT_WEBHOOK_SIGNATURE_INVALID",
    "message": "Payment verification failed.",
    "details": {},
    "request_id": "req_..."
  }
}
```

## Status examples

| Domain | Statuses |
| --- | --- |
| KYC | not_started, pending, verified, rejected, needs_support |
| Payment | created, pending, verified, failed, ledger_posted, reconciled |
| Order | draft, validated, submitted, open, partially_filled, filled, cancelled, rejected, failed |
| Broker connection | not_linked, linking, active, expired, revoked, error |
| AI response | allowed, caution, refused, escalated |
