from fastapi import APIRouter, Depends, HTTPException
from fastapi.security.oauth2 import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.status import HTTP_403_FORBIDDEN

from backend.app import models, oauth2, utils
from backend.app.database import get_db

router = APIRouter(prefix="/auth", tags=["Login"])


@router.post("/login")
def login_post(
    user_credentials: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    student = db.scalar(
        select(models.Student).where(models.Student.login == user_credentials.username)
    )

    if not student:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN, detail="Email or Password is wrong"
        )
    if not utils.verify(user_credentials.password, student.password_hashed):
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN, detail="Email or Password is wrong"
        )
    # create token
    # return token

    access_token = oauth2.create_access_token(data={"student_id": student.id})
    return {"access_token": access_token, "token_type": "bearer"}
