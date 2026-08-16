"""Imports all ORM models so Alembic autogenerate sees full metadata."""
from app.db.base import Base
from app.models import onboarding as _m  # noqa: F401

metadata = Base.metadata
