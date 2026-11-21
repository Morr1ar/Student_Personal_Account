"""Script create first admin

Revision ID: ea510cb87dd0
Revises: 6d1f9a2b7c31
Create Date: 2026-11-21 15:52:23.966697

Seed the very first administrator account. The auth subsystem (migration
6d1f9a2b7c31) stores credentials in `login_data` (login + argon2 password
hash) and links an admin through the `admin` row plus a `user_role` entry
pointing at the 'admin' role. We reproduce exactly what
app/routers/admin.py::create_admin does, but as a one-shot data migration.
"""

from typing import Sequence, Union

from alembic import op
from argon2 import PasswordHasher
from sqlalchemy import text

# revision identifiers, used by Alembic.
revision: str = "ea510cb87dd0"
down_revision: Union[str, Sequence[str], None] = "6d1f9a2b7c31"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


EMAIL = "mail@example.com"
PASSWORD = "password"


def upgrade() -> None:
    password_hash = PasswordHasher().hash(PASSWORD)
    conn = op.get_bind()

    # 1. Reuse the login row if one already exists for this email, otherwise
    #    create it with the argon2-hashed password (same encoding as
    #    backend/app/utils.py::encode).
    login_id = conn.execute(
        text("SELECT login_id FROM login_data WHERE login = :login"),
        {"login": EMAIL},
    ).scalar_one_or_none()
    if login_id is None:
        login_id = conn.execute(
            text(
                "INSERT INTO login_data (login, password_hash) "
                "VALUES (:login, :password_hash) "
                "RETURNING login_id"
            ),
            {"login": EMAIL, "password_hash": password_hash},
        ).scalar_one()

    # 2. Create the admin row bound to this login.
    conn.execute(
        text("INSERT INTO admin (login_id) VALUES (:login_id)"),
        {"login_id": login_id},
    )

    # 3. Make sure the 'admin' role exists, then grant it to this account.
    conn.execute(
        text("INSERT INTO role (name) VALUES ('admin') ON CONFLICT (name) DO NOTHING")
    )
    role_id = conn.execute(
        text("SELECT id FROM role WHERE name = 'admin'"),
    ).scalar_one()

    conn.execute(
        text(
            "INSERT INTO user_role (login_id, role_id, is_active) "
            "VALUES (:login_id, :role_id, true) "
            "ON CONFLICT (login_id, role_id) DO NOTHING"
        ),
        {"login_id": login_id, "role_id": role_id},
    )


def downgrade() -> None:
    conn = op.get_bind()
    # Delete child rows first; deleting the login cascades the rest, but we
    # drop the explicit links to keep the intent clear.
    conn.execute(
        text(
            "DELETE FROM user_role WHERE login_id IN ("
            "SELECT login_id FROM login_data WHERE login = :login)"
        ),
        {"login": EMAIL},
    )
    conn.execute(
        text(
            "DELETE FROM admin WHERE login_id IN ("
            "SELECT login_id FROM login_data WHERE login = :login)"
        ),
        {"login": EMAIL},
    )
    conn.execute(
        text("DELETE FROM login_data WHERE login = :login"),
        {"login": EMAIL},
    )
