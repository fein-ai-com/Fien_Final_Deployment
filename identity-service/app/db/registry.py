"""Imports all ORM models so Alembic's autogenerate sees the full metadata."""
from app.db.base import Base
from app.models import user as _user  # noqa: F401

metadata = Base.metadata
