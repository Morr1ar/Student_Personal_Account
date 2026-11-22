"""SQLAlchemy 2.0 модели. Соответствуют миграциям 9391b464bf67 (схема) и далее."""

import datetime as dt
import enum
from decimal import Decimal
from typing import List, Optional

import sqlalchemy as sa
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Table,
    Text,
    Time,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


# ======================= ENUM =======================
def pg_enum(cls: type[enum.Enum], name: str) -> sa.Enum:
    """В БД хранятся значения (value) членов enum, имена типов — как в миграции."""
    return sa.Enum(cls, name=name, values_callable=lambda e: [m.value for m in e])


class Sex(str, enum.Enum):
    male = "male"
    female = "female"


class LearningType(str, enum.Enum):
    budget = "budget"
    target = "target"
    paid = "paid"


class StudentStatus(str, enum.Enum):
    active = "active"
    expelled = "expelled"
    graduate = "graduate"
    academic_leave = "academic_leave"


class FormObucheniya(str, enum.Enum):
    full_time = "full_time"
    part_time = "part_time"
    extramural = "extramural"


class LessonKind(str, enum.Enum):
    lecture = "lecture"
    practice = "practice"
    lab = "lab"


class GroupPredmetType(str, enum.Enum):
    credit = "credit"
    exam = "exam"


class DisciplineLessonKind(str, enum.Enum):
    lecture = "lecture"
    practice = "practice"


class AttendanceStatus(str, enum.Enum):
    attended = "attended"
    missed = "missed"


class ScoreKey(str, enum.Enum):
    current = "current"
    attendance = "attendance"
    semester = "semester"
    labor = "labor"
    achievements = "achievements"
    additional = "additional"


class UvedomlenieType(str, enum.Enum):
    news = "news"
    deadline = "deadline"
    schedule_change = "schedule_change"
    request_status = "request_status"
    system = "system"


class UvedomleniePriority(str, enum.Enum):
    low = "low"
    normal = "normal"
    high = "high"


class ZayavleniyaStatus(str, enum.Enum):
    new = "new"
    done = "done"
    rejected = "rejected"
    archive = "archive"


# ======================= ПОЛЬЗОВАТЕЛИ И ГРУППЫ =======================
# Связь студент <-> группа: один студент — одна группа (UNIQUE(student_id)).
students_groups = Table(
    "students_groups",
    Base.metadata,
    Column(
        "student_id",
        Integer,
        ForeignKey("students.id", ondelete="CASCADE"),
        nullable=False,
    ),
    Column(
        "group_id", Integer, ForeignKey("groups.id", ondelete="CASCADE"), nullable=False
    ),
    sa.PrimaryKeyConstraint("student_id", "group_id", name="pk_students_groups"),
    UniqueConstraint("student_id", name="uq_students_groups_student_id"),
    Index("ix_students_groups_group_id", "group_id"),
)


class Student(Base):
    __tablename__ = "students"
    __table_args__ = (
        UniqueConstraint("login", name="uq_students_login"),
        UniqueConstraint("student_card_number", name="uq_students_student_card_number"),
        CheckConstraint(
            "personal_email <> login", name="ck_students_personal_email_not_login"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    login: Mapped[str] = mapped_column(String(255))
    password_hashed: Mapped[str] = mapped_column(String(255))
    personal_email: Mapped[str] = mapped_column(String(255))
    student_card_number: Mapped[Optional[str]] = mapped_column(String(64))
    phone_number: Mapped[str] = mapped_column(String(32))
    date_of_birth: Mapped[dt.date] = mapped_column(Date)
    sex: Mapped[Sex] = mapped_column(pg_enum(Sex, "sex_enum"))
    learning_type: Mapped[LearningType] = mapped_column(
        pg_enum(LearningType, "learning_type_enum")
    )
    first_name: Mapped[str] = mapped_column(String(100))
    middle_name: Mapped[Optional[str]] = mapped_column(String(100))
    last_name: Mapped[str] = mapped_column(String(100))
    status: Mapped[StudentStatus] = mapped_column(
        pg_enum(StudentStatus, "student_status_enum"),
        server_default=StudentStatus.active.value,
    )
    created_at: Mapped[dt.datetime] = mapped_column(
        DateTime, server_default=sa.func.now()
    )
    updated_at: Mapped[dt.datetime] = mapped_column(
        DateTime, server_default=sa.func.now(), onupdate=sa.func.now()
    )

    group: Mapped[Optional["Group"]] = relationship(
        secondary=students_groups, back_populates="students", uselist=False
    )
    attendance: Mapped[List["LessonAttendance"]] = relationship(
        back_populates="student", cascade="all, delete-orphan", passive_deletes=True
    )
    score_parts: Mapped[List["ScorePart"]] = relationship(
        back_populates="student", cascade="all, delete-orphan", passive_deletes=True
    )
    debts: Mapped[List["AcademZadolhenost"]] = relationship(
        back_populates="student", cascade="all, delete-orphan", passive_deletes=True
    )
    notifications: Mapped[List["StudentUvedomlenie"]] = relationship(
        back_populates="student", cascade="all, delete-orphan", passive_deletes=True
    )
    zayavleniya: Mapped[List["Zayavlenie"]] = relationship(
        back_populates="student", cascade="all, delete-orphan", passive_deletes=True
    )

    @property
    def full_name(self) -> str:
        parts = [self.last_name, self.first_name, self.middle_name]
        return " ".join(p for p in parts if p)


class Group(Base):
    __tablename__ = "groups"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(64))  # 'ИКБО-11-24'
    course: Mapped[int] = mapped_column(Integer)
    form_podrazd: Mapped[str] = mapped_column(String(255))  # институт/факультет
    vip_podrazd: Mapped[str] = mapped_column(String(255))  # кафедра
    napravlenie_podgotovki: Mapped[str] = mapped_column(String(255))  # направление
    form_obucheniya: Mapped[FormObucheniya] = mapped_column(
        pg_enum(FormObucheniya, "form_obucheniya_enum")
    )

    students: Mapped[List[Student]] = relationship(
        secondary=students_groups, back_populates="group"
    )
    schedule_lessons: Mapped[List["ScheduleLesson"]] = relationship(
        back_populates="group"
    )
    group_predmets: Mapped[List["GroupPredmet"]] = relationship(back_populates="group")


# ======================= РАСПИСАНИЕ =======================
class Semester(Base):
    __tablename__ = "semesters"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255))
    start_date: Mapped[dt.date] = mapped_column(Date)
    end_date: Mapped[dt.date] = mapped_column(Date)


class Teacher(Base):
    __tablename__ = "teachers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    first_name: Mapped[str] = mapped_column(String(100))
    middle_name: Mapped[Optional[str]] = mapped_column(String(100))
    last_name: Mapped[str] = mapped_column(String(100))

    schedule_lessons: Mapped[List["ScheduleLesson"]] = relationship(
        back_populates="teacher"
    )


class Predmet(Base):
    __tablename__ = "predmet"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255))


class ScheduleLesson(Base):
    __tablename__ = "schedule_lessons"
    __table_args__ = (
        Index("ix_schedule_lessons_group_date", "group_id", "date"),
        Index("ix_schedule_lessons_teacher_id", "teacher_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    group_id: Mapped[int] = mapped_column(ForeignKey("groups.id"))
    predmet_id: Mapped[int] = mapped_column(ForeignKey("predmet.id"))
    teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"))
    date: Mapped[dt.date] = mapped_column(Date)
    start_time: Mapped[dt.time] = mapped_column(Time)
    end_time: Mapped[dt.time] = mapped_column(Time)
    kind: Mapped[LessonKind] = mapped_column(pg_enum(LessonKind, "lesson_kind_enum"))
    room: Mapped[str] = mapped_column(String(64))
    building: Mapped[str] = mapped_column(String(64))
    is_cancelled: Mapped[bool] = mapped_column(Boolean, server_default=sa.false())

    group: Mapped[Group] = relationship(back_populates="schedule_lessons")
    predmet: Mapped[Predmet] = relationship()
    teacher: Mapped[Teacher] = relationship(back_populates="schedule_lessons")


# ======================= ДИСЦИПЛИНЫ И УСПЕВАЕМОСТЬ =======================
class GroupPredmet(Base):
    __tablename__ = "group_predmet"
    __table_args__ = (
        UniqueConstraint(
            "group_id",
            "predmet_id",
            "semester_id",
            name="uq_group_predmet_group_predmet_semester",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    group_id: Mapped[int] = mapped_column(ForeignKey("groups.id"))
    predmet_id: Mapped[int] = mapped_column(ForeignKey("predmet.id"))
    semester_id: Mapped[int] = mapped_column(ForeignKey("semesters.id"))
    type: Mapped[GroupPredmetType] = mapped_column(
        pg_enum(GroupPredmetType, "group_predmet_type_enum")
    )
    max_score: Mapped[int] = mapped_column(Integer, server_default="130")
    pass_score: Mapped[int] = mapped_column(Integer, server_default="40")
    # points_per_visit не хранится — считается на лету

    group: Mapped[Group] = relationship(back_populates="group_predmets")
    predmet: Mapped[Predmet] = relationship()
    semester: Mapped[Semester] = relationship()
    lessons: Mapped[List["DisciplineLesson"]] = relationship(
        back_populates="group_predmet",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    score_parts: Mapped[List["ScorePart"]] = relationship(
        back_populates="group_predmet",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class DisciplineLesson(Base):
    __tablename__ = "discipline_lessons"
    __table_args__ = (
        Index("ix_discipline_lessons_group_predmet_id", "group_predmet_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    group_predmet_id: Mapped[int] = mapped_column(
        ForeignKey("group_predmet.id", ondelete="CASCADE")
    )
    date: Mapped[dt.datetime] = mapped_column(DateTime)
    kind: Mapped[DisciplineLessonKind] = mapped_column(
        pg_enum(DisciplineLessonKind, "discipline_lesson_kind_enum")
    )

    group_predmet: Mapped[GroupPredmet] = relationship(back_populates="lessons")
    attendance: Mapped[List["LessonAttendance"]] = relationship(
        back_populates="lesson", cascade="all, delete-orphan", passive_deletes=True
    )


class LessonAttendance(Base):
    """Если записи нет и дата занятия в будущем — статус upcoming (считается на лету)."""

    __tablename__ = "lesson_attendance"
    __table_args__ = (Index("ix_lesson_attendance_student_id", "student_id"),)

    lesson_id: Mapped[int] = mapped_column(
        ForeignKey("discipline_lessons.id", ondelete="CASCADE"), primary_key=True
    )
    student_id: Mapped[int] = mapped_column(
        ForeignKey("students.id", ondelete="CASCADE"), primary_key=True
    )
    status: Mapped[AttendanceStatus] = mapped_column(
        pg_enum(AttendanceStatus, "attendance_status_enum")
    )

    lesson: Mapped[DisciplineLesson] = relationship(back_populates="attendance")
    student: Mapped[Student] = relationship(back_populates="attendance")


class ScorePart(Base):
    __tablename__ = "score_parts"

    student_id: Mapped[int] = mapped_column(
        ForeignKey("students.id", ondelete="CASCADE"), primary_key=True
    )
    group_predmet_id: Mapped[int] = mapped_column(
        ForeignKey("group_predmet.id", ondelete="CASCADE"), primary_key=True
    )
    key: Mapped[ScoreKey] = mapped_column(
        pg_enum(ScoreKey, "score_part_key_enum"), primary_key=True
    )
    label: Mapped[str] = mapped_column(String(255))
    score: Mapped[Decimal] = mapped_column(Numeric(6, 2), server_default="0")
    max: Mapped[int] = mapped_column(Integer)

    student: Mapped[Student] = relationship(back_populates="score_parts")
    group_predmet: Mapped[GroupPredmet] = relationship(back_populates="score_parts")


class AcademZadolhenost(Base):
    """Академическая задолженность. closed_at IS NULL — долг не закрыт."""

    __tablename__ = "academ_zadolhenosti"
    __table_args__ = (Index("ix_academ_zadolhenosti_user_id", "user_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("students.id", ondelete="CASCADE"))
    predmet_id: Mapped[int] = mapped_column(ForeignKey("predmet.id"))
    srok_sdaci: Mapped[dt.date] = mapped_column(Date)
    semester_id: Mapped[int] = mapped_column(ForeignKey("semesters.id"))
    closed_at: Mapped[Optional[dt.datetime]] = mapped_column(DateTime)

    student: Mapped[Student] = relationship(back_populates="debts")
    predmet: Mapped[Predmet] = relationship()
    semester: Mapped[Semester] = relationship()


# ======================= НОВОСТИ И УВЕДОМЛЕНИЯ =======================
class News(Base):
    __tablename__ = "news"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text)
    created_at: Mapped[dt.datetime] = mapped_column(
        DateTime, server_default=sa.func.now()
    )


class Uvedomlenie(Base):
    __tablename__ = "uvedomlenie"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text)
    created_at: Mapped[dt.datetime] = mapped_column(
        DateTime, server_default=sa.func.now()
    )
    type: Mapped[UvedomlenieType] = mapped_column(
        pg_enum(UvedomlenieType, "uvedomlenie_type_enum")
    )
    priority: Mapped[UvedomleniePriority] = mapped_column(
        pg_enum(UvedomleniePriority, "uvedomlenie_priority_enum"),
        server_default=UvedomleniePriority.normal.value,
    )
    link: Mapped[Optional[str]] = mapped_column(String(512))

    recipients: Mapped[List["StudentUvedomlenie"]] = relationship(
        back_populates="uvedomlenie", cascade="all, delete-orphan", passive_deletes=True
    )


class StudentUvedomlenie(Base):
    __tablename__ = "students_uvedomlenie"
    __table_args__ = (Index("ix_students_uvedomlenie_user_id", "user_id"),)

    uvedomlenie_id: Mapped[int] = mapped_column(
        ForeignKey("uvedomlenie.id", ondelete="CASCADE"), primary_key=True
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("students.id", ondelete="CASCADE"), primary_key=True
    )
    is_read: Mapped[bool] = mapped_column(Boolean, server_default=sa.false())

    uvedomlenie: Mapped[Uvedomlenie] = relationship(back_populates="recipients")
    student: Mapped[Student] = relationship(back_populates="notifications")


# ======================= ЗАЯВЛЕНИЯ =======================
class ZayavleniyaType(Base):
    __tablename__ = "zayavleniya_type"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, server_default=sa.true())


class Zayavlenie(Base):
    __tablename__ = "zayavleniya"
    __table_args__ = (
        UniqueConstraint("number", name="uq_zayavleniya_number"),
        Index("ix_zayavleniya_user_id", "user_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    number: Mapped[str] = mapped_column(String(64))
    user_id: Mapped[int] = mapped_column(ForeignKey("students.id", ondelete="CASCADE"))
    zayavleniya_type_id: Mapped[int] = mapped_column(ForeignKey("zayavleniya_type.id"))
    created_at: Mapped[dt.datetime] = mapped_column(
        DateTime, server_default=sa.func.now()
    )
    # при создании = created_at; меняется только при изменении заявления, не при чтении
    latest_update: Mapped[dt.datetime] = mapped_column(
        DateTime, server_default=sa.func.now(), onupdate=sa.func.now()
    )
    status: Mapped[ZayavleniyaStatus] = mapped_column(
        pg_enum(ZayavleniyaStatus, "zayavleniya_status_enum"),
        server_default=ZayavleniyaStatus.new.value,
    )
    answer: Mapped[str] = mapped_column(Text, server_default="")

    student: Mapped[Student] = relationship(back_populates="zayavleniya")
    type: Mapped[ZayavleniyaType] = relationship()
