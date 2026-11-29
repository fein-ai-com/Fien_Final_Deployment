#!/usr/bin/env python3
"""Seed demo data into a running stack (http://localhost:8080 by default).

Mints a short-lived admin+service JWT with the shared dev secret (stdlib only,
no pyjwt) and loads sample instruments, quotes, news and AI knowledge so the
Market and Assistant pages show real content.

Usage:  python3 infra/seed.py
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time
import urllib.error
import urllib.request
import uuid

BASE = "http://localhost:8080/api/v1"
SECRET = b"dev-shared-jwt-secret-32-bytes-minimum-xx"  # must match docker-compose


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def mint_token() -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    now = int(time.time())
    payload = {
        "sub": str(uuid.uuid4()),
        "roles": ["admin", "service", "compliance"],
        "type": "access",
        "iat": now,
        "exp": now + 3600,
    }
    signing_input = f"{_b64(json.dumps(header).encode())}.{_b64(json.dumps(payload).encode())}"
    sig = hmac.new(SECRET, signing_input.encode(), hashlib.sha256).digest()
    return f"{signing_input}.{_b64(sig)}"


def call(method: str, path: str, body: dict, token: str) -> None:
    req = urllib.request.Request(
        f"{BASE}{path}",
        data=json.dumps(body).encode(),
        method=method,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"},
    )
    try:
        with urllib.request.urlopen(req) as r:
            print(f"  {method} {path} -> {r.status}")
    except urllib.error.HTTPError as e:
        print(f"  {method} {path} -> {e.code} {e.read().decode()[:120]}")


INSTRUMENTS = [
    {"symbol": "TCS", "name": "Tata Consultancy Services", "exchange": "NSE", "sector": "IT"},
    {"symbol": "INFY", "name": "Infosys", "exchange": "NSE", "sector": "IT"},
    {"symbol": "HDFCBANK", "name": "HDFC Bank", "exchange": "NSE", "sector": "Banking"},
    {"symbol": "RELIANCE", "name": "Reliance Industries", "exchange": "NSE", "sector": "Energy"},
    {"symbol": "TATAMOTORS", "name": "Tata Motors", "exchange": "NSE", "sector": "Auto"},
]
QUOTES = [
    {"symbol": "TCS", "price": 3850.40, "source": "demo-feed"},
    {"symbol": "INFY", "price": 1620.10, "source": "demo-feed"},
    {"symbol": "HDFCBANK", "price": 1685.75, "source": "demo-feed"},
    {"symbol": "RELIANCE", "price": 2945.00, "source": "demo-feed"},
    {"symbol": "TATAMOTORS", "price": 985.30, "source": "demo-feed"},
]
NEWS = [
    {"external_id": "n1", "title": "IT majors rally on strong guidance", "url": "https://example.com/it",
     "source": "Demo Wire", "scope": "market_wide"},
    {"external_id": "n2", "title": "Banking stocks steady ahead of policy", "url": "https://example.com/bank",
     "source": "Demo Wire", "scope": "market_wide"},
]
KNOWLEDGE = [
    {"title": "Diversification", "content": "Diversification spreads investments across assets and sectors to reduce risk; it does not eliminate risk.",
     "source": "fien.si KB", "tags": "risk diversification portfolio invest"},
    {"title": "Emergency fund", "content": "An emergency fund of 3-6 months of expenses protects you from selling investments during a crisis.",
     "source": "fien.si KB", "tags": "emergency savings cashflow risk"},
    {"title": "Compounding", "content": "Compounding means earning returns on past returns; longer horizons amplify it.",
     "source": "fien.si KB", "tags": "compounding returns invest horizon"},
]


def main() -> None:
    token = mint_token()
    now_iso = time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime())
    print("Seeding instruments…")
    for i in INSTRUMENTS:
        call("PUT", "/admin/market/instruments", i, token)
    print("Seeding quotes…")
    for q in QUOTES:
        call("PUT", "/admin/market/quotes", {**q, "as_of": now_iso}, token)
    print("Seeding news…")
    for n in NEWS:
        call("POST", "/admin/market/news", {**n, "published_at": now_iso}, token)
    print("Seeding AI knowledge…")
    for k in KNOWLEDGE:
        call("POST", "/admin/ai/knowledge", k, token)
    print("Done. Refresh the app.")


if __name__ == "__main__":
    main()
