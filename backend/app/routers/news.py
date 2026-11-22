from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app import models, oauth2, schemas
from backend.app.database import get_db

router = APIRouter(prefix="/news", tags=["Новости"])


@router.get("", response_model=List[schemas.NewsOut])
def check_news(
    current_user: models.Student = Depends(oauth2.get_current_user),
    db: Session = Depends(get_db),
):
    news_list = db.scalars(select(models.News)).all()
    return [
        {
            "id": news.id,
            "title": news.name,
            "text": news.description,
            "date": news.created_at,
        }
        for news in news_list
    ]
