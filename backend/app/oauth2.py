import datetime
from dataclasses import dataclass
from os import getenv

import jwt
from backend.app import database, models, schemas
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.status import HTTP_401_UNAUTHORIZED

SECRET_KEY = getenv("secret_key_oauth")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 120

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/login")


@dataclass
class Identity:
    # active (login_id, role_id) pair resolved from the auth tables
    login_id: int
    role_id: int
    role_name: str


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.datetime.utcnow() + datetime.timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )
    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return encoded_jwt


def verify_access_token(token: str, credentials_exception):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        token_data = schemas.TokenData(id=payload.get("id"), role=payload.get("role"))
    except jwt.DecodeError:
        raise credentials_exception
    return token_data


def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(database.get_db)
):
    credentials_exception = HTTPException(
        status_code=HTTP_401_UNAUTHORIZED,
        detail="could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    token_data = verify_access_token(token, credentials_exception)

    login = db.scalar(
        select(models.LoginData).where(models.LoginData.login_id == token_data.id)
    )
    if login is None:
        raise credentials_exception

    user_role = db.scalar(
        select(models.UserRole)
        .where(
            models.UserRole.login_id == token_data.id,
            models.UserRole.role_id == token_data.role,
        )
        .where(models.UserRole.is_active.is_(True))
    )
    if user_role is None:
        raise credentials_exception

    role = db.scalar(select(models.Role).where(models.Role.id == token_data.role))

    return Identity(
        login_id=token_data.id,
        role_id=token_data.role,
        role_name=role.name if role else None,
    )
