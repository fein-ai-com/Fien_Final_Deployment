"""zerodha: encrypted access token + account name, default broker zerodha

Revision ID: 0002_zerodha
Revises: 0001_initial
Create Date: 2026-11-29
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002_zerodha"
down_revision: str | None = "0001_initial"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    with op.batch_alter_table("broker_connections") as batch:
        batch.add_column(sa.Column("access_token_enc", sa.Text(), nullable=True))
        batch.add_column(sa.Column("account_name", sa.String(120), nullable=True))
        batch.alter_column("broker", server_default="zerodha")


def downgrade() -> None:
    with op.batch_alter_table("broker_connections") as batch:
        batch.alter_column("broker", server_default="angelone")
        batch.drop_column("account_name")
        batch.drop_column("access_token_enc")
