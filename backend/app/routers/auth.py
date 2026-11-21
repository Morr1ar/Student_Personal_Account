from typing import Union

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from starlette.status import HTTP_401_UNAUTHORIZED, HTTP_403_FORBIDDEN
from sqlalchemy.orm import Session

from backend.app import models
from backend.app.database import get_db
from backend.app.oauth2 import (
    Identity,
    create_access_token,
    get_current_user,
    oauth2_scheme,
)
from backend.app.schemas import (
    ChangePasswordRequest,
    LoginRequest,
    RoleInfo,
    RoleList,
    Token,
)
from backend.app.utils import encode, verify as verify_password

router = APIRouter(prefix="", tags=["login"])


def _roles(db: Session, login_id: int):
    """Active (role_id, role_name) pairs for a login, ordered by role id."""
    rows = db.execute(
        select(models.UserRole.role_id, models.Role.name)
        .join(models.Role, models.UserRole.role_id == models.Role.id)
        .where(
            models.UserRole.login_id == login_id,
            models.UserRole.is_active.is_(True),
        )
        .order_by(models.UserRole.role_id)
    ).all()
    return [RoleInfo(id=role_id, name=name) for role_id, name in rows]


@router.post("/login", response_model=Union[Token, RoleList])
def login(req: LoginRequest, db: Session = Depends(get_db)):
    login_row = db.scalar(
        select(models.LoginData).where(models.LoginData.login == req.login)
    )
    if login_row is None or not verify_password(req.password, login_row.password_hash):
        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            detail="incorrect login or password",
        )

    roles = _roles(db, login_row.login_id)
    if not roles:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN, detail="no active role for this account"
        )

    if len(roles) == 1:
        chosen = roles[0]
        payload = {"id": login_row.login_id, "role": chosen.id, "role_name": chosen.name}
        return Token(
            access_token=create_access_token(payload),
            token_type="bearer",
            role=chosen.id,
            role_name=chosen.name,
        )

    # multiple roles: if the client sent a valid pick, issue that role;
    # otherwise return the list so the client can show a picker.
    if req.role is not None:
        chosen = next((r for r in roles if r.id == req.role), None)
        if chosen is None:
            raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="role not allowed")
        payload = {"id": login_row.login_id, "role": chosen.id, "role_name": chosen.name}
        return Token(
            access_token=create_access_token(payload),
            token_type="bearer",
            role=chosen.id,
            role_name=chosen.name,
        )

    return RoleList(roles=roles)


@router.post("/change-password", response_model=dict)
@router.post("/password/change", response_model=dict)
def change_password(
    req: ChangePasswordRequest,
    db: Session = Depends(get_db),
    user: Identity = Depends(get_current_user),
):
    """Change the account password.

    The current password must be correct; otherwise the request is rejected.
    """
    login_row = db.scalar(
        select(models.LoginData).where(
            models.LoginData.login_id == user.login_id
        )
    )
    if login_row is None:
        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            detail="login not found",
        )

    if not verify_password(req.prev_pswd, login_row.password_hash):
        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            detail="incorrect current password",
        )

    login_row.password_hash = encode(req.new_pswd)
    db.commit()
    return {"status": "ok", "detail": "password changed"}
