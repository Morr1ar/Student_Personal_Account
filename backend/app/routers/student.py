import os
from datetime import date, datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    Query,
    Request,
    Form,
    UploadFile,
)
from sqlalchemy import and_, func, or_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from starlette.status import (
    HTTP_403_FORBIDDEN,
    HTTP_404_NOT_FOUND,
    HTTP_409_CONFLICT,
)
from pydantic import BaseModel

from backend.app import models
from backend.app.database import get_db
from backend.app.oauth2 import Identity, get_current_user
from backend.app.schemas import (
    AnnouncementItem,
    AnnouncementsResponse,
    CreateRequestResponse,
    DebtItem,
    DebtsResponse,
    EducationInfo,
    NotificationItem,
    NotificationsResponse,
    ProfileInfo,
    ReadAllResponse,
    ReadNotificationResponse,
    RequestDetailItem,
    RequestHistoryItem,
    RequestItem,
    RequestTypeItem,
    RequestsResponse,
    RequestTypesResponse,
    RetakeItem,
    ScheduleItem,
    ScheduleResponse,
)

UPLOAD_DIR = Path("backend/uploads")

router = APIRouter(prefix="/student", tags=["Student"])


def _student_targets(db: Session, student: models.Student):
    """Return (faculty_id, direction_id, group_id) the student belongs to."""
    group = db.scalar(
        select(models.StudyGroup).where(
            models.StudyGroup.id == student.group_id
        )
    )
    direction_id = group.direction_id if group else None
    faculty_id = (
        db.scalar(
            select(models.Direction).where(
                models.Direction.id == direction_id
            )
        )
        .faculty_id
        if direction_id is not None
        else None
    )
    return faculty_id, direction_id, student.group_id


def _latest_history(db: Session, request_ids: list[int]):
    """request_id -> (occurred_at, employee_comment) of the newest history row."""
    latest: dict[int, tuple[datetime, str | None]] = {}
    if not request_ids:
        return latest
    rows = db.execute(
        select(models.RequestHistory)
        .where(models.RequestHistory.request_id.in_(request_ids))
        .order_by(models.RequestHistory.occurred_at.desc())
    ).scalars().all()
    for h in rows:
        if h.request_id not in latest:
            latest[h.request_id] = (h.occurred_at, h.employee_comment)
    return latest


def _full_name(s: models.Student) -> str:
    return " ".join(
        part for part in (s.last_name, s.first_name, s.middle_name) if part
    )


def _age(birth_date: date, today: date) -> int:
    return today.year - birth_date.year - (
        (today.month, today.day) < (birth_date.month, birth_date.day)
    )


def _get_student(db: Session, identity: Identity) -> models.Student:
    """Resolve the Student row for the logged-in account, 404 if missing."""
    student = db.scalar(
        select(models.Student).where(models.Student.login_id == identity.login_id)
    )
    if student is None:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND, detail="student profile not found"
        )
    return student


def _current_semester(db: Session):
    """The semester whose window contains today (for the course number)."""
    return db.scalar(
        select(models.Semester)
        .where(models.Semester.start_date <= date.today())
        .where(models.Semester.end_date >= date.today())
    )


@router.get("/me", response_model=ProfileInfo)
def me(
    identity: Identity = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Student profile: identity, study group/course and education block."""
    student = db.scalar(
        select(models.Student).where(models.Student.login_id == identity.login_id)
    )
    if student is None:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND, detail="student profile not found"
        )

    login = db.scalar(
        select(models.LoginData).where(
            models.LoginData.login_id == identity.login_id
        )
    )

    group = db.scalar(
        select(models.StudyGroup).where(models.StudyGroup.id == student.group_id)
    )
    direction = db.scalar(
        select(models.Direction).where(
            models.Direction.id == group.direction_id
        )
        if group
        else None
    )
    study_info = db.scalar(
        select(models.StudyInfo).where(
            models.StudyInfo.id == group.study_info_id
        )
        if group
        else None
    )

    semester = _current_semester(db)
    course = (
        semester.academic_year - group.admission_year + 1
        if (semester and group)
        else None
    )

    return ProfileInfo(
        full_name=_full_name(student),
        group=(
            f"{group.program_code}-{group.number}-{group.admission_year % 100}"
            if group
            else None
        ),
        course=course,
        status=student.status,
        login=login.login if login else None,
        account_number=student.account_number,
        age=_age(student.birth_date, date.today()),
        birth_date=student.birth_date,
        sex=student.sex,
        phone=student.phone_number,
        email=student.email,
        learning_type=student.learning_type,
        education=EducationInfo(
            forming_unit=study_info.forming_unit if study_info else None,
            issuing_unit=study_info.issuing_unit if study_info else None,
            direction=direction.name if direction else None,
            form_of_study=study_info.form_of_study if study_info else None,
            target_admission=student.learning_type == "Целевое",
        ),
    )


@router.get("/debts", response_model=DebtsResponse)
def debts(
    active: bool = Query(False),
    identity: Identity = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Active debts by default of `active`; each with subject, control form,
    semester, plan date and retakes."""
    student = _get_student(db, identity)

    rows = db.execute(
        select(
            models.Debt,
            models.StudyPlan,
            models.Subject,
            models.Semester,
        )
        .select_from(models.Debt)
        .join(models.StudyPlan, models.Debt.study_plan_id == models.StudyPlan.id)
        .join(models.Subject, models.StudyPlan.subject_id == models.Subject.id)
        .join(models.Semester, models.Debt.semester_id == models.Semester.id)
        .where(models.Debt.student_id == student.student_id)
    ).unique().all()

    debts: list[DebtItem] = []
    for debt, plan, subject, semester in rows:
        if active and debt.status == "Закрыт":
            continue
        retakes = db.execute(
            select(models.Retake)
            .where(models.Retake.debt_id == debt.id)
            .order_by(models.Retake.attempt_number)
        ).scalars().all()
        debts.append(
            DebtItem(
                subject=subject.name,
                control_form=plan.control_form,
                semester_year=semester.academic_year,
                semester_number=semester.number,
                status=debt.status,
                planned_conversion_date=debt.planned_conversion_date,
                retakes=[
                    RetakeItem(
                        attempt_number=r.attempt_number,
                        date=r.date,
                        result=r.result,
                        teacher_id=r.teacher_id,
                    )
                    for r in retakes
                ],
            )
        )

    return DebtsResponse(debts=debts)


@router.get("/notifications", response_model=NotificationsResponse)
def notifications(
    unread: bool = Query(False),
    limit: int = None,
    identity: Identity = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Student notifications; `unread` filters to unread, `limit` caps the list.
    `unread_count` always reports the total unread total."""
    student = _get_student(db, identity)

    unread_count = db.scalar(
        select(func.count(models.Notification.id))
        .where(models.Notification.student_id == student.student_id)
        .where(models.Notification.read_at.is_(None))
    )
    unread_count = unread_count or 0

    stmt = (
        select(
            models.Notification.id,
            models.Notification.text,
            models.NotificationType.name,
            models.Notification.created_at,
            models.Notification.read_at,
            models.Announcement.title,
        )
        .select_from(models.Notification)
        .join(
            models.NotificationType,
            models.Notification.notification_type_id == models.NotificationType.id,
        )
        .outerjoin(
            models.Announcement,
            models.Notification.announcement_id == models.Announcement.id,
        )
        .where(models.Notification.student_id == student.student_id)
    )
    if unread:
        stmt = stmt.where(models.Notification.read_at.is_(None))
    stmt = stmt.order_by(models.Notification.created_at.desc()).limit(limit)

    notifications: list[NotificationItem] = [
        NotificationItem(
            id=r[0],
            text=r[1],
            type=r[2],
            created_at=r[3],
            read_at=r[4],
            announcement_title=r[5],
        )
        for r in db.execute(stmt).all()
    ]

    return NotificationsResponse(
        notifications=notifications, unread_count=unread_count
    )


@router.patch("/notifications/{notification_id}/read", response_model=ReadNotificationResponse)
def read_notification(
    notification_id: int,
    identity: Identity = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Mark one of the student's notifications as read (404 if not theirs)."""
    student = _get_student(db, identity)
    notification = db.scalar(
        select(models.Notification)
        .where(models.Notification.id == notification_id)
        .where(models.Notification.student_id == student.student_id)
    )
    if notification is None:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND, detail="notification not found"
        )
    notification.read_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(notification)
    return ReadNotificationResponse(id=notification.id, read_at=notification.read_at)


@router.post("/notifications/read-all", response_model=ReadAllResponse)
def read_all(
    identity: Identity = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Mark all of the student's unread notifications as read."""
    student = _get_student(db, identity)
    result = db.execute(
        update(models.Notification)
        .where(models.Notification.student_id == student.student_id)
        .where(models.Notification.read_at.is_(None))
        .values(read_at=datetime.now(timezone.utc))
    )
    db.commit()
    return ReadAllResponse(read_count=result.rowcount)


@router.get("/announcements", response_model=AnnouncementsResponse)
def announcements(
    identity: Identity = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Announcements targeted at the student (recipient 'Все' or matching the
    student's faculty/direction/group) that are still valid."""
    student = _get_student(db, identity)
    faculty_id, direction_id, group_id = _student_targets(db, student)

    conditions = [
        models.Announcement.recipient == "Все",
        and_(
            models.Announcement.recipient == "Факультет",
            models.Announcement.faculty_id == faculty_id,
        ),
        and_(
            models.Announcement.recipient == "Направление",
            models.Announcement.direction_id == direction_id,
        ),
        and_(
            models.Announcement.recipient == "Группа",
            models.Announcement.group_id == group_id,
        ),
    ]
    stmt = (
        select(models.Announcement)
        .where(or_(*conditions))
        .where(
            or_(
                models.Announcement.valid_until.is_(None),
                models.Announcement.valid_until > func.now(),
            )
        )
        .order_by(models.Announcement.published_at.desc())
    )
    announcements = [
        AnnouncementItem.from_attributes(a) for a in db.execute(stmt).scalars().all()
    ]
    return AnnouncementsResponse(announcements=announcements)


@router.get("/request-types", response_model=RequestTypesResponse)
def request_types(
    identity: Identity = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Catalog of request types for the application form."""
    rows = db.execute(
        select(models.RequestType).order_by(models.RequestType.id)
    ).all()
    return RequestTypesResponse(
        request_types=[
            RequestTypeItem(id=r[0], name=r[1]) for r in rows
        ]
    )


@router.get("/requests", response_model=RequestsResponse)
def requests(
    identity: Identity = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """The student's requests: number, submit date, last change date, type,
    status and the employee_comment of the latest history record."""
    student = _get_student(db, identity)

    rows = db.execute(
        select(models.Request, models.RequestType.name)
        .join(
            models.RequestType,
            models.Request.request_type_id == models.RequestType.id,
        )
        .where(models.Request.student_id == student.student_id)
        .order_by(models.Request.id.desc())
    ).all()

    latest = _latest_history(db, [r[0].id for r in rows])

    items = [
        RequestItem(
            number=r[0].id,
            submitted_at=r[0].submitted_at,
            last_occurred_at=latest.get(r[0].id, (None, None))[0],
            type=r[1],
            status=r[0].status,
            response=latest.get(r[0].id, (None, None))[1],
        )
        for r in rows
    ]
    return RequestsResponse(requests=items)


@router.get("/requests/{request_id}", response_model=RequestDetailItem)
def request_detail(
    request_id: int,
    identity: Identity = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """A single request with its full history (404 unless it belongs to the
    current student)."""
    student = _get_student(db, identity)

    request = db.scalar(
        select(models.Request)
        .where(models.Request.id == request_id)
        .where(models.Request.student_id == student.student_id)
    )
    if request is None:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND, detail="request not found"
        )

    request_type = db.scalar(
        select(models.RequestType).where(
            models.RequestType.id == request.request_type_id
        )
    )
    history = db.execute(
        select(models.RequestHistory)
        .where(models.RequestHistory.request_id == request.id)
        .order_by(models.RequestHistory.occurred_at.desc())
    ).scalars().all()

    return RequestDetailItem(
        id=request.id,
        request_type=request_type.name if request_type else None,
        status=request.status,
        submitted_at=request.submitted_at,
        comment=request.student_comment,
        file=request.student_file,
        history=[
            RequestHistoryItem.from_attributes(h) for h in history
        ],
    )


@router.post("/requests", response_model=CreateRequestResponse, status_code=201)
async def create_request(
    request: Request,
    request_type_id: int = Form(...),
    comment: str | None = Form(None),
    file: UploadFile | None = File(None),
    identity: Identity = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Submit a request: create the request (status «Принята в работу»), a
    history record and a notification to the student. Expelled students are
    forbidden."""
    student = _get_student(db, identity)
    if student.status == "Отчислен":
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN, detail="expelled students cannot apply"
        )

    request_type = db.scalar(
        select(models.RequestType).where(
            models.RequestType.id == request_type_id
        )
    )
    if request_type is None:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND, detail="request_type not found"
        )

    # Persist the uploaded file and remember its name (UNIQUE-ish storage).
    filename = None
    if file is not None:
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        ext = os.path.splitext(file.filename or "upload")[1]
        filename = f"{uuid4().hex}{ext}"
        dest = UPLOAD_DIR / filename
        with open(dest, "wb") as f:
            f.write(file.read())

    notification_type = db.scalar(select(models.NotificationType.id))
    if notification_type is None:
        # notification_type_id is NOT NULL; bootstrap a default if the seed
        # never created one.
        db.add(models.NotificationType(name="Заявка"))
        db.flush()
        notification_type = db.scalar(select(models.NotificationType.id))

    try:
        new_request = models.Request(
            student_id=student.student_id,
            request_type_id=request_type_id,
            status="Прянта в работу",
            student_comment=comment,
            student_file=filename,
        )
        db.add(new_request)
        db.flush()  # gives request.id

        db.add(
            models.RequestHistory(
                request_id=new_request.id,
                employee_id=None,
                status="Прянта в работу",
                employee_comment=comment,
            )
        )
        db.add(
            models.Notification(
                student_id=student.student_id,
                notification_type_id=notification_type,
                text=f"Заявка №{new_request.id} подана",
            )
        )
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=HTTP_409_CONFLICT, detail="could not save request"
        )

    return CreateRequestResponse(id=new_request.id, status="Прянта в работу")


@router.patch("/me/email", response_model=ProfileInfo)
def update_email(
    email: str = Form(...),
    identity: Identity = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Set the student's personal email (409 on uq_student_email conflict)."""
    student = _get_student(db, identity)
    student.email = email
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=HTTP_409_CONFLICT, detail="email is already taken"
        )
    return ProfileInfo.from_attributes(student)


@router.patch("/me/phone", response_model=ProfileInfo)
def update_phone(
    phone: str = Form(...),
    identity: Identity = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Set the student's phone (409 on uq_student_phone conflict)."""
    student = _get_student(db, identity)
    student.phone_number = phone
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=HTTP_409_CONFLICT, detail="phone is already taken"
        )
    return ProfileInfo.from_attributes(student)


@router.get("/schedule", response_model=ScheduleResponse)
def schedule(
    from_: datetime | None = Query(None, alias="from"),
    to: datetime | None = Query(None, alias="to"),
    identity: Identity = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Classes for the student's group within [from, to]. For a
    «Пернесённое» class the original class id is returned so the client can
    link to it."""
    student = _get_student(db, identity)

    stmt = (
        select(
            models.ClassSession.id,
            models.ClassSession.start_at,
            models.ClassSession.end_at,
            models.Classroom.building,
            models.Classroom.number,
            models.Subject.name,
            models.Teacher.last_name,
            models.Teacher.first_name,
            models.Teacher.middle_name,
            models.ClassSession.class_type,
            models.ClassSession.status,
            models.ClassSession.original_class_id,
        )
        .select_from(models.ClassSession)
        .join(
            models.ClassGroup,
            models.ClassSession.id == models.ClassGroup.class_id,
        )
        .outerjoin(models.Classroom)
        .join(models.Subject)
        .join(models.Teacher)
        .where(models.ClassGroup.group_id == student.group_id)
        .order_by(models.ClassSession.start_at)
    )
    if from_ is not None:
        stmt = stmt.where(models.ClassSession.start_at >= from_)
    if to is not None:
        stmt = stmt.where(models.ClassSession.end_at <= to)

    items = []
    for (
        cid,
        start_at,
        end_at,
        building,
        number,
        subject,
        t_last,
        t_first,
        t_middle,
        class_type,
        status,
        original_id,
    ) in db.execute(stmt).all():
        teacher_parts = [p for p in (t_last, t_first, t_middle) if p]
        items.append(
            ScheduleItem(
                id=cid,
                start_at=start_at,
                end_at=end_at,
                classroom=f"{building} {number}".strip() if building else None,
                subject=subject,
                teacher=" ".join(teacher_parts),
                class_type=class_type,
                status=status,
                original_id=original_id,
            )
        )
    return ScheduleResponse(classes=items)
