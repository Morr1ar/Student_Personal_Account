"""Initial commit

Revision ID: 9391b464bf67
Revises:
Create Date: 2026-11-22 11:16:07.520969

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "9391b464bf67"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


ENUM_NAMES = [
    "sex_enum",
    "learning_type_enum",
    "student_status_enum",
    "form_obucheniya_enum",
    "lesson_kind_enum",
    "group_predmet_type_enum",
    "discipline_lesson_kind_enum",
    "attendance_status_enum",
    "score_part_key_enum",
    "uvedomlenie_type_enum",
    "uvedomlenie_priority_enum",
    "zayavleniya_status_enum",
]


def upgrade() -> None:
    """Upgrade schema."""

    op.create_table(
        "students",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("login", sa.String(255), nullable=False),
        sa.Column("password_hashed", sa.String(255), nullable=False),
        sa.Column("personal_email", sa.String(255), nullable=False),
        sa.Column("student_card_number", sa.String(64), nullable=True),
        sa.Column("phone_number", sa.String(32), nullable=False),
        sa.Column("date_of_birth", sa.Date(), nullable=False),
        sa.Column("sex", sa.Enum("male", "female", name="sex_enum"), nullable=False),
        sa.Column(
            "learning_type",
            sa.Enum("budget", "target", "paid", name="learning_type_enum"),
            nullable=False,
        ),
        sa.Column("first_name", sa.String(100), nullable=False),
        sa.Column("middle_name", sa.String(100), nullable=True),
        sa.Column("last_name", sa.String(100), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "active",
                "expelled",
                "graduate",
                "academic_leave",
                name="student_status_enum",
            ),
            nullable=False,
            server_default="active",
        ),
        sa.Column(
            "created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()
        ),
        sa.UniqueConstraint("login", name="uq_students_login"),
        sa.UniqueConstraint(
            "student_card_number", name="uq_students_student_card_number"
        ),
        sa.CheckConstraint(
            "personal_email <> login",
            name="ck_students_personal_email_not_login",
        ),
    )

    op.create_table(
        "groups",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(64), nullable=False),
        sa.Column("course", sa.Integer(), nullable=False),
        sa.Column("form_podrazd", sa.String(255), nullable=False),
        sa.Column("vip_podrazd", sa.String(255), nullable=False),
        sa.Column("napravlenie_podgotovki", sa.String(255), nullable=False),
        sa.Column(
            "form_obucheniya",
            sa.Enum(
                "full_time", "part_time", "extramural", name="form_obucheniya_enum"
            ),
            nullable=False,
        ),
    )

    op.create_table(
        "students_groups",
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("group_id", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("student_id", "group_id", name="pk_students_groups"),
        sa.UniqueConstraint("student_id", name="uq_students_groups_student_id"),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["group_id"], ["groups.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_students_groups_group_id", "students_groups", ["group_id"])

    op.create_table(
        "semesters",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=False),
    )

    op.create_table(
        "teachers",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("first_name", sa.String(100), nullable=False),
        sa.Column("middle_name", sa.String(100), nullable=True),
        sa.Column("last_name", sa.String(100), nullable=False),
    )

    op.create_table(
        "predmet",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(255), nullable=False),
    )

    op.create_table(
        "schedule_lessons",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("group_id", sa.Integer(), nullable=False),
        sa.Column("predmet_id", sa.Integer(), nullable=False),
        sa.Column("teacher_id", sa.Integer(), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("start_time", sa.Time(), nullable=False),
        sa.Column("end_time", sa.Time(), nullable=False),
        sa.Column(
            "kind",
            sa.Enum("lecture", "practice", "lab", name="lesson_kind_enum"),
            nullable=False,
        ),
        sa.Column("room", sa.String(64), nullable=False),
        sa.Column("building", sa.String(64), nullable=False),
        sa.Column(
            "is_cancelled", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
        sa.ForeignKeyConstraint(["group_id"], ["groups.id"]),
        sa.ForeignKeyConstraint(["predmet_id"], ["predmet.id"]),
        sa.ForeignKeyConstraint(["teacher_id"], ["teachers.id"]),
    )
    op.create_index(
        "ix_schedule_lessons_group_date", "schedule_lessons", ["group_id", "date"]
    )
    op.create_index(
        "ix_schedule_lessons_teacher_id", "schedule_lessons", ["teacher_id"]
    )

    op.create_table(
        "group_predmet",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("group_id", sa.Integer(), nullable=False),
        sa.Column("predmet_id", sa.Integer(), nullable=False),
        sa.Column("semester_id", sa.Integer(), nullable=False),
        sa.Column(
            "type",
            sa.Enum("credit", "exam", name="group_predmet_type_enum"),
            nullable=False,
        ),
        sa.Column("max_score", sa.Integer(), nullable=False, server_default="130"),
        sa.Column("pass_score", sa.Integer(), nullable=False, server_default="40"),
        sa.ForeignKeyConstraint(["group_id"], ["groups.id"]),
        sa.ForeignKeyConstraint(["predmet_id"], ["predmet.id"]),
        sa.ForeignKeyConstraint(["semester_id"], ["semesters.id"]),
        sa.UniqueConstraint(
            "group_id",
            "predmet_id",
            "semester_id",
            name="uq_group_predmet_group_predmet_semester",
        ),
    )

    op.create_table(
        "discipline_lessons",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("group_predmet_id", sa.Integer(), nullable=False),
        sa.Column("date", sa.DateTime(), nullable=False),
        sa.Column(
            "kind",
            sa.Enum("lecture", "practice", name="discipline_lesson_kind_enum"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["group_predmet_id"], ["group_predmet.id"], ondelete="CASCADE"
        ),
    )
    op.create_index(
        "ix_discipline_lessons_group_predmet_id",
        "discipline_lessons",
        ["group_predmet_id"],
    )

    op.create_table(
        "lesson_attendance",
        sa.Column("lesson_id", sa.Integer(), nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column(
            "status",
            sa.Enum("attended", "missed", name="attendance_status_enum"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("lesson_id", "student_id", name="pk_lesson_attendance"),
        sa.ForeignKeyConstraint(
            ["lesson_id"], ["discipline_lessons.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"], ondelete="CASCADE"),
    )
    op.create_index(
        "ix_lesson_attendance_student_id", "lesson_attendance", ["student_id"]
    )

    op.create_table(
        "score_parts",
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("group_predmet_id", sa.Integer(), nullable=False),
        sa.Column(
            "key",
            sa.Enum(
                "current",
                "attendance",
                "semester",
                "labor",
                "achievements",
                "additional",
                name="score_part_key_enum",
            ),
            nullable=False,
        ),
        sa.Column("label", sa.String(255), nullable=False),
        sa.Column("score", sa.Numeric(6, 2), nullable=False, server_default="0"),
        sa.Column("max", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint(
            "student_id", "group_predmet_id", "key", name="pk_score_parts"
        ),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["group_predmet_id"], ["group_predmet.id"], ondelete="CASCADE"
        ),
    )

    op.create_table(
        "academ_zadolhenosti",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("predmet_id", sa.Integer(), nullable=False),
        sa.Column("srok_sdaci", sa.Date(), nullable=False),
        sa.Column("semester_id", sa.Integer(), nullable=False),
        sa.Column("closed_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["students.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["predmet_id"], ["predmet.id"]),
        sa.ForeignKeyConstraint(["semester_id"], ["semesters.id"]),
    )
    op.create_index(
        "ix_academ_zadolhenosti_user_id", "academ_zadolhenosti", ["user_id"]
    )

    op.create_table(
        "news",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()
        ),
    )

    op.create_table(
        "uvedomlenie",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "type",
            sa.Enum(
                "news",
                "deadline",
                "schedule_change",
                "request_status",
                "system",
                name="uvedomlenie_type_enum",
            ),
            nullable=False,
        ),
        sa.Column(
            "priority",
            sa.Enum("low", "normal", "high", name="uvedomlenie_priority_enum"),
            nullable=False,
            server_default="normal",
        ),
        sa.Column("link", sa.String(512), nullable=True),
    )

    op.create_table(
        "students_uvedomlenie",
        sa.Column("uvedomlenie_id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("is_read", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.PrimaryKeyConstraint(
            "uvedomlenie_id", "user_id", name="pk_students_uvedomlenie"
        ),
        sa.ForeignKeyConstraint(
            ["uvedomlenie_id"], ["uvedomlenie.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["user_id"], ["students.id"], ondelete="CASCADE"),
    )
    op.create_index(
        "ix_students_uvedomlenie_user_id", "students_uvedomlenie", ["user_id"]
    )

    op.create_table(
        "zayavleniya_type",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
    )

    op.create_table(
        "zayavleniya",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("number", sa.String(64), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("zayavleniya_type_id", sa.Integer(), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "latest_update", sa.DateTime(), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "status",
            sa.Enum(
                "new",
                "done",
                "rejected",
                "archive",
                name="zayavleniya_status_enum",
            ),
            nullable=False,
            server_default="new",
        ),
        sa.Column("answer", sa.Text(), nullable=False, server_default=""),
        sa.UniqueConstraint("number", name="uq_zayavleniya_number"),
        sa.ForeignKeyConstraint(["user_id"], ["students.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["zayavleniya_type_id"], ["zayavleniya_type.id"]),
    )
    op.create_index("ix_zayavleniya_user_id", "zayavleniya", ["user_id"])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("zayavleniya")
    op.drop_table("zayavleniya_type")
    op.drop_table("students_uvedomlenie")
    op.drop_table("uvedomlenie")
    op.drop_table("news")
    op.drop_table("academ_zadolhenosti")
    op.drop_table("score_parts")
    op.drop_table("lesson_attendance")
    op.drop_table("discipline_lessons")
    op.drop_table("group_predmet")
    op.drop_table("schedule_lessons")
    op.drop_table("predmet")
    op.drop_table("teachers")
    op.drop_table("semesters")
    op.drop_table("students_groups")
    op.drop_table("groups")
    op.drop_table("students")

    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        for name in ENUM_NAMES:
            sa.Enum(name=name).drop(bind, checkfirst=True)
