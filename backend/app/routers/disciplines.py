from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal
from typing import Dict, List, Literal, Optional, Sequence, Tuple

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from backend.app import models, oauth2, schemas
from backend.app.database import get_db

router = APIRouter(prefix="/disciplines", tags=["Disciplines"])

NOT_FOUND = {"message": "Дисциплина не найдена"}

SCORE_LABELS: Dict[models.ScoreKey, str] = {
    models.ScoreKey.current: "Текущий контроль",
    models.ScoreKey.attendance: "Посещения",
    models.ScoreKey.semester: "Семестровый контроль",
    models.ScoreKey.labor: "Трудовая деятельность",
    models.ScoreKey.achievements: "Достижения",
    models.ScoreKey.additional: "Дополнительные",
}

CENT = Decimal("0.01")


def _round(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def _lesson_status(
    lesson: models.DisciplineLesson,
    marks: Dict[int, models.AttendanceStatus],
    now: datetime,
) -> str:
    mark = marks.get(lesson.id)
    if mark is not None:
        return mark.value
    return "upcoming" if lesson.date > now else "unmarked"


def _build_disciplines(
    db: Session, student_id: int, group_predmets: Sequence[models.GroupPredmet]
) -> List[schemas.DisciplineDetailOut]:
    if not group_predmets:
        return []
    gp_ids = [gp.id for gp in group_predmets]
    now = datetime.now()

    lessons_by_gp: Dict[int, List[models.DisciplineLesson]] = {
        gp_id: [] for gp_id in gp_ids
    }
    for lesson in db.scalars(
        select(models.DisciplineLesson)
        .where(models.DisciplineLesson.group_predmet_id.in_(gp_ids))
        .order_by(models.DisciplineLesson.date)
    ):
        lessons_by_gp[lesson.group_predmet_id].append(lesson)

    marks: Dict[int, models.AttendanceStatus] = dict(
        db.execute(
            select(models.LessonAttendance.lesson_id, models.LessonAttendance.status)
            .join(
                models.DisciplineLesson,
                models.DisciplineLesson.id == models.LessonAttendance.lesson_id,
            )
            .where(
                models.LessonAttendance.student_id == student_id,
                models.DisciplineLesson.group_predmet_id.in_(gp_ids),
            )
        ).all()
    )

    own_scores: Dict[Tuple[int, models.ScoreKey], Decimal] = {
        (sp.group_predmet_id, sp.key): sp.score
        for sp in db.scalars(
            select(models.ScorePart).where(
                models.ScorePart.student_id == student_id,
                models.ScorePart.group_predmet_id.in_(gp_ids),
            )
        )
    }

    max_by_part: Dict[Tuple[int, models.ScoreKey], int] = {
        (gp_id, key): max_
        for gp_id, key, max_ in db.execute(
            select(
                models.ScorePart.group_predmet_id,
                models.ScorePart.key,
                func.max(models.ScorePart.max),
            )
            .where(models.ScorePart.group_predmet_id.in_(gp_ids))
            .group_by(models.ScorePart.group_predmet_id, models.ScorePart.key)
        ).all()
    }

    result: List[schemas.DisciplineDetailOut] = []
    for gp in group_predmets:
        lessons = lessons_by_gp[gp.id]
        lesson_items = [
            schemas.LessonOut(
                id=str(lesson.id),
                date=lesson.date,
                kind=lesson.kind.value,
                status=_lesson_status(lesson, marks, now),
            )
            for lesson in lessons
        ]
        attended = sum(1 for item in lesson_items if item.status == "attended")
        remaining = sum(1 for item in lesson_items if item.status == "upcoming")
        total = len(lessons)

        attendance_max = max_by_part.get((gp.id, models.ScoreKey.attendance), 0)
        points_per_visit = Decimal(attendance_max) / total if total else Decimal(0)

        parts: List[schemas.ScorePartOut] = []
        for key, label in SCORE_LABELS.items():
            known = (gp.id, key) in max_by_part
            if key is not models.ScoreKey.attendance and not known:
                continue
            if key is models.ScoreKey.attendance:
                score = Decimal(attended) * points_per_visit
            else:
                score = Decimal(own_scores.get((gp.id, key), 0))
            parts.append(
                schemas.ScorePartOut(
                    key=key.value,
                    label=label,
                    score=float(_round(score)),
                    max=max_by_part.get((gp.id, key), 0),
                )
            )

        total_score = _round(sum((Decimal(str(p.score)) for p in parts), Decimal(0)))

        result.append(
            schemas.DisciplineDetailOut(
                id=str(gp.id),
                name=gp.predmet.name,
                type=gp.type.value,
                score=float(total_score),
                maxScore=gp.max_score,
                passScore=gp.pass_score,
                pointsPerVisit=float(_round(points_per_visit)),
                remainingVisits=remaining,
                scoreParts=parts,
                lessons=lesson_items,
            )
        )
    return result


def _student_group_id(db: Session, student: models.Student) -> Optional[int]:
    return db.scalar(
        select(models.students_groups.c.group_id).where(
            models.students_groups.c.student_id == student.id
        )
    )


@router.get("", response_model=List[schemas.DisciplineOut])
def get_disciplines(
    current_student: models.Student = Depends(oauth2.get_current_user),
    db: Session = Depends(get_db),
):
    group_id = _student_group_id(db, current_student)
    if group_id is None:
        return []

    today = date.today()
    semester = db.scalar(
        select(models.Semester)
        .where(models.Semester.start_date <= today, models.Semester.end_date >= today)
        .order_by(models.Semester.start_date.desc())
    )
    if semester is None:
        return []

    group_predmets = db.scalars(
        select(models.GroupPredmet)
        .options(joinedload(models.GroupPredmet.predmet))
        .where(
            models.GroupPredmet.group_id == group_id,
            models.GroupPredmet.semester_id == semester.id,
        )
        .order_by(models.GroupPredmet.id)
    ).all()

    details = _build_disciplines(db, current_student.id, group_predmets)
    return [
        schemas.DisciplineOut(**d.model_dump(exclude={"scoreParts", "lessons"}))
        for d in details
    ]


@router.get("/{discipline_id}", response_model=schemas.DisciplineDetailOut)
def get_discipline(
    discipline_id: str,
    current_student: models.Student = Depends(oauth2.get_current_user),
    db: Session = Depends(get_db),
):
    try:
        gp_id = int(discipline_id)
    except ValueError:
        return JSONResponse(status_code=404, content=NOT_FOUND)

    group_id = _student_group_id(db, current_student)
    if group_id is None:
        return JSONResponse(status_code=404, content=NOT_FOUND)

    group_predmet = db.scalar(
        select(models.GroupPredmet)
        .options(joinedload(models.GroupPredmet.predmet))
        .where(
            models.GroupPredmet.id == gp_id, models.GroupPredmet.group_id == group_id
        )
    )
    if group_predmet is None:
        return JSONResponse(status_code=404, content=NOT_FOUND)

    return _build_disciplines(db, current_student.id, [group_predmet])[0]
