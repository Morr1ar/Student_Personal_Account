from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.status import HTTP_403_FORBIDDEN, HTTP_404_NOT_FOUND

from backend.app import models, oauth2, schemas, utils
from backend.app.database import get_db

router = APIRouter(prefix="/me", tags=["Student"])


@router.get("", response_model=schemas.StudentOut)
def get_user(
    current_student: models.Student = Depends(oauth2.get_current_user),
    db: Session = Depends(get_db),
):
    group = db.scalar(
        select(models.Group)
        .join(
            models.students_groups, models.students_groups.c.group_id == models.Group.id
        )
        .where(models.students_groups.c.student_id == current_student.id)
    )

    if group is None:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND, detail="Student is not assigned to a group"
        )

    return schemas.StudentOut(
        id=current_student.id,
        fio=current_student.full_name,
        login=current_student.login,
        email=current_student.personal_email,
        phone=current_student.phone_number,
        studentCardNumber=current_student.student_card_number,
        birth_date=current_student.date_of_birth,
        gender=current_student.sex.value,
        learningType=current_student.learning_type.value,
        status=current_student.status.value,
        group=group.name,
        course=group.course,
        faculty=group.form_podrazd,
        chair=group.vip_podrazd,
        department=group.napravlenie_podgotovki,
        study_form=group.form_obucheniya.value,
    )


@router.patch("/password")
def change_password(
    req: schemas.ChangePasswordIn,
    current_student: models.Student = Depends(oauth2.get_current_user),
    db: Session = Depends(get_db),
):
    if not utils.verify(req.current_password, current_student.password_hashed):
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN, detail="current password is wrong"
        )
    current_student.password_hashed = utils.encode(req.new_password)
    db.commit()
    return {"status": "updated"}


@router.patch("/mail")
def change_mail(
    req: schemas.ChangeMailIn,
    current_student: models.Student = Depends(oauth2.get_current_user),
    db: Session = Depends(get_db),
):
    if not utils.verify(req.current_password, current_student.password_hashed):
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN, detail="current password is wrong"
        )
    if req.personal_email == current_student.login:
        raise HTTPException(
            status_code=HTTP_409_CONFLICT, detail="email must differ from login"
        )
    current_student.personal_email = req.personal_email
    db.commit()
    return {"status": "updated", "personal_email": current_student.personal_email}


@router.patch("/phone")
def change_phone(
    req: schemas.ChangePhoneIn,
    current_student: models.Student = Depends(oauth2.get_current_user),
    db: Session = Depends(get_db),
):
    if not utils.verify(req.current_password, current_student.password_hashed):
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN, detail="current password is wrong"
        )
    current_student.phone_number = req.phone_number
    db.commit()
    return {"status": "updated", "phone_number": current_student.phone_number}
