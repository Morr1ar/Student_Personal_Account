from typing import List

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from backend.app import models, oauth2, schemas
from backend.app.database import get_db

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("", response_model=List[schemas.NotificationOut])
def get_notifications(
    current_student: models.Student = Depends(oauth2.get_current_user),
    db: Session = Depends(get_db),
):
    rows = db.execute(
        select(models.Uvedomlenie, models.StudentUvedomlenie.is_read)
        .join(
            models.StudentUvedomlenie,
            models.StudentUvedomlenie.uvedomlenie_id == models.Uvedomlenie.id,
        )
        .where(models.StudentUvedomlenie.user_id == current_student.id)
        .order_by(models.Uvedomlenie.created_at.desc(), models.Uvedomlenie.id.desc())
    ).all()

    return [
        schemas.NotificationOut(
            id=str(uved.id),
            title=uved.name,
            message=uved.description,
            createdAt=uved.created_at,
            read=is_read,
        )
        for uved, is_read in rows
    ]


@router.post("/read-all", status_code=204)
def read_all_notifications(
    current_student: models.Student = Depends(oauth2.get_current_user),
    db: Session = Depends(get_db),
):
    db.execute(
        update(models.StudentUvedomlenie)
        .where(
            models.StudentUvedomlenie.user_id == current_student.id,
            models.StudentUvedomlenie.is_read.is_(False),
        )
        .values(is_read=True)
    )
    db.commit()
    return Response(status_code=204)


@router.post("/{notification_id}/read", status_code=204)
def read_notification(
    notification_id: str,
    current_student: models.Student = Depends(oauth2.get_current_user),
    db: Session = Depends(get_db),
):
    not_found = HTTPException(status_code=404, detail="Уведомление не найдено")
    try:
        uved_id = int(notification_id)
    except ValueError:
        raise not_found

    link = db.scalar(
        select(models.StudentUvedomlenie).where(
            models.StudentUvedomlenie.uvedomlenie_id == uved_id,
            models.StudentUvedomlenie.user_id == current_student.id,
        )
    )
    if link is None:
        raise not_found

    if not link.is_read:
        link.is_read = True
        db.commit()
    return Response(status_code=204)
