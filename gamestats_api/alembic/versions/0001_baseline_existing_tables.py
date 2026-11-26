"""baseline existing tables

Revision ID: 0001
Revises:
Create Date: 2026-11-25

Describes the schema that already existed before Alembic was added
(games without price, users, refresh_tokens). Each table is created only
if missing, so an existing database is left untouched.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())

    if not inspector.has_table("games"):
        op.create_table(
            "games",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("title", sa.String(255), nullable=False),
            sa.Column("genre", sa.String(100), nullable=False),
            sa.Column("platform", sa.String(100), nullable=False),
            sa.Column("status", sa.String(50), nullable=False),
            sa.Column("rating", sa.Float()),
            sa.Column("hours_played", sa.Float(), nullable=False),
        )
        for col in ("id", "title", "genre", "platform", "status"):
            op.create_index(f"ix_games_{col}", "games", [col])

    if not inspector.has_table("users"):
        op.create_table(
            "users",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("username", sa.String(50), nullable=False),
            sa.Column("password_hash", sa.String(255), nullable=False),
        )
        op.create_index("ix_users_id", "users", ["id"])
        op.create_index("ix_users_username", "users", ["username"], unique=True)

    if not inspector.has_table("refresh_tokens"):
        op.create_table(
            "refresh_tokens",
            sa.Column("jti", sa.String(64), primary_key=True),
            sa.Column("username", sa.String(50), nullable=False),
            sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
            sa.Column("revoked", sa.Boolean(), nullable=False),
        )
        op.create_index("ix_refresh_tokens_username", "refresh_tokens", ["username"])


def downgrade() -> None:
    op.drop_table("refresh_tokens")
    op.drop_table("users")
    op.drop_table("games")
