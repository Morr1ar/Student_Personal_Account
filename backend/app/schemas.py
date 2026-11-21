from datetime import date, datetime, timezone
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr


class LoginRequest(BaseModel):
    login: str
    password: str
    # role_id для второго шага, когда у аккаунта несколько активных ролей
    role: Optional[int] = None


class RoleInfo(BaseModel):
    id: int
    name: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: Optional[int] = None
    role_name: Optional[str] = None


class TokenData(BaseModel):
    # instance fields, populated from the JWT payload
    id: Optional[int] = None
    role: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)


class RoleList(BaseModel):
    roles: list[RoleInfo]


class IdentityResponse(BaseModel):
    login_id: int
    role: int
    role_name: str


class EducationInfo(BaseModel):
    forming_unit: str
    issuing_unit: str
    direction: str
    form_of_study: str
    target_admission: bool

    model_config = ConfigDict(from_attributes=True)


class ProfileInfo(BaseModel):
    full_name: str
    group: str
    course: Optional[int]
    status: str
    login: str
    account_number: str
    age: int
    birth_date: date
    sex: str
    phone: Optional[str]
    email: str
    learning_type: str
    education: EducationInfo

    model_config = ConfigDict(from_attributes=True)


class RetakeItem(BaseModel):
    attempt_number: int
    date: date
    result: str
    teacher_id: Optional[int]


class DebtItem(BaseModel):
    subject: str
    control_form: str
    semester_year: int
    semester_number: int
    status: str
    planned_conversion_date: date
    retakes: list[RetakeItem] = []

    model_config = ConfigDict(from_attributes=True)


class DebtsResponse(BaseModel):
    debts: list[DebtItem] = []


class NotificationItem(BaseModel):
    id: int
    text: str
    type: str
    created_at: datetime
    read_at: Optional[datetime]
    announcement_title: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class NotificationsResponse(BaseModel):
    notifications: list[NotificationItem] = []
    unread_count: int = 0


class ReadNotificationResponse(BaseModel):
    id: int
    read_at: Optional[datetime]


class ReadAllResponse(BaseModel):
    read_count: int


class AdminRegisterRequest(BaseModel):
    # login_data.login stores the email; password is hashed via utils.py (argon2).
    # Optional: only needed to bootstrap a login that does not exist yet.
    login: EmailStr
    password: Optional[str] = None


class TeacherRegisterRequest(BaseModel):
    login: EmailStr
    password: Optional[str] = None
    last_name: str
    first_name: str
    middle_name: Optional[str] = None
    birth_date: date
    email: str


class StudentRegisterRequest(BaseModel):
    # login/password follow the same login_data logic as the other endpoints
    login: EmailStr
    password: Optional[str] = None
    last_name: str
    first_name: str
    middle_name: Optional[str] = None
    sex: str                      # CHECK 'М' | 'Ж'
    phone_number: Optional[str] = None
    email: str                    # UNIQUE
    birth_date: date
    group_id: int                 # FK -> study_group.id
    account_number: str           # UNIQUE
    status: str = "Учения"        # CHECK; server_default in the model
    learning_type: str            # CHECK 'Платный'|'Бесплатный'|'Целевое'
    # created_at is set by the model server_default; not a request field


class StudyInfoRequest(BaseModel):
    # CHECK form_of_study IN ('Очные', 'Очно-заочная', 'Заочная')
    forming_unit: str
    issuing_unit: str
    specialty: str
    form_of_study: str


class StudyGroupRequest(BaseModel):
    direction_id: int                 # FK -> direction.id
    study_info_id: int                # FK -> study_info.id
    program_code: str
    number: int                       # CHECK 1..99
    admission_year: int


class DirectionRequest(BaseModel):
    faculty_id: int                 # FK -> faculty.id
    code: str                       # UNIQUE
    name: str


class FacultyRequest(BaseModel):
    name: str                       # UNIQUE


class DepartmentRequest(BaseModel):
    head_id: Optional[int] = None   # FK -> teacher.teacher_id, optional
    faculty_id: int                 # FK -> faculty.id
    name: str
    abbreviation: str               # UNIQUE


class SubjectRequest(BaseModel):
    name: str
    department_id: int              # FK -> department.id


class JobTitleRequest(BaseModel):
    name: str                       # UNIQUE


class SemesterRequest(BaseModel):
    academic_year: int
    number: int                     # CHECK 1..2
    start_date: date                # CHECK end_date > start_date
    end_date: date


class StudyPlanRequest(BaseModel):
    direction_id: int               # FK -> direction.id
    subject_id: int                 # FK -> subject.id
    admission_year: int
    semester_number: int            # CHECK 1..12
    control_form: str               # CHECK 'Экзамен'|'Зачет'|'Курсовая'
    lecture_hours: Optional[int] = None   # server_default 0
    practice_hours: Optional[int] = None
    lab_hours: Optional[int] = None
    total_hours: Optional[int] = 0


class ClassroomRequest(BaseModel):
    building: str
    number: str                     # CHECK building, number UNIQUE together
    capacity: int                   # CHECK > 0


class EmployeeRequest(BaseModel):
    last_name: str
    first_name: str
    middle_name: Optional[str] = None
    position: str
    email: str                      # UNIQUE


class RequestTypeRequest(BaseModel):
    name: str                       # UNIQUE


class NotificationTypeRequest(BaseModel):
    name: str                       # UNIQUE


class StudentStatusRequest(BaseModel):
    status: str                       # 'Учения'|'Академ'|'Отчислен'|'Выпускник'


class StudentGroupRequest(BaseModel):
    group_id: int                     # FK -> study_group.id


class DepartmentHeadRequest(BaseModel):
    teacher_id: int                   # FK -> teacher.teacher_id


class TeacherLinkRequest(BaseModel):
    department_id: int                # FK -> department.id
    job_title_id: int                 # FK -> job_title.id


class UserRoleRequest(BaseModel):
    role_id: int
    is_active: bool


class ResetPasswordRequest(BaseModel):
    password: str


class ChangePasswordRequest(BaseModel):
    # Password change requires the current password first, then the new one.
    prev_pswd: str
    new_pswd: str


# --------------------------------------------------------------------------- #
#  Student self-service API (announcements, requests, schedule)                #
# --------------------------------------------------------------------------- #
class AnnouncementItem(BaseModel):
    id: int
    title: str
    body: str
    recipient: str
    published_at: datetime
    valid_until: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)


class AnnouncementsResponse(BaseModel):
    announcements: list[AnnouncementItem] = []


class RequestTypeItem(BaseModel):
    id: int
    name: str


class RequestTypesResponse(BaseModel):
    request_types: list[RequestTypeItem] = []


class RequestItem(BaseModel):
    # listing row: number(id), submit date, last change date, type, status, response
    number: int
    submitted_at: datetime
    last_occurred_at: Optional[datetime] = None
    type: str
    status: str
    response: Optional[str] = None


class RequestsResponse(BaseModel):
    requests: list[RequestItem] = []


class RequestHistoryItem(BaseModel):
    id: int
    occurred_at: datetime
    status: str
    employee_comment: Optional[str] = None
    employee_id: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)


class RequestDetailItem(BaseModel):
    id: int
    request_type: str
    status: str
    submitted_at: datetime
    comment: Optional[str] = None
    file: Optional[str] = None
    history: list[RequestHistoryItem] = []


class CreateRequestResponse(BaseModel):
    id: int
    status: str


class ScheduleItem(BaseModel):
    id: int
    start_at: datetime
    end_at: datetime
    classroom: Optional[str] = None
    subject: str
    teacher: str
    class_type: str
    status: str
    original_id: Optional[int] = None


class ScheduleResponse(BaseModel):
    classes: list[ScheduleItem] = []
