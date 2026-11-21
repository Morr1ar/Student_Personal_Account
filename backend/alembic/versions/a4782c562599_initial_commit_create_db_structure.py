"""Initial commit, create db structure

Revision ID: a4782c562599
Revises:
Create Date: 2026-11-16 18:34:03.385056

All ids are bigint identity. All datetime columns are timestamptz.
Enums are enforced with CHECK constraints (simpler for migrations than native
PostgreSQL ENUM types). Everything the spec calls "computed" is kept as a plain
stored column for now; derivation lives in the application layer.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "a4782c562599"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "faculty",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.UniqueConstraint("name", name="uq_faculty_name"),
    )

    op.create_table(
        "direction",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column(
            "faculty_id", sa.BigInteger(), sa.ForeignKey("faculty.id"), nullable=False
        ),
        sa.Column("code", sa.String(length=255), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.UniqueConstraint("code", name="uq_direction_code"),
    )

    op.create_table(
        "study_info",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column("forming_unit", sa.String(length=255), nullable=False),
        sa.Column("issuing_unit", sa.String(length=255), nullable=False),
        sa.Column("specialty", sa.String(length=255), nullable=False),
        sa.Column("form_of_study", sa.String(length=255), nullable=False),
        sa.CheckConstraint(
            "form_of_study IN ('Очная', 'Очно-заочная', 'Заочная')",
            name="chk_study_info_form_of_study",
        ),
    )

    op.create_table(
        "study_group",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column(
            "direction_id",
            sa.BigInteger(),
            sa.ForeignKey("direction.id"),
            nullable=False,
        ),
        sa.Column(
            "study_info_id",
            sa.BigInteger(),
            sa.ForeignKey("study_info.id"),
            nullable=False,
        ),
        sa.Column("program_code", sa.String(length=255), nullable=False),
        sa.Column("number", sa.SmallInteger(), nullable=False),
        sa.Column("admission_year", sa.SmallInteger(), nullable=False),
        sa.CheckConstraint("number BETWEEN 1 AND 99", name="chk_study_group_number"),
        sa.UniqueConstraint(
            "program_code", "number", "admission_year", name="uq_study_group"
        ),
    )

    op.create_table(
        "login_data",
        sa.Column(
            "login_id", sa.BigInteger(), sa.Identity(always=False), primary_key=True
        ),
        sa.Column("login", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.UniqueConstraint("login", name="uq_login_data_login"),
    )

    op.create_table(
        "student",
        sa.Column(
            "student_id", sa.BigInteger(), sa.Identity(always=False), primary_key=True
        ),
        sa.Column(
            "login_id",
            sa.BigInteger(),
            sa.ForeignKey("login_data.login_id"),
            nullable=False,
        ),
        sa.Column("last_name", sa.String(length=255), nullable=False),
        sa.Column("first_name", sa.String(length=255), nullable=False),
        sa.Column("middle_name", sa.String(length=255), nullable=True),
        sa.Column("sex", sa.String(length=255), nullable=False),
        sa.Column("phone_number", sa.String(length=255), nullable=True),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("birth_date", sa.Date(), nullable=False),
        sa.Column(
            "group_id", sa.BigInteger(), sa.ForeignKey("study_group.id"), nullable=False
        ),
        sa.Column("account_number", sa.String(length=255), nullable=False),
        sa.Column(
            "status",
            sa.String(length=255),
            nullable=False,
            server_default="Учения",
        ),
        sa.Column("learning_type", sa.String(length=255), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint("sex IN ('М', 'Ж')", name="chk_student_sex"),
        sa.CheckConstraint(
            "status IN ('Учения', 'Академ', 'Отчислен', 'Выпускник')",
            name="chk_student_status",
        ),
        sa.CheckConstraint(
            "learning_type IN ('Платный', 'Бесплатный', 'Целевое')",
            name="chk_student_learning_type",
        ),
        sa.UniqueConstraint("phone_number", name="uq_student_phone"),
        sa.UniqueConstraint("email", name="uq_student_email"),
        sa.UniqueConstraint("account_number", name="uq_student_account_number"),
        sa.UniqueConstraint("login_id", name="uq_student_login_id"),
    )

    op.create_table(
        "employee",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column("last_name", sa.String(length=255), nullable=False),
        sa.Column("first_name", sa.String(length=255), nullable=False),
        sa.Column("middle_name", sa.String(length=255), nullable=True),
        sa.Column("position", sa.String(length=255), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.UniqueConstraint("email", name="uq_employee_email"),
    )

    op.create_table(
        "teacher",
        sa.Column(
            "teacher_id", sa.BigInteger(), sa.Identity(always=False), primary_key=True
        ),
        sa.Column(
            "login_id",
            sa.BigInteger(),
            sa.ForeignKey("login_data.login_id"),
            nullable=False,
        ),
        sa.Column("last_name", sa.String(length=255), nullable=False),
        sa.Column("first_name", sa.String(length=255), nullable=False),
        sa.Column("middle_name", sa.String(length=255), nullable=True),
        sa.Column("birth_date", sa.Date(), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.UniqueConstraint("email", name="uq_teacher_email"),
        sa.UniqueConstraint("login_id", name="uq_teacher_login_id"),
    )

    op.create_table(
        "admin",
        sa.Column(
            "admin_id", sa.BigInteger(), sa.Identity(always=False), primary_key=True
        ),
        sa.Column(
            "login_id",
            sa.BigInteger(),
            sa.ForeignKey("login_data.login_id"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.UniqueConstraint("login_id", name="uq_admin_login_id"),
    )

    op.create_table(
        "department",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column(
            "head_id",
            sa.BigInteger(),
            sa.ForeignKey("teacher.teacher_id"),
            nullable=True,
        ),
        sa.Column(
            "faculty_id", sa.BigInteger(), sa.ForeignKey("faculty.id"), nullable=False
        ),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("abbreviation", sa.String(length=255), nullable=False),
        sa.UniqueConstraint("abbreviation", name="uq_department_abbreviation"),
    )

    op.create_table(
        "subject",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column(
            "department_id",
            sa.BigInteger(),
            sa.ForeignKey("department.id"),
            nullable=False,
        ),
    )

    op.create_table(
        "job_title",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.UniqueConstraint("name", name="uq_job_title_name"),
    )

    op.create_table(
        "teacher_department",
        sa.Column(
            "teacher_id",
            sa.BigInteger(),
            sa.ForeignKey("teacher.teacher_id"),
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            "department_id",
            sa.BigInteger(),
            sa.ForeignKey("department.id"),
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            "job_title_id",
            sa.BigInteger(),
            sa.ForeignKey("job_title.id"),
            primary_key=True,
            nullable=False,
        ),
    )

    op.create_table(
        "semester",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column("academic_year", sa.SmallInteger(), nullable=False),
        sa.Column("number", sa.SmallInteger(), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=False),
        sa.CheckConstraint("number IN (1, 2)", name="chk_semester_number"),
        sa.CheckConstraint("end_date > start_date", name="chk_semester_dates"),
        sa.UniqueConstraint("academic_year", "number", name="uq_semester"),
    )

    op.create_table(
        "study_plan",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column(
            "direction_id",
            sa.BigInteger(),
            sa.ForeignKey("direction.id"),
            nullable=False,
        ),
        sa.Column(
            "subject_id", sa.BigInteger(), sa.ForeignKey("subject.id"), nullable=False
        ),
        sa.Column("admission_year", sa.SmallInteger(), nullable=False),
        sa.Column("semester_number", sa.SmallInteger(), nullable=False),
        sa.Column("control_form", sa.String(length=255), nullable=False),
        sa.Column(
            "lecture_hours", sa.SmallInteger(), server_default="0", nullable=False
        ),
        sa.Column(
            "practice_hours", sa.SmallInteger(), server_default="0", nullable=False
        ),
        sa.Column("lab_hours", sa.SmallInteger(), server_default="0", nullable=False),
        sa.Column("total_hours", sa.SmallInteger(), nullable=False),
        sa.CheckConstraint(
            "semester_number BETWEEN 1 AND 12", name="chk_study_plan_semester_number"
        ),
        sa.CheckConstraint(
            "control_form IN ('Экзамен', 'Зачет', 'Курсовая')",
            name="chk_study_plan_control_form",
        ),
        sa.UniqueConstraint(
            "direction_id",
            "subject_id",
            "admission_year",
            "semester_number",
            "control_form",
            name="uq_study_plan",
        ),
    )

    op.create_table(
        "teacher_assignment",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column(
            "teacher_id",
            sa.BigInteger(),
            sa.ForeignKey("teacher.teacher_id"),
            nullable=False,
        ),
        sa.Column(
            "group_id", sa.BigInteger(), sa.ForeignKey("study_group.id"), nullable=False
        ),
        sa.Column(
            "semester_id", sa.BigInteger(), sa.ForeignKey("semester.id"), nullable=False
        ),
        sa.Column(
            "study_plan_id",
            sa.BigInteger(),
            sa.ForeignKey("study_plan.id"),
            nullable=False,
        ),
        sa.Column("role", sa.String(length=255), nullable=False),
        sa.CheckConstraint(
            "role IN ('Лектор', 'Практик', 'Лаборант')",
            name="chk_teacher_assignment_role",
        ),
        sa.UniqueConstraint(
            "teacher_id",
            "group_id",
            "semester_id",
            "study_plan_id",
            "role",
            name="uq_teacher_assignment",
        ),
    )

    op.create_table(
        "current_grade",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column(
            "student_id",
            sa.BigInteger(),
            sa.ForeignKey("student.student_id"),
            nullable=False,
        ),
        sa.Column(
            "study_plan_id",
            sa.BigInteger(),
            sa.ForeignKey("study_plan.id"),
            nullable=False,
        ),
        sa.Column(
            "teacher_id",
            sa.BigInteger(),
            sa.ForeignKey("teacher.teacher_id"),
            nullable=True,
        ),
        sa.Column("work_type", sa.String(length=255), nullable=False),
        sa.Column("points", sa.Numeric(5, 2), nullable=False),
        sa.Column("max_points", sa.Numeric(5, 2), nullable=False),
        sa.Column("obtained_date", sa.Date(), nullable=False),
        sa.CheckConstraint("points >= 0", name="chk_current_grade_points"),
        sa.CheckConstraint("points <= max_points", name="chk_current_grade_max_points"),
    )
    op.create_index(
        "idx_current_grade_student_plan",
        "current_grade",
        ["student_id", "study_plan_id"],
    )

    op.create_table(
        "final_grade",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column(
            "student_id",
            sa.BigInteger(),
            sa.ForeignKey("student.student_id"),
            nullable=False,
        ),
        sa.Column(
            "study_plan_id",
            sa.BigInteger(),
            sa.ForeignKey("study_plan.id"),
            nullable=False,
        ),
        sa.Column("total_points", sa.Numeric(5, 2), nullable=True),
        sa.Column("result", sa.String(length=255), nullable=False),
        sa.Column("grade", sa.SmallInteger(), nullable=True),
        sa.Column("graded_date", sa.Date(), nullable=False),
        sa.CheckConstraint(
            "result IN ('Зачет', 'Незачет', 'Не допущен')",
            name="chk_final_grade_result",
        ),
        sa.CheckConstraint(
            "grade IS NULL OR grade IN (2, 3, 4, 5)",
            name="chk_final_grade_grade",
        ),
        sa.UniqueConstraint("student_id", "study_plan_id", name="uq_final_grade"),
    )

    op.create_table(
        "debt",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column(
            "student_id",
            sa.BigInteger(),
            sa.ForeignKey("student.student_id"),
            nullable=False,
        ),
        sa.Column(
            "study_plan_id",
            sa.BigInteger(),
            sa.ForeignKey("study_plan.id"),
            nullable=False,
        ),
        sa.Column(
            "semester_id", sa.BigInteger(), sa.ForeignKey("semester.id"), nullable=False
        ),
        sa.Column("status", sa.String(length=255), nullable=False),
        sa.Column("obtained_date", sa.Date(), nullable=False),
        sa.Column("planned_conversion_date", sa.Date(), nullable=False),
        sa.Column("actual_conversion_date", sa.Date(), nullable=True),
        sa.Column("closed_date", sa.Date(), nullable=True),
        sa.CheckConstraint(
            "status IN ('Семестровый', 'Годовой', 'Закрыт')",
            name="chk_debt_status",
        ),
    )
    op.create_index(
        "uq_debt_active",
        "debt",
        ["student_id", "study_plan_id"],
        unique=True,
        postgresql_where=sa.text("status <> 'Закрыт'"),
    )

    op.create_table(
        "retake",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column("debt_id", sa.BigInteger(), sa.ForeignKey("debt.id"), nullable=False),
        sa.Column("attempt_number", sa.SmallInteger(), nullable=False),
        sa.Column(
            "teacher_id",
            sa.BigInteger(),
            sa.ForeignKey("teacher.teacher_id"),
            nullable=True,
        ),
        sa.Column("commission", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("points", sa.Numeric(5, 2), nullable=True),
        sa.Column("result", sa.String(length=255), nullable=False),
        sa.CheckConstraint("attempt_number >= 1", name="chk_retake_attempt_number"),
        sa.CheckConstraint(
            "result IN ('Зачет', 'Незачет', 'Не явился')",
            name="chk_retake_result",
        ),
        sa.UniqueConstraint("debt_id", "attempt_number", name="uq_retake"),
    )

    op.create_table(
        "classroom",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column("building", sa.String(length=255), nullable=False),
        sa.Column("number", sa.String(length=255), nullable=False),
        sa.Column("capacity", sa.SmallInteger(), nullable=False),
        sa.CheckConstraint("capacity > 0", name="chk_classroom_capacity"),
        sa.UniqueConstraint("building", "number", name="uq_classroom"),
    )

    op.create_table(
        "class_session",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column(
            "teacher_id",
            sa.BigInteger(),
            sa.ForeignKey("teacher.teacher_id"),
            nullable=False,
        ),
        sa.Column(
            "classroom_id",
            sa.BigInteger(),
            sa.ForeignKey("classroom.id"),
            nullable=True,
        ),
        sa.Column(
            "subject_id", sa.BigInteger(), sa.ForeignKey("subject.id"), nullable=False
        ),
        sa.Column(
            "semester_id", sa.BigInteger(), sa.ForeignKey("semester.id"), nullable=False
        ),
        sa.Column("start_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("end_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "status",
            sa.String(length=255),
            nullable=False,
            server_default="Стандартное",
        ),
        sa.Column("class_type", sa.String(length=255), nullable=False),
        sa.Column(
            "original_class_id",
            sa.BigInteger(),
            sa.ForeignKey("class_session.id"),
            nullable=True,
        ),
        sa.CheckConstraint("end_at > start_at", name="chk_class_session_times"),
        sa.CheckConstraint(
            "status IN ('Стандартное', 'Перенесенное', 'Отмененное')",
            name="chk_class_session_status",
        ),
        sa.CheckConstraint(
            "class_type IN ('Лекция', 'Практика', 'Лабораторная')",
            name="chk_class_session_type",
        ),
    )
    # Recommended (optional): overlap protection for teacher and classroom among
    # non-cancelled sessions. Needs a GIST index, so it is deferred to keep this
    # migration simple:
    #   op.execute("ALTER TABLE class_session ADD CONSTRAINT no_class_overlap EXCLUDE USING GIST"
    #              "  WITH (= teacher_id) RANGE WITH (start_at, end_at)")
    #   op.execute("CREATE INDEX ... ON class_session USING GIST (teacher_id, tstzrange(start_at, end_at))")

    op.create_table(
        "class_group",
        sa.Column(
            "class_id",
            sa.BigInteger(),
            sa.ForeignKey("class_session.id"),
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            "group_id",
            sa.BigInteger(),
            sa.ForeignKey("study_group.id"),
            primary_key=True,
            nullable=False,
        ),
    )

    op.create_table(
        "request_type",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.UniqueConstraint("name", name="uq_request_type_name"),
    )

    op.create_table(
        "request",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column(
            "student_id",
            sa.BigInteger(),
            sa.ForeignKey("student.student_id"),
            nullable=False,
        ),
        sa.Column(
            "request_type_id",
            sa.BigInteger(),
            sa.ForeignKey("request_type.id"),
            nullable=False,
        ),
        sa.Column(
            "submitted_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("status", sa.String(length=255), nullable=False),
        sa.Column("student_comment", sa.Text(), nullable=True),
        sa.Column("student_file", sa.String(length=255), nullable=True),
        sa.CheckConstraint(
            "status IN ('Принята в работу', 'В работе', 'Выполнено', 'Отклонено')",
            name="chk_request_status",
        ),
    )

    op.create_table(
        "request_history",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column(
            "request_id", sa.BigInteger(), sa.ForeignKey("request.id"), nullable=False
        ),
        sa.Column(
            "employee_id", sa.BigInteger(), sa.ForeignKey("employee.id"), nullable=True
        ),
        sa.Column("status", sa.String(length=255), nullable=False),
        sa.Column(
            "occurred_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("employee_comment", sa.Text(), nullable=True),
        sa.CheckConstraint(
            "status IN ('Принята в работу', 'В работе', 'Выполнено', 'Отклонено')",
            name="chk_request_history_status",
        ),
    )
    op.create_index(
        "idx_request_history_request_time",
        "request_history",
        ["request_id", "occurred_at"],
    )

    op.create_table(
        "announcement",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("recipient", sa.String(length=255), nullable=False),
        sa.Column(
            "faculty_id", sa.BigInteger(), sa.ForeignKey("faculty.id"), nullable=True
        ),
        sa.Column(
            "direction_id",
            sa.BigInteger(),
            sa.ForeignKey("direction.id"),
            nullable=True,
        ),
        sa.Column(
            "group_id", sa.BigInteger(), sa.ForeignKey("study_group.id"), nullable=True
        ),
        sa.Column(
            "author_id", sa.BigInteger(), sa.ForeignKey("employee.id"), nullable=True
        ),
        sa.Column(
            "published_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("valid_until", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "recipient IN ('Факультет', 'Направление', 'Группа', 'Все')",
            name="chk_announcement_recipient_type",
        ),
        sa.CheckConstraint(
            "(recipient = 'Все' AND faculty_id IS NULL AND direction_id IS NULL AND group_id IS NULL) "
            "OR (recipient <> 'Все' AND "
            "(CASE WHEN faculty_id IS NOT NULL THEN 1 ELSE 0 END) + "
            "(CASE WHEN direction_id IS NOT NULL THEN 1 ELSE 0 END) + "
            "(CASE WHEN group_id IS NOT NULL THEN 1 ELSE 0 END) = 1)",
            name="chk_announcement_recipient_target",
        ),
    )

    op.create_table(
        "notification_type",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.UniqueConstraint("name", name="uq_notification_type_name"),
    )

    op.create_table(
        "notification",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column(
            "student_id",
            sa.BigInteger(),
            sa.ForeignKey("student.student_id"),
            nullable=False,
        ),
        sa.Column(
            "notification_type_id",
            sa.BigInteger(),
            sa.ForeignKey("notification_type.id"),
            nullable=False,
        ),
        sa.Column(
            "announcement_id",
            sa.BigInteger(),
            sa.ForeignKey("announcement.id"),
            nullable=True,
        ),
        sa.Column(
            "request_id", sa.BigInteger(), sa.ForeignKey("request.id"), nullable=True
        ),
        sa.Column("debt_id", sa.BigInteger(), sa.ForeignKey("debt.id"), nullable=True),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("read_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index(
        "idx_notification_student_read_created",
        "notification",
        ["student_id", "read_at", "created_at"],
    )


def downgrade() -> None:
    op.drop_table("notification")
    op.drop_table("notification_type")
    op.drop_table("announcement")
    op.drop_table("request_history")
    op.drop_table("request")
    op.drop_table("request_type")
    op.drop_table("class_group")
    op.drop_table("class_session")
    op.drop_table("classroom")
    op.drop_table("retake")
    op.drop_table("debt")
    op.drop_table("final_grade")
    op.drop_table("current_grade")
    op.drop_table("teacher_assignment")
    op.drop_table("study_plan")
    op.drop_table("semester")
    op.drop_table("teacher_department")
    op.drop_table("job_title")
    op.drop_table("subject")
    op.drop_table("department")
    op.drop_table("teacher")
    op.drop_table("employee")
    op.drop_table("admin")
    op.drop_table("student")
    op.drop_table("login_data")
    op.drop_table("study_group")
    op.drop_table("study_info")
    op.drop_table("direction")
    op.drop_table("faculty")
