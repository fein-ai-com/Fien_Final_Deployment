"""Financial health models. Inputs are self-reported; reports are versioned and
timestamped (financial_health_spec)."""
from __future__ import annotations

import datetime as dt
import uuid

from sqlalchemy import JSON, DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

REPORT_VERSION = "1.0"


class HealthReport(Base):
    __tablename__ = "health_reports"

    # Microsecond-precision client-side default so successive reports order
    # deterministically (server now() is only second-resolution on some DBs).
    created_at: Mapped[dt.datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: dt.datetime.now(tz=dt.UTC)
    )
    user_id: Mapped[uuid.UUID] = mapped_column(index=True)
    inputs: Mapped[dict] = mapped_column(JSON)          # self-reported, marked as such
    dimensions: Mapped[dict] = mapped_column(JSON)      # per-dimension sub-scores
    score: Mapped[int] = mapped_column(Integer)
    band: Mapped[str] = mapped_column(String(20))
    top_risks: Mapped[list] = mapped_column(JSON)
    actions: Mapped[list] = mapped_column(JSON)
    report_version: Mapped[str] = mapped_column(String(10), default=REPORT_VERSION)
