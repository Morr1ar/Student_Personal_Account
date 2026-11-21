"""Add auth, roles and profiles

Revision ID: 6d1f9a2b7c31
Revises: a4782c562599
Create Date: 2026-11-19 16:35:00.000000

Tables for the authentication subsystem: a canonical role table, the
(login, role) association with an active flag, per-role profile storage, and a
token-revocation blacklist used by logout.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision: str = "6d1f9a2b7c31"
down_revision: Union[str, Sequence[str], None] = "a4782c562599"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "role",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column("name", sa.String(length=50), nullable=False, unique=True),
        sa.CheckConstraint(
            "name IN ('student', 'teacher', 'admin')",
            name="chk_role_name",
        ),
    )

    op.create_table(
        "user_role",
        sa.Column(
            "id", sa.BigInteger(), sa.Identity(always=False), primary_key=True
        ),
        sa.Column(
            "login_id",
            sa.BigInteger(),
            sa.ForeignKey("login_data.login_id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "role_id", sa.Integer(), sa.ForeignKey("role.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("is_active", sa.Boolean(), server_default="true", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.UniqueConstraint("login_id", "role_id", name="uq_user_role"),
    )

    op.create_table(
        "role_profile",
        sa.Column(
            "id", sa.BigInteger(), sa.Identity(always=False), primary_key=True
        ),
        sa.Column(
            "login_id",
            sa.BigInteger(),
            sa.ForeignKey("login_data.login_id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "role_id", sa.Integer(), sa.ForeignKey("role.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("data", JSONB(), server_default="{}", nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            onupdate=sa.func.now(),
            nullable=False,
        ),
        sa.UniqueConstraint("login_id", "role_id", name="uq_role_profile"),
    )

    op.create_table(
        "revoked_token",
        sa.Column(
            "id", sa.BigInteger(), sa.Identity(always=False), primary_key=True
        ),
        sa.Column("token_hash", sa.String(length=255), nullable=False, unique=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )


def downgrade() -> None:
    op.drop_table("revoked_token")
    op.drop_table("role_profile")
    op.drop_table("user_role")
    op.drop_table("role")
