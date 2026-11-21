"""Seed student and teacher roles

Revision ID: b3f8c21d90a7
Revises: ea510cb87dd0
Create Date: 2026-11-21 16:30:00.000000

The auth subsystem (6d1f9a2b7c31) defines the role table but leaves the rows
empty; the first-admin migration (ea510cb87dd0) seeds only 'admin'. The
registration endpoints (admin/teacher/student) resolve a role by name, so the
'student' and 'teacher' rows must exist first. Seed all three idempotently,
mirroring the ON CONFLICT pattern already used there.
"""

from typing import Sequence, Union

from alembic import op
from sqlalchemy import text

revision: str = "b3f8c21d90a7"
down_revision: Union[str, Sequence[str], None] = "ea510cb87dd0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    conn = op.get_bind()
    for name in ("student", "teacher", "admin"):
        conn.execute(
            text(
                "INSERT INTO role (name) VALUES (:name) "
                "ON CONFLICT (name) DO NOTHING"
            ),
            {"name": name},
        )


def downgrade() -> None:
    conn = op.get_bind()
    conn.execute(
        text(
            "DELETE FROM user_role WHERE role_id IN ("
            "SELECT id FROM role WHERE name IN ('student', 'teacher', 'admin'))"
        )
    )
    conn.execute(
        text("DELETE FROM role WHERE name IN ('student', 'teacher', 'admin')")
    )
