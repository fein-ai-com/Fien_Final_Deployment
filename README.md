# fien.si Enhanced Rewrite — Backend Microservices

A prototype microservices backend for the fien.si fintech platform, scaffolded
to the `/docs` architecture pack (API design standards, auth/identity spec,
backend architecture, security & privacy specs).

## Services

| Service | Module | Responsibility | Tests |
| --- | --- | --- | --- |
| [identity-service](identity-service/) | Identity | Email/password auth, Argon2id, JWT access + rotated/revocable refresh tokens, sessions, roles | 6 |
| [consent-service](consent-service/) | Consent | Versioned consent policies, grant/withdraw (append-only), privacy preferences | 7 |
| [onboarding-service](onboarding-service/) | Onboarding | KYC state machine, onboarding step transitions | 7 |
| [market-service](market-service/) | Market | Instrument search, quotes (source+timestamp), deduped news | 6 |
| [demo-service](demo-service/) | Demo | Paper trading: simulated cash, instant fills, holdings | 7 |
| [trading-service](trading-service/) | Trading | Order preview/submit/cancel, risk checks, idempotency, normalized statuses | 7 |
| [funds-service](funds-service/) | Funds/Ledger | Append-only ledger, signed idempotent webhooks, derived balance | 6 |
| [portfolio-service](portfolio-service/) | Portfolio | Holdings, current value, unrealized P/L, allocation | 5 |
| [ai-service](ai-service/) | AI | Guarded RAG chat with citations and safety statuses | 7 |
| [health-service](health-service/) | Financial Health | Multi-dimension health scoring, versioned reports | 6 |
| [brain-service](brain-service/) | Financial Brain | Editable memories, behavioral patterns, simulations, stress tests | 5 |
| [admin-service](admin-service/) | Admin | Audit search, user timeline with masking, feature flags, RBAC | 7 |

**76 tests total, all passing.**

## ▶ Run the full stack (one command)

Everything is orchestrated by the root `docker-compose.yml`: one Postgres (12
databases), all 12 services, an nginx API gateway, and the React frontend — all
behind a single origin so there are no CORS issues.

```bash
docker compose up --build
```

Then open **http://localhost:8080** — register an account and you're in.

Optionally load sample market data + AI knowledge (so the Market and Assistant
pages have content):

```bash
python3 infra/seed.py        # stdlib only, no install needed
```

### What runs where

```
http://localhost:8080            → frontend (SPA) + API gateway (nginx)
        /api/v1/auth/*           → identity-service
        /api/v1/consent/*        → consent-service
        /api/v1/onboarding/*     → onboarding-service
        /api/v1/market/*         → market-service
        /api/v1/demo/*           → demo-service
        /api/v1/trading/*        → trading-service
        /api/v1/funds/*          → funds-service
        /api/v1/portfolio/*      → portfolio-service
        /api/v1/ai/*             → ai-service
        /api/v1/health/*         → health-service
        /api/v1/brain/*          → brain-service
        /api/v1/admin/*          → routed per sub-path (see gateway/nginx.conf)
```

All services share one HS256 JWT secret (set in `docker-compose.yml`) so a token
from `identity-service` is trusted everywhere. Each service runs its Alembic
migrations on startup against its own database.

### Useful commands

```bash
docker compose up --build -d     # run detached
docker compose logs -f gateway   # tail the gateway
docker compose ps                # service status
docker compose down              # stop
docker compose down -v           # stop + wipe databases
```

### ▶ Run locally without Docker

No Docker or Postgres? Run every service directly with Python. Each service
uses its own SQLite file under `.devdata/`, and a small gateway on `:8080` reads
its routing table from `gateway/nginx.conf`, so local routing always matches
production.

```bash
python -m venv .venv
.venv/Scripts/pip install "fastapi>=0.115" "uvicorn[standard]>=0.34" "pydantic[email]>=2.10" \
  "pydantic-settings>=2.7" "sqlalchemy[asyncio]>=2.0.36" asyncpg alembic argon2-cffi \
  pyjwt python-multipart aiosqlite httpx        # on macOS/Linux: .venv/bin/pip

.venv/Scripts/python infra/dev_local.py         # services on :8001-8015, gateway on :8080
.venv/Scripts/python infra/seed.py              # optional sample market + AI data

cd frontend && npm install && npm run dev       # http://localhost:3000
```

Use `infra/dev_local.py --reset` to wipe the local databases.

**AI Assistant answers:** add `OPENAI_API_KEY=sk-...` to a root `.env` file
(copy `.env.example`; optionally set `AI_OPENAI_MODEL`, default `gpt-5.4-mini`)
and restart. Both `dev_local.py` and `docker compose` pick it up. Answers are
then written by the model from the knowledge base and cite it. Without a key,
or if the API call fails, the assistant replies with excerpts from the matching
knowledge-base articles. Order/guaranteed-return requests are refused and
fraud/complaints escalated before the model is ever called.

### Frontend development (hot reload)

With the stack running, iterate on the UI against the live backend:

```bash
cd frontend
npm install
npm run dev                      # http://localhost:3000, proxies /api → :8080
```

## The frontend

A sleek dark **React + Vite + TypeScript + Tailwind v4** SPA in [frontend/](frontend/):

- **Auth** — register / sign in (JWT stored client-side, auto-loads `/auth/me`)
- **Dashboard** — portfolio value & P/L, funds balance, demo cash, allocation bars, animated health-score ring, onboarding status
- **Market** — instrument search with live quote lookup (source + timestamp shown)
- **Demo Trade** — buy/sell simulated positions against ₹1,00,000 paper cash, live holdings table, reset
- **AI Assistant** — guard-railed chat showing the response status (allowed/caution/refused/escalated) and source citations
- **Financial Health** — input form → five-dimension scored report with prioritized actions

Demo Trade, AI Assistant, and Financial Health work for any fresh account with
no seeding required.

## Shared architecture

Every service follows the same shape, established in `identity-service`:

- **Stack**: FastAPI · async SQLAlchemy 2.0 · asyncpg · Alembic · Pydantic v2 · PyJWT
- **Layering**: `api/v1 routes → services (business logic) → models (ORM)` —
  business logic stays storage-agnostic and independently scalable
- **API standards** (`docs/04-architecture/api_design_standards.md`): `/api/v1`
  prefix, typed error envelope `{error:{code,message,details,request_id}}`,
  request/correlation IDs via middleware
- **Auth**: `identity-service` mints JWT access tokens; every other service
  verifies them (shared HS256 secret in the prototype) and enforces the role
  model `user/support/compliance/admin/service`
- **Migrations**: hand-written `alembic/versions/0001_initial.py` per service
- **Tests**: endpoint tests on in-memory SQLite (aiosqlite) — no live DB needed
- **Ops**: `/healthz`, `/readyz`, non-root Dockerfile, `docker-compose.yml`
  (Postgres + auto-migrate), `.env.example`

## Edge firewall

The gateway is the only public entry point, and it filters every request
before any service sees it. The rules live in `gateway/nginx.conf` (Docker and
production) and are mirrored in `infra/firewall.py` (local gateway). Change
both together.

| Rule | Behaviour |
| --- | --- |
| Rate limits, per client IP | Whole API 20/s (burst 40) · login and register 10/min (burst 5) · AI chat 6/min (burst 4) · orders, deposits and broker links 30/min (burst 10) · 50 open connections. Over the limit: `429 RATE_LIMITED` with `Retry-After` |
| Attack signatures in the URL | Path traversal (plain and URL-encoded), null bytes, dotfiles (`.env`, `.git`), scanner targets (`wp-admin`, `phpmyadmin`, `*.php`), SQL injection, XSS and Log4Shell patterns → `403` |
| Scanner tools | `sqlmap`, `nikto`, `nmap`, `nuclei` and similar user agents → `403` |
| Admin and internal routes | `/api/v1/admin/*` and `/api/v1/notifications/dispatch` answer only private networks (VPN, VPC, localhost). Everyone else gets `404` |
| Request limits | 1 MB body (`413`), 10 s to send headers and body (stops slow-client attacks), only `GET HEAD POST PUT PATCH DELETE OPTIONS` (`405`) |
| Security headers | Strict Content-Security-Policy, HSTS, `X-Frame-Options: DENY`, `nosniff`, Referrer-Policy, Permissions-Policy. The server version is hidden |

The real client IP is read from `X-Forwarded-For` only when the request comes
from a private network, such as the load balancer, so internet clients can't
spoof it. JSON request bodies are not pattern-matched at the edge. Each service
validates them against its schema, and all SQL is parameterised.

The CSP allows the inline theme script in `frontend/index.html` by its hash. If
you edit that script, update the hash in both firewall files; the check below
prints the new value.

Check a running gateway (sends real attacks, floods and normal traffic):

```bash
python infra/firewall_check.py                        # local gateway
python infra/firewall_check.py http://127.0.0.1:8080  # Docker nginx
```

## Run everything

Each service is independent. Per service:

```bash
cd <service>
docker compose up --build        # http://localhost:8000/docs
```

Or run the test suite for one:

```bash
cd <service> && python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]" && pytest -q && ruff check .
```

## Live trading on Zerodha

With a linked Zerodha account, **Trade → Zerodha (live)** places **real** delivery (CNC)
orders on NSE/BSE, market or limit (broker-service `POST /api/v1/broker/orders`). Today's
order book and cancelling open orders use `GET /api/v1/broker/orders` and
`DELETE /api/v1/broker/orders/{id}`.

- Every order is confirmed in the UI and carries an `Idempotency-Key`; each request is
  recorded in `broker_order_requests` *before* it is sent, so a retry never places it twice.
  If the connection drops mid-send the request is marked `unknown` and is never resent:
  the user is told to check the order book.
- Market orders are sent with `market_protection=-1`; Kite rejects API market orders without it.
- **Static IP:** since 1 April 2026 Zerodha accepts API orders only from IPs registered on
  the Kite developer account (max two). Production sends from its NAT addresses
  `13.200.165.150` and `65.2.229.43`; keep both registered, or every order is rejected.
- Offering live trading to the public through one Kite app may need Zerodha's approval
  under SEBI's retail algo framework; confirm with Zerodha before opening it to users.

## Prototype boundaries (intentional next steps)

- **Auth**: shared HS256 secret → move to asymmetric JWT / JWKS for real
  cross-service trust.
- **Audit**: services log audit events; wire them to `admin-service`
  `/admin/audit` as the central trail.
- **Inter-service calls**: trading/portfolio readiness and holding sync are
  stubbed; wire to onboarding/funds/market in production.
- **Provider adapters** (broker, payments, market data, LLM) are simulated
  deterministically — swap in real adapters behind the existing interfaces.
- **AI**: deterministic RAG generator — replace with a real LLM call (latest
  Claude model) keeping the same policy/safety/citation guardrails.
