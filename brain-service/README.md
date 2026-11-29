# Financial Brain Service

Editable user memories, derived behavioral patterns, deterministic invest-vs-repay simulations and stress tests (F13).

Part of the **fien.si Enhanced Rewrite** backend. Same architecture as
`identity-service`: FastAPI · async SQLAlchemy 2.0 · asyncpg · Alembic ·
Pydantic v2, layered `routes -> service -> model`, `/api/v1` prefix, typed error
envelope with `request_id`, JWT access-token verification (tokens minted by
identity-service), `/healthz` + `/readyz`.

## Run / test

```bash
docker compose up --build        # API on http://localhost:8000/docs
# or
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
alembic upgrade head             # needs Postgres
uvicorn app.main:app --reload
pytest -q                        # in-memory SQLite, no DB required
ruff check .
```

## Layout

- `app/models/brain.py` — ORM models + initial Alembic migration
- `app/services/brain_service.py` — business logic
- `app/api/v1/brain.py` — routes (user + role-gated admin where applicable)
- `app/core/` — config, error envelope, middleware (shared pattern)
- `tests/` — endpoint tests on in-memory SQLite

> Prototype scope: auth uses a shared HS256 secret across services; move to
> asymmetric JWT/JWKS for real cross-service trust. Audit events are logged;
> wire to `admin-service` `/admin/audit` in production.
