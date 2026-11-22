from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app import models, oauth2, schemas
from backend.app.database import get_db

router = APIRouter(prefix="/academic-debts", tags=["Долги"])


@router.get("", response_model=List[schemas.AcademicDebtsOut])
def check_own_debts(
    current_user: models.Student = Depends(oauth2.get_current_user),
    db: Session = Depends(get_db),
):
    all_debts = db.execute(
        select(
            models.AcademZadolhenost.id,
            models.Predmet.name,
            models.AcademZadolhenost.srok_sdaci,
        )
        .join(
            models.Predmet,
            models.Predmet.id == models.AcademZadolhenost.predmet_id,
        )
        .where(
            models.AcademZadolhenost.user_id == current_user.id,
            models.AcademZadolhenost.closed_at.is_(None),
        )
    ).all()
    return [
        {
            "id": debt.id,
            "subject": debt.name,
            "deadline": debt.srok_sdaci.isoformat(),
        }
        for debt in all_debts
    ]
