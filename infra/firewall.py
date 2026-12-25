"""Edge firewall for the local dev gateway (infra/dev_local.py).

It mirrors the rules in gateway/nginx.conf, which protects the Docker and
production stacks, so the app behaves the same with both gateways. When a
rule changes, change it in both files; infra/firewall_check.py runs the same
attack and normal-traffic scenarios against either gateway.

Stdlib only, so it adds no dependency.
"""
from __future__ import annotations

import ipaddress
import re
import threading
import time
from dataclasses import dataclass

MAX_BODY_BYTES = 1024 * 1024  # nginx: client_max_body_size 1m

ALLOWED_METHODS = {"GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"}

# nginx: set_real_ip_from and geo $trusted_network.
TRUSTED_NETWORKS = [
    ipaddress.ip_network(n)
    for n in ("127.0.0.1/32", "10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "::1/128")
]

# nginx: map $uri $restricted_route (private networks only).
RESTRICTED_ROUTES = re.compile(r"^/api/v1/(admin|notifications/dispatch)")

# nginx: map $request_uri $bad_request. Matched against the raw, still
# URL-encoded path and query.
BAD_REQUEST_PATTERNS = [
    r"(\.\./|\.\.\\|%2e%2e|%252e|%00|%c0%ae)",
    r"/\.(?!well-known/)",
    r"\.(php\d?|asp|aspx|jsp|cgi|pl|bak|old|orig|sql|sqlite|db|ini|log|swp|env)(\?|$)",
    r"/(wp-admin|wp-login|wp-content|xmlrpc|phpmyadmin|pma|cgi-bin|actuator|server-status|vendor/phpunit|\.git)",
    r"(union(\s|\+|%20|/\*.*\*/)+(all(\s|\+|%20)+)?select|information_schema|sleep(\s|%20)*\(|benchmark(\s|%20)*\(|(%27|')(\s|\+|%20)*or(\s|\+|%20)+[\d'%])",
    r"(<|%3c)(\s|%20)*(script|iframe|svg|img|object|embed)|javascript:|vbscript:|on(error|load|mouseover)(\s|%20)*(=|%3d)",
    r"(\$\{|%24%7b)(jndi|env|sys):|/etc/passwd|/proc/self|win\.ini|cmd\.exe|/bin/(ba)?sh",
]
BAD_REQUEST = re.compile("|".join(f"(?:{p})" for p in BAD_REQUEST_PATTERNS), re.IGNORECASE)

# nginx: map $http_user_agent $bad_agent.
BAD_AGENT = re.compile(
    r"(sqlmap|nikto|nmap|masscan|zgrab|nuclei|acunetix|wpscan|dirbuster|gobuster|ffuf|"
    r"feroxbuster|havij|w3af|netsparker|jndi:)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Zone:
    name: str
    pattern: re.Pattern[str]
    rate_per_sec: float
    burst: int


# nginx: limit_req_zone + limit_req (burst ... nodelay).
ZONES = [
    Zone("api", re.compile(r"^/api/"), 20.0, 40),
    Zone("auth", re.compile(r"^/api/v1/auth/(login|register)$"), 10 / 60, 5),
    Zone("ai", re.compile(r"^/api/v1/ai/chat$"), 6 / 60, 4),
    Zone("money", re.compile(r"^/api/v1/(trading/orders|funds/deposits|broker/link|broker/orders)"), 30 / 60, 10),
]

CSP = (
    "default-src 'self'; "
    "script-src 'self' 'sha256-wg3ojPP4NV2QgCinNUGOYuASNm1ybGn8Qk0/nqxmf2E='; "
    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
    "font-src 'self' https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self'; "
    "object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'"
)

# nginx: add_header ... always.
SECURITY_HEADERS = {
    "content-security-policy": CSP,
    "strict-transport-security": "max-age=31536000; includeSubDomains",
    "x-content-type-options": "nosniff",
    "x-frame-options": "DENY",
    "referrer-policy": "strict-origin-when-cross-origin",
    "permissions-policy": "camera=(), microphone=(), geolocation=(), payment=(), usb=()",
    "cross-origin-opener-policy": "same-origin",
}

# Response headers from upstreams that only help an attacker fingerprint the stack.
HIDDEN_UPSTREAM_HEADERS = {"server", "x-powered-by"}

BLOCKS = {
    403: ("FORBIDDEN", "Request blocked by the firewall."),
    404: ("NOT_FOUND", "Not found."),
    405: ("METHOD_NOT_ALLOWED", "Method not allowed."),
    413: ("PAYLOAD_TOO_LARGE", "Request body is too large (max 1 MB)."),
    429: ("RATE_LIMITED", "Too many requests. Please wait and try again."),
}


@dataclass(frozen=True)
class Block:
    status: int
    reason: str  # for the log; never sent to the client

    @property
    def body(self) -> dict:
        code, message = BLOCKS[self.status]
        return {"error": {"code": code, "message": message}}

    @property
    def headers(self) -> dict[str, str]:
        return {"retry-after": "60"} if self.status == 429 else {}


def _is_trusted(ip: str) -> bool:
    try:
        addr = ipaddress.ip_address(ip)
    except ValueError:
        return False
    return any(addr in net for net in TRUSTED_NETWORKS if net.version == addr.version)


def client_ip(peer: str, forwarded_for: str | None) -> str:
    """Real client IP, like nginx real_ip_recursive: walk X-Forwarded-For from
    the right while the hop is a trusted proxy; the first untrusted hop wins."""
    if not forwarded_for or not _is_trusted(peer):
        return peer
    ip = peer
    for hop in reversed([h.strip() for h in forwarded_for.split(",") if h.strip()]):
        ip = hop
        if not _is_trusted(hop):
            break
    return ip


class Firewall:
    def __init__(self, clock=time.monotonic) -> None:
        self._clock = clock
        self._lock = threading.Lock()
        # (zone, ip) -> (excess, last_seen): nginx's leaky bucket.
        self._buckets: dict[tuple[str, str], tuple[float, float]] = {}

    def check(
        self,
        *,
        method: str,
        path: str,
        raw_target: str,
        ip: str,
        user_agent: str,
        content_length: int | None,
    ) -> Block | None:
        """Return a Block if the request must be refused, else None.
        Checks run in the same order as in nginx.conf."""
        if method.upper() not in ALLOWED_METHODS:
            return Block(405, f"method {method}")
        if BAD_AGENT.search(user_agent or ""):
            return Block(403, "scanner user agent")
        if BAD_REQUEST.search(raw_target):
            return Block(403, "attack signature in URL")
        if RESTRICTED_ROUTES.search(path) and not _is_trusted(ip):
            return Block(404, "restricted route from untrusted network")
        if content_length is not None and content_length > MAX_BODY_BYTES:
            return Block(413, f"body {content_length} bytes")
        zone = self._rate_limited(path, ip)
        if zone:
            return Block(429, f"rate limit zone {zone}")
        return None

    def _rate_limited(self, path: str, ip: str) -> str | None:
        now = self._clock()
        matching = [z for z in ZONES if z.pattern.search(path)]
        with self._lock:
            updates = {}
            for z in matching:
                excess, last = self._buckets.get((z.name, ip), (0.0, now))
                excess = max(excess - (now - last) * z.rate_per_sec, 0.0) + 1
                if excess > z.burst + 1:
                    return z.name  # refused requests don't fill the bucket
                updates[(z.name, ip)] = (excess, now)
            self._buckets.update(updates)
            if len(self._buckets) > 50_000:  # forget idle clients
                cutoff = now - 600
                self._buckets = {k: v for k, v in self._buckets.items() if v[1] > cutoff}
        return None
