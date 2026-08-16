#!/usr/bin/env python3
"""Apply Python prod-hardening across every service:

1. /readyz performs a real DB ping (SELECT 1) instead of returning static OK.
2. Structured JSON logging via a shared logging config imported in main.

Idempotent — safe to re-run.
"""
import glob
import pathlib
import re

ROOT = pathlib.Path("/Users/rohan/Fein")

JSON_LOG = '''"""Structured JSON logging for production. One line per log record."""
from __future__ import annotations

import json
import logging
import sys


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        # Promote structured extras (e.g. user_id, status) attached via `extra=`.
        for key, value in record.__dict__.items():
            if key not in _RESERVED and not key.startswith("_"):
                payload[key] = value
        if record.exc_info:
            payload["exc_info"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str)


_RESERVED = set(logging.LogRecord("", 0, "", 0, "", (), None).__dict__) | {"taskName"}


def configure_logging(level: str = "INFO") -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(level)
'''

READYZ_BODY = '''    @app.get("/readyz", tags=["ops"])
    async def readyz() -> dict[str, str]:
        # Real readiness: verify the database is reachable.
        try:
            async with engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
        except Exception:
            raise HTTPException(status_code=503, detail="database unavailable")
        return {"status": "ready"}'''

for svc in sorted(glob.glob(str(ROOT / "*-service"))):
    svc = pathlib.Path(svc)
    # 1. write shared logging module
    (svc / "app/core/logging_config.py").write_text(JSON_LOG)

    main = svc / "app/main.py"
    t = main.read_text()

    # 2. imports: text + HTTPException + configure_logging
    if "from sqlalchemy import text" not in t:
        t = t.replace(
            "from app.db.base import engine",
            "from sqlalchemy import text\n\nfrom app.core.logging_config import configure_logging\nfrom app.db.base import engine",
        )
    if "from fastapi import FastAPI" in t and "HTTPException" not in t:
        t = t.replace("from fastapi import FastAPI", "from fastapi import FastAPI, HTTPException")

    # 3. swap logging.basicConfig for configure_logging
    t = re.sub(r"logging\.basicConfig\(level=settings\.log_level\)", "configure_logging(settings.log_level)", t)

    # 4. replace the static readyz with a DB-pinging one
    t = re.sub(
        r'    @app\.get\("/readyz".*?return \{"status": "ready"\}',
        READYZ_BODY,
        t,
        flags=re.DOTALL,
    )

    main.write_text(t)
    print("hardened", svc.name)

print("done")
