from datetime import date, datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, EmailStr


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    id: int


class StudentOut(BaseModel):
    id: int
    fio: str
    login: EmailStr
    email: EmailStr
    phone: str
    studentCardNumber: str
    birth_date: date
    gender: str
    learningType: str
    status: str
    group: str
    course: int
    faculty: str
    chair: str
    department: str
    study_form: str


class ChangePasswordIn(BaseModel):
    current_password: str
    new_password: str


class ChangeMailIn(BaseModel):
    current_password: str
    personal_email: EmailStr


class ChangePhoneIn(BaseModel):
    current_password: str
    phone_number: str


class ScheduleLessonOut(BaseModel):
    id: str
    date: date
    startTime: str  # "HH:mm"
    endTime: str  # "HH:mm"
    subject: str
    kind: Literal["lecture", "practice", "lab"]
    teacher: str  # "Фамилия И.О."
    room: str
    building: Optional[str] = None
    isCancelled: bool


class ScheduleOut(BaseModel):
    weekStart: date
    weekNumber: int
    parity: Literal["odd", "even"]
    lessons: List[ScheduleLessonOut]


class ScorePartOut(BaseModel):
    key: Literal[
        "current", "attendance", "semester", "labor", "achievements", "additional"
    ]
    label: str
    score: float
    max: int


class LessonOut(BaseModel):
    id: str
    date: datetime
    kind: Literal["lecture", "practice"]
    status: Literal["attended", "missed", "upcoming", "unmarked"]


class DisciplineOut(BaseModel):
    id: str
    name: str
    type: Literal["credit", "exam"]
    score: float
    maxScore: int
    passScore: int
    pointsPerVisit: float
    remainingVisits: int


class DisciplineDetailOut(DisciplineOut):
    scoreParts: List[ScorePartOut]
    lessons: List[LessonOut]


class ApplicationOut(BaseModel):
    id: str
    number: str
    createdAt: datetime
    updatedAt: datetime
    type: str
    status: Literal["new", "done", "rejected", "archive"]
    response: str


class ApplicationCreate(BaseModel):
    type: str


class NotificationOut(BaseModel):
    id: str
    title: str
    message: str
    createdAt: datetime
    read: bool


class AcademicDebtsOut(BaseModel):
    id: int
    subject: str
    deadline: date


class NewsOut(BaseModel):
    id: int
    title: str
    text: str
    date: datetime
