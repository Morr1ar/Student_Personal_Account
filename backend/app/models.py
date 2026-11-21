"""SQLAlchemy ORM models, derived from backend/alembic/versions.

Two live migrations define the schema:
  * a4782c562599_initial_commit_create_db_structure.py  (academic structure)
  * 6d1f9a2b7c31_add_auth_roles_and_profiles.py        (auth, roles, profiles, revoke)
Tables are bigint identity PKs; datetimes are timestamptz; enum columns are
enforced with CHECK constraints. Everything below mirrors those migrations.
"""

from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship

from backend.app.database import Base


# --------------------------------------------------------------------------- #
#  Academic structure (migration a4782c562599)                                 #
# --------------------------------------------------------------------------- #
class Faculty(Base):
    __tablename__ = "faculty"

    id = Column(BigInteger, primary_key=True)
    name = Column(String(255), nullable=False)

    __table_args__ = (UniqueConstraint("name", name="uq_faculty_name"),)

    directions = relationship("Direction", back_populates="faculty")


class Direction(Base):
    __tablename__ = "direction"

    id = Column(BigInteger, primary_key=True)
    faculty_id = Column(BigInteger, ForeignKey("faculty.id"), nullable=False)
    code = Column(String(255), nullable=False)
    name = Column(String(255), nullable=False)

    __table_args__ = (UniqueConstraint("code", name="uq_direction_code"),)

    faculty = relationship("Faculty", back_populates="directions")


class StudyInfo(Base):
    __tablename__ = "study_info"

    id = Column(BigInteger, primary_key=True)
    forming_unit = Column(String(255), nullable=False)
    issuing_unit = Column(String(255), nullable=False)
    specialty = Column(String(255), nullable=False)
    form_of_study = Column(String(255), nullable=False)

    __table_args__ = (
        CheckConstraint(
            "form_of_study IN ('Очные', 'Очно-заочная', 'Заочная')",
            name="chk_study_info_form_of_study",
        ),
    )


class StudyGroup(Base):
    __tablename__ = "study_group"

    id = Column(BigInteger, primary_key=True)
    direction_id = Column(BigInteger, ForeignKey("direction.id"), nullable=False)
    study_info_id = Column(BigInteger, ForeignKey("study_info.id"), nullable=False)
    program_code = Column(String(255), nullable=False)
    number = Column(SmallInteger, nullable=False)
    admission_year = Column(SmallInteger, nullable=False)

    __table_args__ = (
        CheckConstraint("number BETWEEN 1 AND 99", name="chk_study_group_number"),
        UniqueConstraint(
            "program_code", "number", "admission_year", name="uq_study_group"
        ),
    )

    direction = relationship("Direction", foreign_keys=[direction_id])
    study_info = relationship("StudyInfo", foreign_keys=[study_info_id])


class LoginData(Base):
    __tablename__ = "login_data"

    login_id = Column(BigInteger, primary_key=True)
    login = Column(String(255), nullable=False)
    password_hash = Column(String(255), nullable=False)

    __table_args__ = (UniqueConstraint("login", name="uq_login_data_login"),)


class Student(Base):
    __tablename__ = "student"

    student_id = Column(BigInteger, primary_key=True)
    login_id = Column(
        BigInteger,
        ForeignKey("login_data.login_id", ondelete="CASCADE"),
        nullable=False,
    )
    last_name = Column(String(255), nullable=False)
    first_name = Column(String(255), nullable=False)
    middle_name = Column(String(255), nullable=True)
    sex = Column(String(255), nullable=False)
    phone_number = Column(String(255), nullable=True)
    email = Column(String(255), nullable=False)
    birth_date = Column(Date, nullable=False)
    group_id = Column(BigInteger, ForeignKey("study_group.id"), nullable=False)
    account_number = Column(String(255), nullable=False)
    status = Column(String(255), nullable=False, server_default="Учения")
    learning_type = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    __table_args__ = (
        CheckConstraint("sex IN ('М', 'Ж')", name="chk_student_sex"),
        CheckConstraint(
            "status IN ('Учения', 'Академ', 'Отчислен', 'Выпускник')",
            name="chk_student_status",
        ),
        CheckConstraint(
            "learning_type IN ('Платный', 'Бесплатный', 'Целевое')",
            name="chk_student_learning_type",
        ),
        UniqueConstraint("phone_number", name="uq_student_phone"),
        UniqueConstraint("email", name="uq_student_email"),
        UniqueConstraint("account_number", name="uq_student_account_number"),
        UniqueConstraint("login_id", name="uq_student_login_id"),
    )

    login_data = relationship("LoginData", foreign_keys=[login_id])
    group = relationship("StudyGroup", foreign_keys=[group_id])


class Employee(Base):
    __tablename__ = "employee"

    id = Column(BigInteger, primary_key=True)
    last_name = Column(String(255), nullable=False)
    first_name = Column(String(255), nullable=False)
    middle_name = Column(String(255), nullable=True)
    position = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False)

    __table_args__ = (UniqueConstraint("email", name="uq_employee_email"),)


class Teacher(Base):
    __tablename__ = "teacher"

    teacher_id = Column(BigInteger, primary_key=True)
    login_id = Column(
        BigInteger,
        ForeignKey("login_data.login_id", ondelete="CASCADE"),
        nullable=False,
    )
    last_name = Column(String(255), nullable=False)
    first_name = Column(String(255), nullable=False)
    middle_name = Column(String(255), nullable=True)
    birth_date = Column(Date, nullable=False)
    email = Column(String(255), nullable=False)

    __table_args__ = (
        UniqueConstraint("email", name="uq_teacher_email"),
        UniqueConstraint("login_id", name="uq_teacher_login_id"),
    )

    login_data = relationship("LoginData", foreign_keys=[login_id])


class Admin(Base):
    __tablename__ = "admin"

    admin_id = Column(BigInteger, primary_key=True)
    login_id = Column(
        BigInteger,
        ForeignKey("login_data.login_id", ondelete="CASCADE"),
        nullable=False,
    )
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    __table_args__ = (UniqueConstraint("login_id", name="uq_admin_login_id"),)

    login_data = relationship("LoginData", foreign_keys=[login_id])


class Department(Base):
    __tablename__ = "department"

    id = Column(BigInteger, primary_key=True)
    head_id = Column(BigInteger, ForeignKey("teacher.teacher_id"), nullable=True)
    faculty_id = Column(BigInteger, ForeignKey("faculty.id"), nullable=False)
    name = Column(String(255), nullable=False)
    abbreviation = Column(String(255), nullable=False)

    __table_args__ = (UniqueConstraint("abbreviation", name="uq_department_abbreviation"),)

    head = relationship("Teacher", foreign_keys=[head_id])
    faculty = relationship("Faculty", foreign_keys=[faculty_id])


class Subject(Base):
    __tablename__ = "subject"

    id = Column(BigInteger, primary_key=True)
    name = Column(String(255), nullable=False)
    department_id = Column(BigInteger, ForeignKey("department.id"), nullable=False)

    department = relationship("Department", foreign_keys=[department_id])


class JobTitle(Base):
    __tablename__ = "job_title"

    id = Column(BigInteger, primary_key=True)
    name = Column(String(255), nullable=False)

    __table_args__ = (UniqueConstraint("name", name="uq_job_title_name"),)


class TeacherDepartment(Base):
    __tablename__ = "teacher_department"
    __table_args__ = (
        # composite primary key
    )

    teacher_id = Column(
        BigInteger,
        ForeignKey("teacher.teacher_id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False,
    )
    department_id = Column(
        BigInteger,
        ForeignKey("department.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False,
    )
    job_title_id = Column(
        BigInteger,
        ForeignKey("job_title.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False,
    )

    teacher = relationship("Teacher", foreign_keys=[teacher_id])
    department = relationship("Department", foreign_keys=[department_id])
    job_title = relationship("JobTitle", foreign_keys=[job_title_id])


class Semester(Base):
    __tablename__ = "semester"

    id = Column(BigInteger, primary_key=True)
    academic_year = Column(SmallInteger, nullable=False)
    number = Column(SmallInteger, nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)

    __table_args__ = (
        CheckConstraint("number IN (1, 2)", name="chk_semester_number"),
        CheckConstraint("end_date > start_date", name="chk_semester_dates"),
        UniqueConstraint("academic_year", "number", name="uq_semester"),
    )


class StudyPlan(Base):
    __tablename__ = "study_plan"

    id = Column(BigInteger, primary_key=True)
    direction_id = Column(BigInteger, ForeignKey("direction.id"), nullable=False)
    subject_id = Column(BigInteger, ForeignKey("subject.id"), nullable=False)
    admission_year = Column(SmallInteger, nullable=False)
    semester_number = Column(SmallInteger, nullable=False)
    control_form = Column(String(255), nullable=False)
    lecture_hours = Column(SmallInteger, nullable=False, server_default="0")
    practice_hours = Column(SmallInteger, nullable=False, server_default="0")
    lab_hours = Column(SmallInteger, nullable=False, server_default="0")
    total_hours = Column(SmallInteger, nullable=False)

    __table_args__ = (
        CheckConstraint("semester_number BETWEEN 1 AND 12", name="chk_study_plan_semester_number"),
        CheckConstraint(
            "control_form IN ('Экзамен', 'Зачет', 'Курсовая')",
            name="chk_study_plan_control_form",
        ),
        UniqueConstraint(
            "direction_id",
            "subject_id",
            "admission_year",
            "semester_number",
            "control_form",
            name="uq_study_plan",
        ),
    )

    direction = relationship("Direction", foreign_keys=[direction_id])
    subject = relationship("Subject", foreign_keys=[subject_id])


class TeacherAssignment(Base):
    __tablename__ = "teacher_assignment"

    id = Column(BigInteger, primary_key=True)
    teacher_id = Column(BigInteger, ForeignKey("teacher.teacher_id"), nullable=False)
    group_id = Column(BigInteger, ForeignKey("study_group.id"), nullable=False)
    semester_id = Column(BigInteger, ForeignKey("semester.id"), nullable=False)
    study_plan_id = Column(BigInteger, ForeignKey("study_plan.id"), nullable=False)
    role = Column(String(255), nullable=False)

    __table_args__ = (
        CheckConstraint("role IN ('Лектор', 'Практик', 'Лаборант')", name="chk_teacher_assignment_role"),
        UniqueConstraint(
            "teacher_id",
            "group_id",
            "semester_id",
            "study_plan_id",
            "role",
            name="uq_teacher_assignment",
        ),
    )

    teacher = relationship("Teacher", foreign_keys=[teacher_id])
    group = relationship("StudyGroup", foreign_keys=[group_id])
    semester = relationship("Semester", foreign_keys=[semester_id])
    study_plan = relationship("StudyPlan", foreign_keys=[study_plan_id])


class CurrentGrade(Base):
    __tablename__ = "current_grade"

    id = Column(BigInteger, primary_key=True)
    student_id = Column(BigInteger, ForeignKey("student.student_id"), nullable=False)
    study_plan_id = Column(BigInteger, ForeignKey("study_plan.id"), nullable=False)
    teacher_id = Column(BigInteger, ForeignKey("teacher.teacher_id"), nullable=True)
    work_type = Column(String(255), nullable=False)
    points = Column(Numeric(5, 2), nullable=False)
    max_points = Column(Numeric(5, 2), nullable=False)
    obtained_date = Column(Date, nullable=False)

    __table_args__ = (
        CheckConstraint("points >= 0", name="chk_current_grade_points"),
        CheckConstraint("points <= max_points", name="chk_current_grade_max_points"),
        Index("idx_current_grade_student_plan", "student_id", "study_plan_id"),
    )

    student = relationship("Student", foreign_keys=[student_id])
    study_plan = relationship("StudyPlan", foreign_keys=[study_plan_id])
    teacher = relationship("Teacher", foreign_keys=[teacher_id])


class FinalGrade(Base):
    __tablename__ = "final_grade"

    id = Column(BigInteger, primary_key=True)
    student_id = Column(BigInteger, ForeignKey("student.student_id"), nullable=False)
    study_plan_id = Column(BigInteger, ForeignKey("study_plan.id"), nullable=False)
    total_points = Column(Numeric(5, 2), nullable=True)
    result = Column(String(255), nullable=False)
    grade = Column(SmallInteger, nullable=True)
    graded_date = Column(Date, nullable=False)

    __table_args__ = (
        CheckConstraint("result IN ('Зачет', 'Незачет', 'Не допущен')", name="chk_final_grade_result"),
        CheckConstraint("grade IS NULL OR grade IN (2, 3, 4, 5)", name="chk_final_grade_grade"),
        UniqueConstraint("student_id", "study_plan_id", name="uq_final_grade"),
    )

    student = relationship("Student", foreign_keys=[student_id])
    study_plan = relationship("StudyPlan", foreign_keys=[study_plan_id])


class Debt(Base):
    __tablename__ = "debt"

    id = Column(BigInteger, primary_key=True)
    student_id = Column(BigInteger, ForeignKey("student.student_id"), nullable=False)
    study_plan_id = Column(BigInteger, ForeignKey("study_plan.id"), nullable=False)
    semester_id = Column(BigInteger, ForeignKey("semester.id"), nullable=False)
    status = Column(String(255), nullable=False)
    obtained_date = Column(Date, nullable=False)
    planned_conversion_date = Column(Date, nullable=False)
    actual_conversion_date = Column(Date, nullable=True)
    closed_date = Column(Date, nullable=True)

    __table_args__ = (
        CheckConstraint("status IN ('Семестровый', 'Годовой', 'Закрыт')", name="chk_debt_status"),
        # partial unique: active debts only
        Index(
            "uq_debt_active",
            "student_id",
            "study_plan_id",
            unique=True,
            postgresql_where=status != "Закрыт",
        ),
    )

    student = relationship("Student", foreign_keys=[student_id])
    study_plan = relationship("StudyPlan", foreign_keys=[study_plan_id])
    semester = relationship("Semester", foreign_keys=[semester_id])


class Retake(Base):
    __tablename__ = "retake"

    id = Column(BigInteger, primary_key=True)
    debt_id = Column(BigInteger, ForeignKey("debt.id"), nullable=False)
    attempt_number = Column(SmallInteger, nullable=False)
    teacher_id = Column(BigInteger, ForeignKey("teacher.teacher_id"), nullable=True)
    commission = Column(Boolean, nullable=False, server_default="false")
    date = Column(Date, nullable=False)
    points = Column(Numeric(5, 2), nullable=True)
    result = Column(String(255), nullable=False)

    __table_args__ = (
        CheckConstraint("attempt_number >= 1", name="chk_retake_attempt_number"),
        CheckConstraint("result IN ('Зачет', 'Незачет', 'Не явился')", name="chk_retake_result"),
        UniqueConstraint("debt_id", "attempt_number", name="uq_retake"),
    )

    debt = relationship("Debt", foreign_keys=[debt_id])
    teacher = relationship("Teacher", foreign_keys=[teacher_id])


class Classroom(Base):
    __tablename__ = "classroom"

    id = Column(BigInteger, primary_key=True)
    building = Column(String(255), nullable=False)
    number = Column(String(255), nullable=False)
    capacity = Column(SmallInteger, nullable=False)

    __table_args__ = (
        CheckConstraint("capacity > 0", name="chk_classroom_capacity"),
        UniqueConstraint("building", "number", name="uq_classroom"),
    )


class ClassSession(Base):
    __tablename__ = "class_session"

    id = Column(BigInteger, primary_key=True)
    teacher_id = Column(BigInteger, ForeignKey("teacher.teacher_id"), nullable=False)
    classroom_id = Column(BigInteger, ForeignKey("classroom.id"), nullable=True)
    subject_id = Column(BigInteger, ForeignKey("subject.id"), nullable=False)
    semester_id = Column(BigInteger, ForeignKey("semester.id"), nullable=False)
    start_at = Column(DateTime(timezone=True), nullable=False)
    end_at = Column(DateTime(timezone=True), nullable=False)
    status = Column(String(255), nullable=False, server_default="Стандартное")
    class_type = Column(String(255), nullable=False)
    original_class_id = Column(BigInteger, ForeignKey("class_session.id"), nullable=True)

    __table_args__ = (
        CheckConstraint("end_at > start_at", name="chk_class_session_times"),
        CheckConstraint("status IN ('Стандартное', 'Перенесенное', 'Отмененное')", name="chk_class_session_status"),
        CheckConstraint("class_type IN ('Лекция', 'Практика', 'Лабораторная')", name="chk_class_session_type"),
    )

    teacher = relationship("Teacher", foreign_keys=[teacher_id])
    classroom = relationship("Classroom", foreign_keys=[classroom_id])
    subject = relationship("Subject", foreign_keys=[subject_id])
    semester = relationship("Semester", foreign_keys=[semester_id])
    original_class = relationship("ClassSession", foreign_keys=[original_class_id])


class ClassGroup(Base):
    __tablename__ = "class_group"

    class_id = Column(
        BigInteger,
        ForeignKey("class_session.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False,
    )
    group_id = Column(
        BigInteger,
        ForeignKey("study_group.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False,
    )

    class_session = relationship("ClassSession", foreign_keys=[class_id])
    study_group = relationship("StudyGroup", foreign_keys=[group_id])


class RequestType(Base):
    __tablename__ = "request_type"

    id = Column(BigInteger, primary_key=True)
    name = Column(String(255), nullable=False)

    __table_args__ = (UniqueConstraint("name", name="uq_request_type_name"),)


class Request(Base):
    __tablename__ = "request"

    id = Column(BigInteger, primary_key=True)
    student_id = Column(BigInteger, ForeignKey("student.student_id"), nullable=False)
    request_type_id = Column(BigInteger, ForeignKey("request_type.id"), nullable=False)
    submitted_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    status = Column(String(255), nullable=False)
    student_comment = Column(Text, nullable=True)
    student_file = Column(String(255), nullable=True)

    __table_args__ = (
        CheckConstraint("status IN ('Принята в работу', 'В работе', 'Выполнено', 'Отклонено')", name="chk_request_status"),
    )

    student = relationship("Student", foreign_keys=[student_id])
    request_type = relationship("RequestType", foreign_keys=[request_type_id])


class RequestHistory(Base):
    __tablename__ = "request_history"

    id = Column(BigInteger, primary_key=True)
    request_id = Column(BigInteger, ForeignKey("request.id", ondelete="CASCADE"), nullable=False)
    employee_id = Column(BigInteger, ForeignKey("employee.id"), nullable=True)
    status = Column(String(255), nullable=False)
    occurred_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    employee_comment = Column(Text, nullable=True)

    __table_args__ = (
        CheckConstraint("status IN ('Принята в работу', 'В работе', 'Выполнено', 'Отклонено')", name="chk_request_history_status"),
        Index("idx_request_history_request_time", "request_id", "occurred_at"),
    )

    request = relationship("Request", foreign_keys=[request_id])
    employee = relationship("Employee", foreign_keys=[employee_id])


class Announcement(Base):
    __tablename__ = "announcement"

    id = Column(BigInteger, primary_key=True)
    title = Column(String(255), nullable=False)
    body = Column(Text, nullable=False)
    recipient = Column(String(255), nullable=False)
    faculty_id = Column(BigInteger, ForeignKey("faculty.id"), nullable=True)
    direction_id = Column(BigInteger, ForeignKey("direction.id"), nullable=True)
    group_id = Column(BigInteger, ForeignKey("study_group.id"), nullable=True)
    author_id = Column(BigInteger, ForeignKey("employee.id"), nullable=True)
    published_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    valid_until = Column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        CheckConstraint(
            "recipient IN ('Факультет', 'Направление', 'Группа', 'Все')",
            name="chk_announcement_recipient_type",
        ),
        CheckConstraint(
            "(recipient = 'Все' AND faculty_id IS NULL AND direction_id IS NULL AND group_id IS NULL) "
            "OR (recipient <> 'Все' AND "
            "(CASE WHEN faculty_id IS NOT NULL THEN 1 ELSE 0 END) + "
            "(CASE WHEN direction_id IS NOT NULL THEN 1 ELSE 0 END) + "
            "(CASE WHEN group_id IS NOT NULL THEN 1 ELSE 0 END) = 1)",
            name="chk_announcement_recipient_target",
        ),
    )

    faculty = relationship("Faculty", foreign_keys=[faculty_id])
    direction = relationship("Direction", foreign_keys=[direction_id])
    group = relationship("StudyGroup", foreign_keys=[group_id])
    author = relationship("Employee", foreign_keys=[author_id])


class NotificationType(Base):
    __tablename__ = "notification_type"

    id = Column(BigInteger, primary_key=True)
    name = Column(String(255), nullable=False)

    __table_args__ = (UniqueConstraint("name", name="uq_notification_type_name"),)


class Notification(Base):
    __tablename__ = "notification"

    id = Column(BigInteger, primary_key=True)
    student_id = Column(BigInteger, ForeignKey("student.student_id"), nullable=False)
    notification_type_id = Column(BigInteger, ForeignKey("notification_type.id"), nullable=False)
    announcement_id = Column(BigInteger, ForeignKey("announcement.id"), nullable=True)
    request_id = Column(BigInteger, ForeignKey("request.id"), nullable=True)
    debt_id = Column(BigInteger, ForeignKey("debt.id"), nullable=True)
    text = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    read_at = Column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        Index("idx_notification_student_read_created", "student_id", "read_at", "created_at"),
    )

    student = relationship("Student", foreign_keys=[student_id])
    notification_type = relationship("NotificationType", foreign_keys=[notification_type_id])
    announcement = relationship("Announcement", foreign_keys=[announcement_id])
    request = relationship("Request", foreign_keys=[request_id])
    debt = relationship("Debt", foreign_keys=[debt_id])


# --------------------------------------------------------------------------- #
#  Auth subsystem (migration 6d1f9a2b7c31)                                    #
# --------------------------------------------------------------------------- #
class Role(Base):
    __tablename__ = "role"

    id = Column(BigInteger, primary_key=True)
    name = Column(String(50), nullable=False, unique=True)

    __table_args__ = (
        CheckConstraint("name IN ('student', 'teacher', 'admin')", name="chk_role_name"),
    )


class UserRole(Base):
    __tablename__ = "user_role"

    id = Column(BigInteger, primary_key=True)
    login_id = Column(
        BigInteger,
        ForeignKey("login_data.login_id", ondelete="CASCADE"),
        nullable=False,
    )
    role_id = Column(Integer, ForeignKey("role.id", ondelete="CASCADE"), nullable=False)
    is_active = Column(Boolean, nullable=False, server_default="true")
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    __table_args__ = (UniqueConstraint("login_id", "role_id", name="uq_user_role"),)

    login_data = relationship("LoginData", foreign_keys=[login_id])
    role = relationship("Role", foreign_keys=[role_id])


class RoleProfile(Base):
    __tablename__ = "role_profile"

    id = Column(BigInteger, primary_key=True)
    login_id = Column(
        BigInteger,
        ForeignKey("login_data.login_id", ondelete="CASCADE"),
        nullable=False,
    )
    role_id = Column(Integer, ForeignKey("role.id", ondelete="CASCADE"), nullable=False)
    data = Column(JSONB, nullable=False, server_default="{}")
    updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    __table_args__ = (UniqueConstraint("login_id", "role_id", name="uq_role_profile"),)

    login_data = relationship("LoginData", foreign_keys=[login_id])
    role = relationship("Role", foreign_keys=[role_id])


class RevokedToken(Base):
    __tablename__ = "revoked_token"

    id = Column(BigInteger, primary_key=True)
    token_hash = Column(String(255), nullable=False, unique=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
