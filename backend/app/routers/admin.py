from datetime import date, datetime
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, EmailStr
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.types import BigInteger, Float, Integer, Numeric, SmallInteger
from starlette.responses import Response
from starlette.status import (
    HTTP_400_BAD_REQUEST,
    HTTP_403_FORBIDDEN,
    HTTP_404_NOT_FOUND,
    HTTP_409_CONFLICT,
)

from backend.app import models
from backend.app.database import get_db
from backend.app.oauth2 import Identity, get_current_user
from backend.app.schemas import (
    AdminRegisterRequest,
    ClassroomRequest,
    DepartmentHeadRequest,
    DepartmentRequest,
    DirectionRequest,
    EmployeeRequest,
    FacultyRequest,
    JobTitleRequest,
    NotificationTypeRequest,
    ResetPasswordRequest,
    RequestTypeRequest,
    SemesterRequest,
    StudentGroupRequest,
    StudentRegisterRequest,
    StudentStatusRequest,
    StudyGroupRequest,
    StudyInfoRequest,
    StudyPlanRequest,
    SubjectRequest,
    TeacherLinkRequest,
    TeacherRegisterRequest,
    UserRoleRequest,
)
from backend.app.utils import encode

router = APIRouter(prefix="/create", tags=["admin"])


def get_admin(identity: Identity = Depends(get_current_user)) -> Identity:
    """Only an active admin may register users."""
    if identity.role_name != "admin":
        raise HTTPException(status_code=HTTP_403_FORBIDDEN, detail="admins only")
    return identity


def _get_or_create_login(db: Session, email: str, password):
    """Return (login_id, assignable) for an email.

    Reuses an existing login. Creates one only when the email is unknown *and*
    a password was given. Returns assignable=False (login_id=None) when the
    login is unknown and no password was supplied, so nothing can be assigned.
    """
    login = db.scalar(select(models.LoginData).where(models.LoginData.login == email))
    if login is not None:
        return login.login_id, True
    if password is None:
        return None, False
    login = models.LoginData(login=email, password_hash=encode(password))
    db.add(login)
    db.flush()
    return login.login_id, True


@router.post("/admin")
def create_admin(
    req: AdminRegisterRequest,
    db: Session = Depends(get_db),
    _: Identity = Depends(get_admin),
):
    try:
        # get_db yields the session and closes it (rollback) at the end,
        # so commit explicitly instead of db.begin() (which clashes with the
        # implicit transaction autobegun by the first SELECT).
        login_id, assignable = _get_or_create_login(db, req.login, req.password)
        if not assignable:
            # login not found and no password given: nothing to assign
            return {"status": "skipped", "detail": "login not found and no password provided"}

        role_id = db.scalar(
            select(models.Role.id).where(models.Role.name == "admin")
        )
        if role_id is None:
            # plan step 4: roles must be seeded before this works
            raise HTTPException(
                status_code=500,
                detail="role 'admin' not found — run the role seed",
            )

        db.add(models.Admin(login_id=login_id))
        db.add(models.UserRole(login_id=login_id, role_id=role_id, is_active=True))
        db.commit()
    except IntegrityError:
        db.rollback()
        # duplicate login, or login already bound to an Admin row
        raise HTTPException(
            status_code=HTTP_409_CONFLICT, detail="account already exists"
        )
    return {"status": "registered"}


@router.post("/student")
def create_student(
    req: StudentRegisterRequest,
    db: Session = Depends(get_db),
    _: Identity = Depends(get_admin),
):
    try:
        login_id, assignable = _get_or_create_login(db, req.login, req.password)
        if not assignable:
            # login not found and no password given: nothing to assign
            return {"status": "skipped", "detail": "login not found and no password provided"}

        role_id = db.scalar(
            select(models.Role.id).where(models.Role.name == "student")
        )
        if role_id is None:
            raise HTTPException(
                status_code=500,
                detail="role 'student' not found — run the role seed",
            )

        db.add(
            models.Student(
                login_id=login_id,
                last_name=req.last_name,
                first_name=req.first_name,
                middle_name=req.middle_name,
                sex=req.sex,
                phone_number=req.phone_number,
                email=req.email,
                birth_date=req.birth_date,
                group_id=req.group_id,
                account_number=req.account_number,
                status=req.status,
                learning_type=req.learning_type,
            )
        )
        db.add(
            models.UserRole(login_id=login_id, role_id=role_id, is_active=True)
        )
        db.commit()
    except IntegrityError:
        db.rollback()
        # duplicate login, or login already bound to a Student row
        raise HTTPException(
            status_code=HTTP_409_CONFLICT, detail="account already exists"
        )
    return {"status": "registered"}


@router.post("/study_info")
def create_study_info(
    req: StudyInfoRequest,
    db: Session = Depends(get_db),
    _: Identity = Depends(get_admin),
):
    try:
        db.add(models.StudyInfo(**req.model_dump()))
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=HTTP_409_CONFLICT, detail="study_info already exists"
        )
    return {"status": "registered"}


@router.post("/study_group")
def create_study_group(
    req: StudyGroupRequest,
    db: Session = Depends(get_db),
    _: Identity = Depends(get_admin),
):
    try:
        db.add(models.StudyGroup(**req.model_dump()))
        db.commit()
    except IntegrityError:
        db.rollback()
        # unique(program_code, number, admission_year), bad FK, or number out of range
        raise HTTPException(
            status_code=HTTP_409_CONFLICT, detail="study_group already exists"
        )
    return {"status": "registered"}


@router.post("/direction")
def create_direction(
    req: DirectionRequest,
    db: Session = Depends(get_db),
    _: Identity = Depends(get_admin),
):
    try:
        db.add(models.Direction(**req.model_dump()))
        db.commit()
    except IntegrityError:
        db.rollback()
        # duplicate code, or bad faculty_id FK
        raise HTTPException(
            status_code=HTTP_409_CONFLICT, detail="direction already exists"
        )
    return {"status": "registered"}


@router.post("/teacher")
def create_teacher(
    req: TeacherRegisterRequest,
    db: Session = Depends(get_db),
    _: Identity = Depends(get_admin),
):
    try:
        login_id, assignable = _get_or_create_login(db, req.login, req.password)
        if not assignable:
            # login not found and no password given: nothing to assign
            return {"status": "skipped", "detail": "login not found and no password provided"}

        role_id = db.scalar(
            select(models.Role.id).where(models.Role.name == "teacher")
        )
        if role_id is None:
            raise HTTPException(
                status_code=500,
                detail="role 'teacher' not found — run the role seed",
            )

        db.add(
            models.Teacher(
                login_id=login_id,
                last_name=req.last_name,
                first_name=req.first_name,
                middle_name=req.middle_name,
                birth_date=req.birth_date,
                email=req.email,
            )
        )
        db.add(
            models.UserRole(login_id=login_id, role_id=role_id, is_active=True)
        )
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=HTTP_409_CONFLICT, detail="account already exists"
        )
    return {"status": "registered"}


@router.post("/faculty")
def create_faculty(
    req: FacultyRequest,
    db: Session = Depends(get_db),
    _: Identity = Depends(get_admin),
):
    try:
        db.add(models.Faculty(**req.model_dump()))
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=HTTP_409_CONFLICT, detail="faculty already exists"
        )
    return {"status": "registered"}


@router.post("/department")
def create_department(
    req: DepartmentRequest,
    db: Session = Depends(get_db),
    _: Identity = Depends(get_admin),
):
    try:
        db.add(models.Department(**req.model_dump()))
        db.commit()
    except IntegrityError:
        db.rollback()
        # duplicate abbreviation, or bad head_id/faculty_id FK
        raise HTTPException(
            status_code=HTTP_409_CONFLICT, detail="department already exists"
        )
    return {"status": "registered"}


@router.post("/subject")
def create_subject(
    req: SubjectRequest,
    db: Session = Depends(get_db),
    _: Identity = Depends(get_admin),
):
    try:
        db.add(models.Subject(**req.model_dump()))
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=HTTP_409_CONFLICT, detail="subject already exists"
        )
    return {"status": "registered"}


@router.post("/job_title")
def create_job_title(
    req: JobTitleRequest,
    db: Session = Depends(get_db),
    _: Identity = Depends(get_admin),
):
    try:
        db.add(models.JobTitle(**req.model_dump()))
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=HTTP_409_CONFLICT, detail="job_title already exists"
        )
    return {"status": "registered"}


@router.post("/semester")
def create_semester(
    req: SemesterRequest,
    db: Session = Depends(get_db),
    _: Identity = Depends(get_admin),
):
    try:
        db.add(models.Semester(**req.model_dump()))
        db.commit()
    except IntegrityError:
        db.rollback()
        # duplicate (academic_year, number), number out of range, or end<=start
        raise HTTPException(
            status_code=HTTP_409_CONFLICT, detail="semester already exists"
        )
    return {"status": "registered"}


@router.post("/study_plan")
def create_study_plan(
    req: StudyPlanRequest,
    db: Session = Depends(get_db),
    _: Identity = Depends(get_admin),
):
    try:
        # exclude_none(): lecture/practice/lab fall back to server_default 0
        db.add(models.StudyPlan(**req.model_dump(exclude_none=True)))
        db.commit()
    except IntegrityError:
        db.rollback()
        # unique (direction, subject, year, semester, control_form), bad FK,
        # out-of-range values, or invalid control_form
        raise HTTPException(
            status_code=HTTP_409_CONFLICT, detail="study_plan already exists"
        )
    return {"status": "registered"}


@router.post("/classroom")
def create_classroom(
    req: ClassroomRequest,
    db: Session = Depends(get_db),
    _: Identity = Depends(get_admin),
):
    try:
        db.add(models.Classroom(**req.model_dump()))
        db.commit()
    except IntegrityError:
        db.rollback()
        # duplicate (building, number), capacity <= 0
        raise HTTPException(
            status_code=HTTP_409_CONFLICT, detail="classroom already exists"
        )
    return {"status": "registered"}


@router.post("/employee")
def create_employee(
    req: EmployeeRequest,
    db: Session = Depends(get_db),
    _: Identity = Depends(get_admin),
):
    try:
        db.add(models.Employee(**req.model_dump()))
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=HTTP_409_CONFLICT, detail="employee already exists"
        )
    return {"status": "registered"}


@router.post("/request_type")
def create_request_type(
    req: RequestTypeRequest,
    db: Session = Depends(get_db),
    _: Identity = Depends(get_admin),
):
    try:
        db.add(models.RequestType(**req.model_dump()))
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=HTTP_409_CONFLICT, detail="request_type already exists"
        )
    return {"status": "registered"}


@router.post("/notification_type")
def create_notification_type(
    req: NotificationTypeRequest,
    db: Session = Depends(get_db),
    _: Identity = Depends(get_admin),
):
    try:
        db.add(models.NotificationType(**req.model_dump()))
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=HTTP_409_CONFLICT, detail="notification_type already exists"
        )
    return {"status": "registered"}


# --------------------------------------------------------------------------- #
#  Admin management API  (prefix /admin)                                      #
#  Generic CRUD over academic-structure entities + a handful of role/rel      #
#  operations. Auth guarded by get_admin like the create endpoints.           #
# --------------------------------------------------------------------------- #
admin_router = APIRouter(prefix="/admin", tags=["admin-management"])

# entity name in the URL -> ORM model
MANAGE_ENTITIES = {
    "students": models.Student,
    "teachers": models.Teacher,
    "groups": models.StudyGroup,
    "directions": models.Direction,
    "faculties": models.Faculty,
    "departments": models.Department,
    "subjects": models.Subject,
    "semesters": models.Semester,
    "study-plans": models.StudyPlan,
    "classrooms": models.Classroom,
    "employees": models.Employee,
}

# ORM model -> primary-key column name (most are "id"; students/teachers differ)
_PK = {models.Student: "student_id", models.Teacher: "teacher_id"}

# entity -> (referencing_model, fk_column) pairs checked before DELETE (409)
DEPENDENCIES = {
    "faculties": [(models.Direction, "faculty_id")],
    "directions": [(models.StudyGroup, "direction_id"), (models.StudyPlan, "direction_id")],
    "groups": [(models.Student, "group_id"), (models.ClassGroup, "group_id"), (models.TeacherAssignment, "group_id")],
    "students": [
        (models.CurrentGrade, "student_id"), (models.FinalGrade, "student_id"),
        (models.Debt, "student_id"), (models.Notification, "student_id"),
        (models.Request, "student_id"),
    ],
    "departments": [
        (models.Subject, "department_id"), (models.TeacherDepartment, "department_id"),
    ],
    "subjects": [(models.StudyPlan, "subject_id"), (models.ClassSession, "subject_id")],
    "teachers": [
        (models.TeacherDepartment, "teacher_id"), (models.TeacherAssignment, "teacher_id"),
        (models.ClassSession, "teacher_id"), (models.CurrentGrade, "teacher_id"),
        (models.Retake, "teacher_id"),
    ],
    "semesters": [(models.TeacherAssignment, "semester_id"), (models.ClassSession, "semester_id")],
    "study-plans": [
        (models.CurrentGrade, "study_plan_id"), (models.FinalGrade, "study_plan_id"),
        (models.Debt, "study_plan_id"), (models.TeacherAssignment, "study_plan_id"),
    ],
    "classrooms": [(models.ClassSession, "classroom_id")],
    "employees": [(models.RequestHistory, "employee_id")],
}


def _model(entity: str):
    try:
        return MANAGE_ENTITIES[entity]
    except KeyError:
        raise HTTPException(status_code=404, detail=f"unknown entity: {entity}")


def _pk_col(model) -> str:
    return _PK.get(model, "id")


def _to_dict(row) -> dict:
    return {c: getattr(row, c) for c in row.__table__.columns.keys()}


def _lookup(model, item_id, db):
    pk = getattr(model, _pk_col(model))
    return db.scalar(select(model).where(pk == item_id))


def _coerce(col, val):
    """Coerce string query params to match numeric columns for equality filter."""
    if not isinstance(val, str):
        return val
    if isinstance(col.type, (Integer, BigInteger, SmallInteger)):
        try:
            return int(val)
        except ValueError:
            return val
    if isinstance(col.type, (Numeric, Float)):
        try:
            return float(val)
        except ValueError:
            return val
    return val


@admin_router.get("/{entity}")
def list_entity(
    entity: str,
    request: Request,
    limit: int = Query(20),
    offset: int = Query(0),
    db: Session = Depends(get_db),
    _: Identity = Depends(get_admin),
):
    """List entities with equality filters + pagination. Returns items[] + total."""
    model = _model(entity)
    base = select(model)
    for key, val in request.query_params.items():
        if key in ("limit", "offset"):
            continue
        col = model.__table__.columns.get(key)
        if col is not None:
            base = base.where(col == _coerce(col, val))
    total = db.scalar(select(func.count()).select_from(base.subquery()))
    page = base.order_by(getattr(model, _pk_col(model))).limit(limit).offset(offset)
    rows = db.scalars(page)
    return {"items": [_to_dict(r) for r in rows], "total": total}


@admin_router.get("/{entity}/{item_id}")
def get_entity(entity: str, item_id: int, db: Session = Depends(get_db), _: Identity = Depends(get_admin)):
    model = _model(entity)
    row = _lookup(model, item_id, db)
    if row is None:
        raise HTTPException(status_code=404, detail=f"{entity} not found")
    return _to_dict(row)


@admin_router.patch("/{entity}/{item_id}")
def patch_entity(entity: str, item_id: int, req: dict, db: Session = Depends(get_db), _: Identity = Depends(get_admin)):
    model = _model(entity)
    row = _lookup(model, item_id, db)
    if row is None:
        raise HTTPException(status_code=404, detail=f"{entity} not found")
    allowed = set(row.__table__.columns.keys())
    for key, val in req.items():
        if key not in allowed:
            raise HTTPException(status_code=400, detail=f"unknown field: {key}")
        setattr(row, key, val)
    db.commit()
    return _to_dict(row)


@admin_router.delete("/{entity}/{item_id}")
def delete_entity(entity: str, item_id: int, db: Session = Depends(get_db), _: Identity = Depends(get_admin)):
    model = _model(entity)
    for dep_model, fk in DEPENDENCIES.get(entity, []):
        n = db.scalar(select(func.count()).where(getattr(dep_model, fk) == item_id))
        if n:
            raise HTTPException(status_code=409, detail=f"{entity} still in use")
    row = _lookup(model, item_id, db)
    if row is None:
        raise HTTPException(status_code=404, detail=f"{entity} not found")
    db.delete(row)
    db.commit()
    return Response(status_code=204)


# --- special operations ---------------------------------------------------- #

@admin_router.patch("/students/{student_id}/status")
def update_student_status(
    student_id: int, req: StudentStatusRequest, db: Session = Depends(get_db), _: Identity = Depends(get_admin),
):
    if req.status not in ("Учения", "Академ", "Отчислен", "Выпускник"):
        raise HTTPException(status_code=400, detail="invalid status")
    student = _lookup(models.Student, student_id, db)
    if student is None:
        raise HTTPException(status_code=404, detail="student not found")
    student.status = req.status
    db.commit()
    return _to_dict(student)


@admin_router.patch("/students/{student_id}/group")
def move_student_group(
    student_id: int, req: StudentGroupRequest, db: Session = Depends(get_db), _: Identity = Depends(get_admin),
):
    group = _lookup(models.StudyGroup, req.group_id, db)
    if group is None:
        raise HTTPException(status_code=404, detail="group not found")
    student = _lookup(models.Student, student_id, db)
    if student is None:
        raise HTTPException(status_code=404, detail="student not found")
    student.group_id = req.group_id
    db.commit()
    return _to_dict(student)


@admin_router.patch("/departments/{department_id}/head")
def set_department_head(
    department_id: int, req: DepartmentHeadRequest, db: Session = Depends(get_db), _: Identity = Depends(get_admin),
):
    dept = _lookup(models.Department, department_id, db)
    if dept is None:
        raise HTTPException(status_code=404, detail="department not found")
    # head must already belong to this department
    link = db.scalar(
        select(models.TeacherDepartment).where(
            models.TeacherDepartment.department_id == department_id,
            models.TeacherDepartment.teacher_id == req.teacher_id,
        )
    )
    if link is None:
        raise HTTPException(status_code=403, detail="teacher is not part of this department")
    dept.head_id = req.teacher_id
    db.commit()
    return _to_dict(dept)


@admin_router.post("/teachers/{teacher_id}/departments")
def link_teacher(
    teacher_id: int, req: TeacherLinkRequest, db: Session = Depends(get_db), _: Identity = Depends(get_admin),
):
    teacher = _lookup(models.Teacher, teacher_id, db)
    if teacher is None:
        raise HTTPException(status_code=404, detail="teacher not found")

    department = _lookup(models.Department, req.department_id, db)
    if department is None:
        raise HTTPException(status_code=404, detail="department not found")
    job_title = _lookup(models.JobTitle, req.job_title_id, db)
    if job_title is None:
        raise HTTPException(status_code=404, detail="job_title not found")

    # reject duplicate (teacher, department, job_title)
    existing = db.scalar(
        select(models.TeacherDepartment).where(
            models.TeacherDepartment.teacher_id == teacher_id,
            models.TeacherDepartment.department_id == req.department_id,
            models.TeacherDepartment.job_title_id == req.job_title_id,
        )
    )
    if existing is not None:
        raise HTTPException(
            status_code=409, detail="teacher already linked to this department/job"
        )

    db.add(
        models.TeacherDepartment(
            teacher_id=teacher_id,
            department_id=req.department_id,
            job_title_id=req.job_title_id,
        )
    )
    db.commit()
    return _to_dict(db.scalar(
        select(models.TeacherDepartment).where(
            models.TeacherDepartment.teacher_id == teacher_id,
            models.TeacherDepartment.department_id == req.department_id,
            models.TeacherDepartment.job_title_id == req.job_title_id,
        )
    ))


@admin_router.delete("/teachers/{teacher_id}/departments/{department_id}/{job_title_id}")
def unlink_teacher(
    teacher_id: int,
    department_id: int,
    job_title_id: int,
    db: Session = Depends(get_db),
    _: Identity = Depends(get_admin),
):
    link = db.scalar(
        select(models.TeacherDepartment).where(
            models.TeacherDepartment.teacher_id == teacher_id,
            models.TeacherDepartment.department_id == department_id,
            models.TeacherDepartment.job_title_id == job_title_id,
        )
    )
    if link is None:
        raise HTTPException(status_code=404, detail="link not found")
    db.delete(link)
    db.commit()
    return Response(status_code=204)


@admin_router.patch("/users/{login_id}/roles")
def toggle_user_role(
    login_id: int,
    req: UserRoleRequest,
    db: Session = Depends(get_db),
    _: Identity = Depends(get_admin),
):
    role = db.scalar(select(models.Role).where(models.Role.id == req.role_id))
    if role is None:
        raise HTTPException(status_code=404, detail="role not found")
    user_role = db.scalar(
        select(models.UserRole).where(
            models.UserRole.login_id == login_id,
            models.UserRole.role_id == req.role_id,
        )
    )
    if user_role is None:
        raise HTTPException(status_code=404, detail="user role not found")
    user_role.is_active = req.is_active
    db.commit()
    return _to_dict(user_role)


@admin_router.post("/users/{login_id}/reset-password", status_code=204)
def reset_password(
    login_id: int,
    req: ResetPasswordRequest,
    db: Session = Depends(get_db),
    _: Identity = Depends(get_admin),
):
    """Reset the password of an existing login_data row."""
    login = db.scalar(select(models.LoginData).where(models.LoginData.login_id == login_id))
    if login is None:
        raise HTTPException(status_code=404, detail="login not found")
    login.password_hash = encode(req.password)
    db.commit()
    return Response(status_code=204)
