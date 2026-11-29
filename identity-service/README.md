# Identity Service

Authentication & identity microservice for the **fien.si Enhanced Rewrite**.
Scaffolded to match the project docs:

- `docs/04-architecture/auth_identity_spec.md` — roles, short-lived access +
  rotated/revocable refresh tokens, session list, audit events.
- `docs/04-architecture/api_design_standards.md` — `/api/v1` prefix, typed error
  envelope with `request_id`, correlation IDs.
- `docs/04-architecture/backend_architecture.md` — validation at the boundary,
  storage abstracted behind domain models, audit emission.
- `docs/04-architecture/config_secrets_management.md` — secrets from env/secret
  manager only.

## Stack

FastAPI · async SQLAlchemy 2.0 · asyncpg · Alembic · Argon2id · PyJWT · Pydantic v2

## Layout

```
app/
  api/v1/        HTTP routes (auth, admin)
  api/deps.py    DI: sessions, services, current-user/role guards
  core/          config, security (hashing/JWT), errors, middleware
  db/            async engine + declarative base
  models/        SQLAlchemy ORM (User, Session)
  repositories/  data-access layer (no SQL leaks into services)
  schemas/       Pydantic request/response contracts
  services/      business logic (AuthService)
alembic/         async migrations (0001 = users + sessions)
tests/           full auth flow on in-memory SQLite
```

The layering (`routes → service → repository → model`) keeps business logic
storage-agnostic so the service scales independently of the DB.

## Run locally

```bash
# 1. With Docker (Postgres + migrations + API)
docker compose up --build      # API on http://localhost:8000/docs

# 2. Bare metal
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env           # then set IDENTITY_JWT_SECRET
alembic upgrade head           # needs a running Postgres
uvicorn app.main:app --reload
```

## Test / lint

```bash
pytest -q          # 6 e2e tests, no DB required (in-memory SQLite)
ruff check .
mypy app
```

## Endpoints (`/api/v1`)

| Method | Path | Auth | Purpose |
| --- | --- | --- | --- |
| POST | `/auth/register` | — | Create account (Argon2id hash) |
| POST | `/auth/login` | — | Issue access + refresh token pair |
| POST | `/auth/refresh` | refresh token | Rotate session, revoke old token |
| POST | `/auth/logout` | refresh token | Revoke session |
| GET | `/auth/me` | access token | Current user |
| GET | `/auth/sessions` | access token | List own sessions |
| DELETE | `/auth/sessions/{id}` | access token | Revoke a session |
| GET | `/admin/users/{id}/sessions` | admin role | Admin session lookup |
| GET | `/healthz`, `/readyz` | — | Liveness / readiness |

## Production hardening (next steps, not in the prototype)

- Move refresh-token store to support reuse-detection (revoke whole family on
  replay of a rotated token).
- Add rate limiting on login / refresh (auth spec) — e.g. Redis token bucket.
- Wire `logger("identity.audit")` events to the real audit module.
- MFA / step-up auth hooks for sensitive actions.
- Email verification + password-reset flows.
- Asymmetric JWT (RS256/EdDSA) with keys from the secret manager for multi-service verification.
