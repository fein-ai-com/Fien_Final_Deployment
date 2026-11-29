"""Versioned, compliance-safe notification templates (notifications_spec).

Senders reference a template key + context rather than free-form copy, so legal
can review messaging centrally.
"""
from __future__ import annotations

from app.models.notifications import Category

# key -> (category, title template, body template)
TEMPLATES: dict[str, tuple[Category, str, str]] = {
    "welcome": (
        Category.account, "Welcome to fien.si",
        "Hi {name}, your account is ready. Explore the demo to get started.",
    ),
    "kyc_verified": (
        Category.account, "KYC verified",
        "Your identity verification is complete. You can now link a broker.",
    ),
    "kyc_rejected": (
        Category.account, "KYC needs attention",
        "We couldn't verify your details. Please review and resubmit.",
    ),
    "deposit_confirmed": (
        Category.funds, "Funds added", "₹{amount} has been added to your account.",
    ),
    "order_filled": (
        Category.trade, "Order filled",
        "Your {side} order for {qty} {symbol} was filled.",
    ),
    "broker_linked": (
        Category.account, "Broker connected", "Your {broker} account is now linked.",
    ),
    "security_alert": (
        Category.security, "Security alert",
        "{detail} If this wasn't you, contact support immediately.",
    ),
}


class UnknownTemplate(KeyError):
    pass


def render(key: str, context: dict) -> tuple[Category, str, str]:
    if key not in TEMPLATES:
        raise UnknownTemplate(key)
    category, title, body = TEMPLATES[key]
    return category, title.format(**context), body.format(**context)
