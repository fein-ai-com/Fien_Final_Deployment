# Consent Service

Consent & privacy-preferences microservice for the **fien.si Enhanced Rewrite**.
Module #2 from `docs/04-architecture/backend_architecture.md` (Consent: versioned
consent, privacy preferences, marketing opt-in).

Built to `docs/05-security-compliance-ai/privacy_data_protection.md`: every
consent is recorded with **purpose, text version, timestamp and a withdrawal
path**, and the record trail is **append-only** (immutable audit).

## Stack & layout

Same shape as `identity-service` — FastAPI · async SQLAlchemy 2.0 · asyncpg ·
Alembic · PyJWT · Pydantic v2, layered `routes → service → repository → model`.

- `models/consent.py` — `ConsentPolicy` (versioned text per purpose) + append-only `ConsentRecord`
- `services/consent_service.py` — publish versions, record grant/withdraw, derive current state
- `api/v1/consent.py` — user consent routes + admin/compliance policy publishing

Auth: verifies access tokens minted by **identity-service** (shared HS256 secret
in the prototype).

## Domain model

- **Policy** — publishing a version deactivates the prior one; only one active version per purpose.
- **Record** — grant/withdraw is a new immutable row. Current state = latest event per purpose.
- **Staleness** — `up_to_date` is false when a user consented to an older policy version (re-consent needed).

## Endpoints (`/api/v1`)

| Method | Path | Auth | Purpose |
| --- | --- | --- | --- |
| GET | `/consent/me` | access token | Current consent state across all purposes |
| POST | `/consent/me/decisions` | access token | Grant or withdraw a purpose |
| GET | `/consent/me/history` | access token | Append-only consent audit trail |
| GET | `/consent/policies/{purpose}` | — | Active policy text/version |
| POST | `/admin/consent/policies` | admin/compliance | Publish a new policy version |
| GET | `/healthz`, `/readyz` | — | Liveness / readiness |

## Run / test

```bash
docker compose up --build          # API on http://localhost:8000/docs
# or
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
pytest -q                          # 7 e2e tests, in-memory SQLite, no DB needed
ruff check .
```

## Next steps (not in prototype)

- Data export/delete workflows (privacy spec user rights).
- Publish consent-changed events for downstream services (onboarding gating).
- Asymmetric JWT verification (JWKS) instead of shared secret.
