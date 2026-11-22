from datetime import date, timedelta
from typing import List, Literal, Sequence, Tuple

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from backend.app import models, oauth2, schemas
from backend.app.database import get_db

router = APIRouter(prefix="/schedule", tags=["Schedule"])


def _teacher_short_name(teacher: models.Teacher) -> str:
    initials = f"{teacher.first_name[0]}."
    if teacher.middle_name:
        initials += f"{teacher.middle_name[0]}."
    return f"{teacher.last_name} {initials}"


def _week_info(
    week_start: date, semesters: Sequence[models.Semester]
) -> Tuple[int, Literal["odd", "even"]]:
    week_end = week_start + timedelta(days=6)
    current = next(
        (
            s
            for s in sorted(semesters, key=lambda s: s.start_date, reverse=True)
            if s.start_date <= week_end and s.end_date >= week_start
        ),
        None,
    )
    reference = current
    if reference is None and semesters:
        reference = min(semesters, key=lambda s: abs((s.start_date - week_start).days))

    if reference is None:
        raw_number = week_start.isocalendar().week
    else:
        first_monday = reference.start_date - timedelta(
            days=reference.start_date.weekday()
        )
        raw_number = (week_start - first_monday).days // 7 + 1

    parity = "odd" if raw_number % 2 == 1 else "even"
    return (raw_number if current is not None else 0), parity


@router.get("", response_model=schemas.ScheduleOut)
def get_schedule(
    week_start: date = Query(
        ..., alias="weekStart", description="Понедельник нужной недели"
    ),
    current_student: models.Student = Depends(oauth2.get_current_user),
    db: Session = Depends(get_db),
):
    if week_start.weekday() != 0:
        raise HTTPException(status_code=400, detail="weekStart must be a Monday")

    week_end = week_start + timedelta(days=6)

    group_id = db.scalar(
        select(models.students_groups.c.group_id).where(
            models.students_groups.c.student_id == current_student.id
        )
    )

    lessons: List[models.ScheduleLesson] = []
    if group_id is not None:
        lessons = list(
            db.scalars(
                select(models.ScheduleLesson)
                .options(
                    joinedload(models.ScheduleLesson.predmet),
                    joinedload(models.ScheduleLesson.teacher),
                )
                .where(
                    models.ScheduleLesson.group_id == group_id,
                    models.ScheduleLesson.date >= week_start,
                    models.ScheduleLesson.date <= week_end,
                )
                .order_by(models.ScheduleLesson.date, models.ScheduleLesson.start_time)
            )
        )

    week_number, parity = _week_info(
        week_start, db.scalars(select(models.Semester)).all()
    )

    return schemas.ScheduleOut(
        weekStart=week_start,
        weekNumber=week_number,
        parity=parity,
        lessons=[
            schemas.ScheduleLessonOut(
                id=str(lesson.id),
                date=lesson.date,
                startTime=lesson.start_time.strftime("%H:%M"),
                endTime=lesson.end_time.strftime("%H:%M"),
                subject=lesson.predmet.name,
                kind=lesson.kind.value,
                teacher=_teacher_short_name(lesson.teacher),
                room=lesson.room,
                building=lesson.building,
                isCancelled=lesson.is_cancelled,
            )
            for lesson in lessons
        ],
    )
