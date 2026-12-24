#!/usr/bin/env python3
"""Run the whole backend locally WITHOUT Docker or Postgres.

    python infra/dev_local.py            # start all services + gateway on :8080
    python infra/dev_local.py --reset    # same, but wipe local databases first

Then, in another terminal:

    cd frontend && npm run dev           # http://localhost:3000 (proxies /api -> :8080)

What it does
- Starts each of the 15 services with uvicorn on 127.0.0.1:8001..8015.
- Each service gets its own SQLite file under .devdata/ (tables are created on
  start-up from the ORM models, the same way the test suite does it).
- All services share the same JWT secret as docker-compose.yml, so a token from
  identity-service is accepted everywhere (and infra/seed.py works unchanged).
- Runs a small gateway on :8080 that reads its routing table straight from
  gateway/nginx.conf, so local routing can never drift from production.
  If frontend/dist exists (npm run build), the gateway serves it too.

Requires the shared venv:  python -m venv .venv && .venv/Scripts/pip install ...
(see README "Run locally without Docker").
"""
from __future__ import annotations

import argparse
import asyncio
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / ".devdata"
JWT_SECRET = "dev-shared-jwt-secret-32-bytes-minimum-xx"  # must match docker-compose.yml
GATEWAY_PORT = 8080
BASE_PORT = 8001

# Upstream name (as used in nginx.conf) -> service directory.
SERVICES = [
    "identity", "consent", "onboarding", "market", "demo", "trading", "funds",
    "portfolio", "ai", "health", "brain", "admin", "broker", "notifications", "profile",
]
PORTS = {name: BASE_PORT + i for i, name in enumerate(SERVICES)}


# --------------------------------------------------------------------------- #
# Single service (runs in its own subprocess so each `app` package is isolated)
# --------------------------------------------------------------------------- #
def run_service(name: str, port: int) -> None:
    svc_dir = ROOT / f"{name}-service"
    sys.path.insert(0, str(svc_dir))
    os.chdir(svc_dir)
    os.environ[f"{name.upper()}_JWT_SECRET"] = JWT_SECRET

    # Settings validate database_url as a PostgresDsn, so point it at SQLite
    # after construction; app.db.base reads the same cached settings object.
    from app.core.config import get_settings

    settings = get_settings()
    db_file = (DATA_DIR / f"{name}.db").as_posix()
    settings.database_url = f"sqlite+aiosqlite:///{db_file}"

    from sqlalchemy.ext.asyncio import create_async_engine

    from app.db.registry import metadata  # imports every model

    async def create_tables() -> None:
        engine = create_async_engine(settings.database_url)
        async with engine.begin() as conn:
            await conn.run_sync(metadata.create_all)
        await engine.dispose()

    asyncio.run(create_tables())

    import logging

    import uvicorn

    from app.main import app

    # Windows' proactor loop logs a harmless ConnectionResetError whenever a
    # client (e.g. the health probe) closes a socket abruptly.
    logging.getLogger("asyncio").setLevel(logging.CRITICAL)
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")


# --------------------------------------------------------------------------- #
# Gateway: same routing as gateway/nginx.conf
# --------------------------------------------------------------------------- #
LOCATION_RE = re.compile(r"location\s+~\s+(\S+)\s*\{\s*proxy_pass\s+http://(\w+);\s*\}")
HOP_HEADERS = {
    "host", "connection", "keep-alive", "transfer-encoding", "te", "upgrade",
    "proxy-authorization", "proxy-authenticate", "trailer", "content-length",
    "content-encoding",
}


def load_routes() -> list[tuple[re.Pattern[str], str]]:
    conf = (ROOT / "gateway" / "nginx.conf").read_text(encoding="utf-8")
    routes = [(re.compile(pat), upstream) for pat, upstream in LOCATION_RE.findall(conf)]
    unknown = {u for _, u in routes} - set(PORTS)
    if unknown:
        raise SystemExit(f"nginx.conf routes to unknown upstreams: {sorted(unknown)}")
    return routes


def build_gateway():
    import httpx
    from starlette.applications import Starlette
    from starlette.requests import Request
    from starlette.responses import FileResponse, JSONResponse, Response
    from starlette.routing import Route

    import logging

    import firewall

    routes = load_routes()
    dist = ROOT / "frontend" / "dist"
    client = httpx.AsyncClient(timeout=150.0)  # local AI models can take ~2 minutes
    fw = firewall.Firewall()
    fw_log = logging.getLogger("gateway.firewall")

    async def guarded(request: Request) -> Response:
        """Edge firewall (mirrors gateway/nginx.conf), then route the request."""
        peer = request.client.host if request.client else ""
        ip = firewall.client_ip(peer, request.headers.get("x-forwarded-for"))
        raw = request.scope.get("raw_path") or request.url.path.encode()
        if request.scope.get("query_string"):
            raw += b"?" + request.scope["query_string"]
        length = request.headers.get("content-length")
        block = fw.check(
            method=request.method,
            path=request.url.path,
            raw_target=raw.decode("latin-1"),
            ip=ip,
            user_agent=request.headers.get("user-agent", ""),
            content_length=int(length) if length and length.isdigit() else None,
        )
        if block is None and request.method in ("POST", "PUT", "PATCH"):
            # Chunked uploads carry no Content-Length: check the real size too.
            if len(await request.body()) > firewall.MAX_BODY_BYTES:
                block = firewall.Block(413, "chunked body too large")
        if block is not None:
            fw_log.warning("blocked %s %s from %s: %s", request.method, request.url.path, ip, block.reason)
            response: Response = JSONResponse(block.body, status_code=block.status, headers=block.headers)
        else:
            response = await proxy(request, ip)
        for name in firewall.HIDDEN_UPSTREAM_HEADERS:
            if name in response.headers:
                del response.headers[name]
        response.headers.update(firewall.SECURITY_HEADERS)
        return response

    async def proxy(request: Request, ip: str) -> Response:
        path = request.url.path
        upstream = next((u for pat, u in routes if pat.search(path)), None)

        if upstream is None:
            if path.startswith("/api/"):
                return JSONResponse(
                    {"error": {"code": "NOT_FOUND", "message": f"No route for {path}"}},
                    status_code=404,
                )
            # SPA: serve built frontend if present, with client-side routing fallback.
            if dist.is_dir():
                target = (dist / path.lstrip("/")).resolve()
                if target.is_file() and dist.resolve() in target.parents:
                    return FileResponse(target)
                return FileResponse(dist / "index.html")
            return Response(
                "fien.si local gateway. Run the frontend with `cd frontend && npm run dev` "
                "and open http://localhost:3000",
                media_type="text/plain",
            )

        url = f"http://127.0.0.1:{PORTS[upstream]}{path}"
        if request.url.query:
            url += f"?{request.url.query}"
        headers = {k: v for k, v in request.headers.items() if k.lower() not in HOP_HEADERS}
        headers["x-forwarded-for"] = ip
        try:
            r = await client.request(
                request.method, url, headers=headers, content=await request.body()
            )
        except httpx.ConnectError:
            return JSONResponse(
                {"error": {"code": "UPSTREAM_DOWN", "message": f"{upstream}-service is not running"}},
                status_code=502,
            )
        out_headers = {k: v for k, v in r.headers.items() if k.lower() not in HOP_HEADERS}
        return Response(r.content, status_code=r.status_code, headers=out_headers)

    # Unused methods are listed too, so the firewall answers them (405) itself.
    methods = sorted(firewall.ALLOWED_METHODS | {
        "TRACE", "TRACK", "CONNECT", "DEBUG", "PROPFIND", "PROPPATCH", "MKCOL", "COPY",
        "MOVE", "LOCK", "UNLOCK", "SEARCH",
    })
    return Starlette(routes=[Route("/{path:path}", guarded, methods=methods)])


# --------------------------------------------------------------------------- #
# Orchestration
# --------------------------------------------------------------------------- #
def load_dotenv(path: Path) -> None:
    """Load KEY=VALUE lines from the root .env (shell variables take precedence)."""
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key, value = key.strip(), value.strip().strip('"').strip("'")
        if key and value and key not in os.environ:
            os.environ[key] = value


def wait_healthy(name: str, port: int, proc: subprocess.Popen, timeout: float = 60) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if proc.poll() is not None:
            return False
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/healthz", timeout=1):
                return True
        except OSError:
            time.sleep(0.3)
    return False


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--reset", action="store_true", help="delete local SQLite databases first")
    parser.add_argument("--service", nargs=2, metavar=("NAME", "PORT"), help=argparse.SUPPRESS)
    args = parser.parse_args()
    sys.stdout.reconfigure(line_buffering=True)  # show progress even when piped

    if args.service:
        run_service(args.service[0], int(args.service[1]))
        return

    load_dotenv(ROOT / ".env")  # e.g. OPENAI_API_KEY; inherited by every service

    if args.reset and DATA_DIR.exists():
        shutil.rmtree(DATA_DIR)
    DATA_DIR.mkdir(exist_ok=True)
    load_routes()  # fail fast if nginx.conf and SERVICES disagree

    procs: dict[str, subprocess.Popen] = {}
    try:
        for name, port in PORTS.items():
            procs[name] = subprocess.Popen(
                [sys.executable, str(Path(__file__).resolve()), "--service", name, str(port)]
            )
        failed = [n for n, p in procs.items() if not wait_healthy(n, PORTS[n], p)]
        for name, port in PORTS.items():
            mark = "FAILED" if name in failed else "up"
            print(f"  {name + '-service':24} :{port}  {mark}")
        if failed:
            raise SystemExit(f"Services failed to start: {', '.join(failed)}")

        import logging

        import uvicorn

        # Same harmless Windows proactor ConnectionResetError noise as in the services.
        logging.getLogger("asyncio").setLevel(logging.CRITICAL)
        ai_mode = "OpenAI" if os.environ.get("OPENAI_API_KEY", "").strip() else \
            "knowledge base only (set OPENAI_API_KEY in .env for LLM answers)"
        print(f"\nAI       {ai_mode}")
        print(f"Gateway  http://localhost:{GATEWAY_PORT}  (routes from gateway/nginx.conf)")
        print("Frontend cd frontend && npm run dev  ->  http://localhost:3000")
        print("Seed     python infra/seed.py        (optional sample market/AI data)\n")
        logging.basicConfig(format="%(levelname)s %(name)s: %(message)s")
        uvicorn.run(
            build_gateway(), host="127.0.0.1", port=GATEWAY_PORT, log_level="warning",
            server_header=False,
        )
    except KeyboardInterrupt:
        pass
    finally:
        for p in procs.values():
            p.terminate()
        for p in procs.values():
            try:
                p.wait(timeout=5)
            except subprocess.TimeoutExpired:
                p.kill()


if __name__ == "__main__":
    main()
