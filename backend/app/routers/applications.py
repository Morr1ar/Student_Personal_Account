import secrets
from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from backend.app import models, oauth2, schemas
from backend.app.database import get_db

router = APIRouter(prefix="/applications", tags=["Applications"])
MAX_NUMBER_ATTEMPTS = 5

STATUS_MAP = {
    models.ZayavleniyaStatus.new: "new",
    models.ZayavleniyaStatus.done: "done",
    models.ZayavleniyaStatus.rejected: "rejected",
    models.ZayavleniyaStatus.archive: "archive",
}


def _generate_number() -> str:
    return str(secrets.randbelow(90_000_000) + 10_000_000)


def _to_out(application: models.Zayavlenie) -> schemas.ApplicationOut:
    return schemas.ApplicationOut(
        id=str(application.id),
        number=application.number,
        createdAt=application.created_at,
        updatedAt=application.latest_update,
        type=application.type.name,
        status=STATUS_MAP[application.status],
        response=application.answer or "",
    )


@router.get("", response_model=List[schemas.ApplicationOut])
def get_applications(
    current_student: models.Student = Depends(oauth2.get_current_user),
    db: Session = Depends(get_db),
):
    applications = db.scalars(
        select(models.Zayavlenie)
        .options(joinedload(models.Zayavlenie.type))
        .where(models.Zayavlenie.user_id == current_student.id)
        .order_by(models.Zayavlenie.created_at.desc(), models.Zayavlenie.id.desc())
    ).all()

    return [_to_out(application) for application in applications]


@router.get("/types")
def application_all_types(
    current_user: models.Student = Depends(oauth2.get_current_user),
    db: Session = Depends(get_db),
):
    return db.scalars(
        select(models.ZayavleniyaType.name).where(
            models.ZayavleniyaType.is_active.is_(True)
        )
    ).all()


@router.post("", response_model=schemas.ApplicationOut, status_code=201)
def create_application(
    payload: schemas.ApplicationCreate,
    current_student: models.Student = Depends(oauth2.get_current_user),
    db: Session = Depends(get_db),
):
    application_type = db.scalar(
        select(models.ZayavleniyaType).where(
            models.ZayavleniyaType.name == payload.type,
            models.ZayavleniyaType.is_active.is_(True),
        )
    )
    if application_type is None:
        return JSONResponse(
            status_code=400, content={"message": "Такого типа заявления нет"}
        )

    student_id = current_student.id
    type_id = application_type.id
    now = datetime.now().replace(microsecond=0)

    for _ in range(MAX_NUMBER_ATTEMPTS):
        application = models.Zayavlenie(
            number=_generate_number(),
            user_id=student_id,
            zayavleniya_type_id=type_id,
            created_at=now,
            latest_update=now,
            status=models.ZayavleniyaStatus.new,
            answer="",
        )
        db.add(application)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            continue
        db.refresh(application)
        return _to_out(application)

    raise HTTPException(
        status_code=500, detail="Не удалось сгенерировать номер заявления"
    )
