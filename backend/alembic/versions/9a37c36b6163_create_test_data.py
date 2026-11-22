"""Create test data

Revision ID: 9a37c36b6163
Revises: 9391b464bf67
Create Date: 2026-11-22 11:29:28.847300

Тестовые данные. Все даты считаются от дня применения миграции:
  * расписание (schedule_lessons) — на 4 недели назад и 2 недели вперёд
    (воскресенья выходные);
  * посещаемость проставлена только для прошедших занятий, будущие занятия
    остаются без записи (-> "upcoming" считается на лету);
  * у всех тестовых студентов пароль: password123

"""

import random
from datetime import date, datetime, time, timedelta
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from app.utils import encode

# revision identifiers, used by Alembic.
revision: str = "9a37c36b6163"
down_revision: Union[str, Sequence[str], None] = "9391b464bf67"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# общий пароль тестовых студентов (хэшируется через app.utils.encode)
TEST_PASSWORD = "password123"
LOGIN_DOMAIN = "example.net"

DAYS_BACK = 28
DAYS_FORWARD = 13  # сегодня + 13 дней = две недели вперёд

# ---------- типы для bulk_insert (имена enum совпадают с первой миграцией) ----------
I, S, T, B = sa.Integer(), sa.String(), sa.Text(), sa.Boolean()
D, DT, TM, N = sa.Date(), sa.DateTime(), sa.Time(), sa.Numeric(6, 2)
SEX = sa.Enum("male", "female", name="sex_enum")
LTYPE = sa.Enum("budget", "target", "paid", name="learning_type_enum")
SSTATUS = sa.Enum(
    "active", "expelled", "graduate", "academic_leave", name="student_status_enum"
)
FORM = sa.Enum("full_time", "part_time", "extramural", name="form_obucheniya_enum")
LKIND = sa.Enum("lecture", "practice", "lab", name="lesson_kind_enum")
GPTYPE = sa.Enum("credit", "exam", name="group_predmet_type_enum")
DLKIND = sa.Enum("lecture", "practice", name="discipline_lesson_kind_enum")
ASTATUS = sa.Enum("attended", "missed", name="attendance_status_enum")
SKEY = sa.Enum(
    "current",
    "attendance",
    "semester",
    "labor",
    "achievements",
    "additional",
    name="score_part_key_enum",
)
UTYPE = sa.Enum(
    "news",
    "deadline",
    "schedule_change",
    "request_status",
    "system",
    name="uvedomlenie_type_enum",
)
UPRIO = sa.Enum("low", "normal", "high", name="uvedomlenie_priority_enum")
ZSTATUS = sa.Enum("new", "done", "rejected", "archive", name="zayavleniya_status_enum")


def tbl(table_name: str, /, **cols) -> sa.TableClause:
    return sa.table(table_name, *[sa.column(k, v) for k, v in cols.items()])


# ---------- справочные данные ----------
GROUPS = [
    (
        1,
        "ИКБО-11-24",
        3,
        "Институт информационных технологий",
        "Кафедра инструментального и прикладного программного обеспечения",
        "09.03.04 Программная инженерия",
        "full_time",
    ),
    (
        2,
        "ИКБО-12-24",
        3,
        "Институт информационных технологий",
        "Кафедра вычислительной техники",
        "09.03.01 Информатика и вычислительная техника",
        "full_time",
    ),
]

# (id, login, имя, отчество, фамилия, пол, тип обучения, дата рождения, группа, вероятность посещения, "сила")
STUDENTS = [
    (
        1,
        "ivanov.ia",
        "Иван",
        "Андреевич",
        "Иванов",
        "male",
        "budget",
        date(2005, 3, 14),
        1,
        0.95,
        0.90,
    ),
    (
        2,
        "petrova.ms",
        "Мария",
        "Сергеевна",
        "Петрова",
        "female",
        "budget",
        date(2005, 7, 2),
        1,
        0.90,
        0.85,
    ),
    (
        3,
        "smirnov.ad",
        "Алексей",
        "Дмитриевич",
        "Смирнов",
        "male",
        "paid",
        date(2004, 11, 25),
        1,
        0.60,
        0.45,
    ),
    (
        4,
        "kozlova.eo",
        "Екатерина",
        "Олеговна",
        "Козлова",
        "female",
        "target",
        date(2005, 1, 30),
        1,
        0.85,
        0.75,
    ),
    (
        5,
        "novikov.dp",
        "Дмитрий",
        "Павлович",
        "Новиков",
        "male",
        "budget",
        date(2005, 5, 9),
        1,
        0.80,
        0.65,
    ),
    (
        6,
        "morozova.ai",
        "Анна",
        "Игоревна",
        "Морозова",
        "female",
        "paid",
        date(2005, 9, 18),
        1,
        0.90,
        0.80,
    ),
    (
        7,
        "volkov.na",
        "Никита",
        "Алексеевич",
        "Волков",
        "male",
        "budget",
        date(2005, 2, 21),
        2,
        0.70,
        0.55,
    ),
    (
        8,
        "sokolova.ov",
        "Ольга",
        "Владимировна",
        "Соколова",
        "female",
        "budget",
        date(2005, 6, 11),
        2,
        0.95,
        0.95,
    ),
    (
        9,
        "lebedev.am",
        "Артём",
        "Михайлович",
        "Лебедев",
        "male",
        "target",
        date(2004, 12, 3),
        2,
        0.85,
        0.70,
    ),
    (
        10,
        "kuznetsova.sr",
        "София",
        "Романовна",
        "Кузнецова",
        "female",
        "paid",
        date(2005, 4, 27),
        2,
        0.75,
        0.60,
    ),
]

TEACHERS = [
    (1, "Сергей", "Николаевич", "Громов"),
    (2, "Елена", "Викторовна", "Белова"),
    (3, "Андрей", "Петрович", "Орлов"),
    (4, "Татьяна", "Ивановна", "Фролова"),
    (5, "Марина", "Алексеевна", "Крылова"),
    (6, "Павел", "Геннадьевич", "Зимин"),
]

# (id, название, преподаватель лекций, преподаватель практик/лаб, тип отчётности)
PREDMETS = [
    (1, "Математический анализ", 1, 2, "exam"),
    (2, "Основы программирования", 3, 3, "exam"),
    (3, "Базы данных", 4, 4, "exam"),
    (4, "Физика", 5, 5, "credit"),
    (5, "Английский язык", 6, 6, "credit"),
    (6, "Операционные системы", 3, 4, "credit"),
]
PREDMET_BY_ID = {p[0]: p for p in PREDMETS}

SLOTS = [
    (time(9, 0), time(10, 30)),
    (time(10, 40), time(12, 10)),
    (time(12, 40), time(14, 10)),
    (time(14, 20), time(15, 50)),
]

# Недельный шаблон: weekday (0 = пн) -> [(слот, предмет, вид, аудитория, корпус)]
WEEK = {
    1: {
        0: [
            (0, 1, "lecture", "А-212", "В-78"),
            (1, 2, "lab", "Л-308", "В-78"),
            (2, 5, "practice", "Б-105", "С-20"),
        ],
        1: [
            (1, 3, "lecture", "А-212", "В-78"),
            (2, 6, "practice", "Л-210", "В-78"),
            (3, 4, "lab", "Ф-14", "С-20"),
        ],
        2: [(0, 2, "lecture", "А-212", "В-78"), (1, 1, "practice", "Б-201", "С-20")],
        3: [
            (0, 4, "lecture", "А-310", "В-78"),
            (1, 3, "lab", "Л-308", "В-78"),
            (2, 5, "practice", "Б-105", "С-20"),
        ],
        4: [
            (1, 6, "lecture", "А-212", "В-78"),
            (2, 2, "practice", "Л-210", "В-78"),
            (3, 1, "practice", "Б-201", "С-20"),
        ],
        5: [(0, 3, "practice", "Л-308", "В-78")],
    },
    2: {
        0: [(1, 3, "lecture", "А-310", "В-78"), (2, 1, "practice", "Б-202", "С-20")],
        1: [
            (0, 1, "lecture", "А-310", "В-78"),
            (1, 5, "practice", "Б-106", "С-20"),
            (2, 2, "lab", "Л-309", "В-78"),
        ],
        2: [
            (1, 4, "lecture", "А-310", "В-78"),
            (2, 6, "practice", "Л-211", "В-78"),
            (3, 3, "lab", "Л-309", "В-78"),
        ],
        3: [(0, 2, "lecture", "А-310", "В-78"), (1, 1, "practice", "Б-202", "С-20")],
        4: [
            (0, 6, "lecture", "А-310", "В-78"),
            (1, 4, "lab", "Ф-15", "С-20"),
            (2, 5, "practice", "Б-106", "С-20"),
        ],
        5: [(0, 2, "practice", "Л-309", "В-78")],
    },
}

SCORE_LABELS = {
    "current": ("Текущий контроль", 40),
    "attendance": ("Посещаемость", 20),
    "semester": ("Семестровая работа", 30),
    "labor": ("Лабораторные работы", 20),
    "achievements": ("Достижения", 10),
    "additional": ("Дополнительные баллы", 10),
}  # сумма максимумов = 130


def gp_id(group_id: int, predmet_id: int) -> int:
    return (group_id - 1) * len(PREDMETS) + predmet_id


def upgrade() -> None:
    """Upgrade schema."""
    rng = random.Random(2026)  # детерминированные "случайные" данные
    now = datetime.now().replace(microsecond=0)
    today = now.date()
    password_hash = encode(TEST_PASSWORD)

    # ===== группы, студенты =====
    op.bulk_insert(
        tbl(
            "groups",
            id=I,
            name=S,
            course=I,
            form_podrazd=S,
            vip_podrazd=S,
            napravlenie_podgotovki=S,
            form_obucheniya=FORM,
        ),
        [
            dict(
                id=g[0],
                name=g[1],
                course=g[2],
                form_podrazd=g[3],
                vip_podrazd=g[4],
                napravlenie_podgotovki=g[5],
                form_obucheniya=g[6],
            )
            for g in GROUPS
        ],
    )

    op.bulk_insert(
        tbl(
            "students",
            id=I,
            login=S,
            password_hashed=S,
            personal_email=S,
            student_card_number=S,
            phone_number=S,
            date_of_birth=D,
            sex=SEX,
            learning_type=LTYPE,
            first_name=S,
            middle_name=S,
            last_name=S,
            status=SSTATUS,
            created_at=DT,
            updated_at=DT,
        ),
        [
            dict(
                id=s[0],
                login=f"{s[1]}@{LOGIN_DOMAIN}",
                password_hashed=password_hash,
                personal_email=f"{s[1].replace('.', '_')}@example.com",
                student_card_number=f"24И{s[0]:04d}",
                phone_number=f"+7916000{s[0]:04d}",
                date_of_birth=s[7],
                sex=s[5],
                learning_type=s[6],
                first_name=s[2],
                middle_name=s[3],
                last_name=s[4],
                status="active",
                created_at=now - timedelta(days=90),
                updated_at=now - timedelta(days=90),
            )
            for s in STUDENTS
        ],
    )

    op.bulk_insert(
        tbl("students_groups", student_id=I, group_id=I),
        [dict(student_id=s[0], group_id=s[8]) for s in STUDENTS],
    )

    # ===== семестр, преподаватели, предметы =====
    op.bulk_insert(
        tbl("semesters", id=I, name=S, start_date=D, end_date=D),
        [
            dict(
                id=1,
                name="Осенний семестр 2026/2027",
                start_date=today - timedelta(days=DAYS_BACK + 52),
                end_date=today + timedelta(days=DAYS_FORWARD + 56),
            )
        ],
    )
    op.bulk_insert(
        tbl("teachers", id=I, first_name=S, middle_name=S, last_name=S),
        [
            dict(id=t[0], first_name=t[1], middle_name=t[2], last_name=t[3])
            for t in TEACHERS
        ],
    )
    op.bulk_insert(
        tbl("predmet", id=I, name=S), [dict(id=p[0], name=p[1]) for p in PREDMETS]
    )

    gp_rows = [
        dict(
            id=gp_id(g[0], p[0]),
            group_id=g[0],
            predmet_id=p[0],
            semester_id=1,
            type=p[4],
            max_score=130,
            pass_score=40,
        )
        for g in GROUPS
        for p in PREDMETS
    ]
    op.bulk_insert(
        tbl(
            "group_predmet",
            id=I,
            group_id=I,
            predmet_id=I,
            semester_id=I,
            type=GPTYPE,
            max_score=I,
            pass_score=I,
        ),
        gp_rows,
    )

    # ===== расписание + занятия дисциплин =====
    schedule_rows, dl_rows = [], []
    past_lessons = []  # (lesson_id, group_id, group_predmet_id)
    future_count = {1: 0, 2: 0}
    for offset in range(-DAYS_BACK, DAYS_FORWARD + 1):
        d = today + timedelta(days=offset)
        if d.weekday() == 6:  # воскресенье
            continue
        for g in GROUPS:
            gid = g[0]
            for slot, pid, kind, room, building in WEEK[gid].get(d.weekday(), []):
                _, _, lect_t, pract_t, _ = PREDMET_BY_ID[pid]
                cancelled = False
                if offset >= 0:
                    future_count[gid] += 1
                    cancelled = gid == 1 and future_count[gid] == 5
                start, end = SLOTS[slot]
                schedule_rows.append(
                    dict(
                        id=len(schedule_rows) + 1,
                        group_id=gid,
                        predmet_id=pid,
                        teacher_id=lect_t if kind == "lecture" else pract_t,
                        date=d,
                        start_time=start,
                        end_time=end,
                        kind=kind,
                        room=room,
                        building=building,
                        is_cancelled=cancelled,
                    )
                )
                if cancelled:
                    continue
                lesson_id = len(dl_rows) + 1
                dl_rows.append(
                    dict(
                        id=lesson_id,
                        group_predmet_id=gp_id(gid, pid),
                        date=datetime.combine(d, start),
                        kind="lecture" if kind == "lecture" else "practice",
                    )
                )
                if d < today:
                    past_lessons.append((lesson_id, gid, gp_id(gid, pid)))

    op.bulk_insert(
        tbl(
            "schedule_lessons",
            id=I,
            group_id=I,
            predmet_id=I,
            teacher_id=I,
            date=D,
            start_time=TM,
            end_time=TM,
            kind=LKIND,
            room=S,
            building=S,
            is_cancelled=B,
        ),
        schedule_rows,
    )
    op.bulk_insert(
        tbl("discipline_lessons", id=I, group_predmet_id=I, date=DT, kind=DLKIND),
        dl_rows,
    )

    # ===== посещаемость (только прошедшие занятия) =====
    attendance_rows = []
    attended = {}  # (student_id, group_predmet_id) -> посещено
    total_past = {}  # group_predmet_id -> прошедших занятий
    for lesson_id, gid, gpid in past_lessons:
        total_past[gpid] = total_past.get(gpid, 0) + 1
        for s in STUDENTS:
            if s[8] != gid:
                continue
            ok = rng.random() < s[9]
            attendance_rows.append(
                dict(
                    lesson_id=lesson_id,
                    student_id=s[0],
                    status="attended" if ok else "missed",
                )
            )
            if ok:
                attended[(s[0], gpid)] = attended.get((s[0], gpid), 0) + 1
    op.bulk_insert(
        tbl("lesson_attendance", lesson_id=I, student_id=I, status=ASTATUS),
        attendance_rows,
    )

    # ===== баллы =====
    score_rows = []
    for s in STUDENTS:
        for p in PREDMETS:
            gpid = gp_id(s[8], p[0])
            for key, (label, max_) in SCORE_LABELS.items():
                if key == "attendance":
                    total = total_past.get(gpid, 0)
                    score = (
                        round(attended.get((s[0], gpid), 0) / total * max_, 2)
                        if total
                        else 0
                    )
                elif key == "semester":
                    score = round(max_ * s[10] * rng.uniform(0.2, 0.8), 2)
                else:
                    score = round(max_ * s[10] * rng.uniform(0.4, 1.0), 2)
                score_rows.append(
                    dict(
                        student_id=s[0],
                        group_predmet_id=gpid,
                        key=key,
                        label=label,
                        score=min(score, max_),
                        max=max_,
                    )
                )
    op.bulk_insert(
        tbl(
            "score_parts",
            student_id=I,
            group_predmet_id=I,
            key=SKEY,
            label=S,
            score=N,
            max=I,
        ),
        score_rows,
    )

    # ===== академические задолженности =====
    op.bulk_insert(
        tbl(
            "academ_zadolhenosti",
            id=I,
            user_id=I,
            predmet_id=I,
            srok_sdaci=D,
            semester_id=I,
            closed_at=DT,
        ),
        [
            dict(
                id=1,
                user_id=3,
                predmet_id=4,
                srok_sdaci=today + timedelta(days=10),
                semester_id=1,
                closed_at=None,
            ),
            dict(
                id=2,
                user_id=7,
                predmet_id=1,
                srok_sdaci=today + timedelta(days=5),
                semester_id=1,
                closed_at=None,
            ),
            dict(
                id=3,
                user_id=3,
                predmet_id=2,
                srok_sdaci=today - timedelta(days=20),
                semester_id=1,
                closed_at=now - timedelta(days=15),
            ),
        ],
    )

    # ===== новости =====
    news = [
        (
            "Открыта регистрация на студенческую научную конференцию",
            "Приём заявок на участие открыт до конца месяца. Подробности на сайте института.",
            1,
        ),
        (
            "График работы библиотеки в праздничные дни",
            "В период праздников библиотека работает по сокращённому графику.",
            3,
        ),
        (
            "Набор в волонтёрский отряд университета",
            "Приглашаем студентов всех курсов принять участие в мероприятиях университета.",
            5,
        ),
        (
            "Стипендиальная комиссия: сроки подачи документов",
            "Документы на повышенную стипендию принимаются до конца недели.",
            7,
        ),
        (
            "Хакатон «Цифровой кампус»",
            "Соревнование для студентов направлений ИТ. Призовой фонд и стажировки.",
            10,
        ),
    ]
    op.bulk_insert(
        tbl("news", id=I, name=S, description=T, created_at=DT),
        [
            dict(
                id=i + 1,
                name=n[0],
                description=n[1],
                created_at=now - timedelta(days=n[2]),
            )
            for i, n in enumerate(news)
        ],
    )

    # ===== уведомления =====
    uved = [
        (
            1,
            "Открыта регистрация на конференцию",
            "Подробности в разделе новостей.",
            "news",
            "normal",
            "/news/1",
            1,
        ),
        (
            2,
            "Приближается срок сдачи задолженности",
            "Не забудьте сдать долг в срок.",
            "deadline",
            "high",
            "/debts",
            1,
        ),
        (
            3,
            "Изменение в расписании",
            "Одно из занятий отменено, проверьте расписание.",
            "schedule_change",
            "high",
            "/schedule",
            0,
        ),
        (
            4,
            "Заявление обработано",
            "Ваше заявление рассмотрено, ответ доступен в личном кабинете.",
            "request_status",
            "normal",
            "/requests",
            2,
        ),
        (
            5,
            "Плановые технические работы",
            "В ночь на воскресенье портал будет недоступен.",
            "system",
            "low",
            None,
            3,
        ),
        (
            6,
            "Сдача лабораторной работы по базам данных",
            "Крайний срок — в конце недели.",
            "deadline",
            "normal",
            "/schedule",
            0,
        ),
        (
            7,
            "Стипендиальная комиссия",
            "Проверьте сроки подачи документов.",
            "news",
            "normal",
            "/news/4",
            2,
        ),
    ]
    op.bulk_insert(
        tbl(
            "uvedomlenie",
            id=I,
            name=S,
            description=T,
            created_at=DT,
            type=UTYPE,
            priority=UPRIO,
            link=S,
        ),
        [
            dict(
                id=u[0],
                name=u[1],
                description=u[2],
                created_at=now - timedelta(days=u[6]),
                type=u[3],
                priority=u[4],
                link=u[5],
            )
            for u in uved
        ],
    )
    all_ids = [s[0] for s in STUDENTS]
    group1 = [s[0] for s in STUDENTS if s[8] == 1]
    recipients = {
        1: all_ids,
        2: [3, 7],
        3: group1,
        4: [2],
        5: all_ids,
        6: group1,
        7: all_ids,
    }
    op.bulk_insert(
        tbl("students_uvedomlenie", uvedomlenie_id=I, user_id=I, is_read=B),
        [
            dict(uvedomlenie_id=uid, user_id=sid, is_read=rng.random() < 0.4)
            for uid, sids in recipients.items()
            for sid in sids
        ],
    )

    # ===== заявления =====
    op.bulk_insert(
        tbl("zayavleniya_type", id=I, name=S, is_active=B),
        [
            dict(id=1, name="Справка об обучении", is_active=True),
            dict(id=2, name="Справка в военкомат", is_active=True),
            dict(id=3, name="Заявление на академический отпуск", is_active=True),
            dict(id=4, name="Заявление на материальную помощь", is_active=True),
            dict(id=5, name="Заявление на смену группы", is_active=False),
        ],
    )
    # (user, тип, дней назад создано, дней назад обновлено или None, статус, ответ)
    zay = [
        (1, 1, 1, None, "new", ""),
        (2, 1, 3, 2, "done", "Справка готова, можете получить в деканате"),
        (3, 4, 10, 7, "done", "Материальная помощь одобрена, выплата в ближайшие дни."),
        (
            4,
            2,
            12,
            9,
            "rejected",
            "Отказано: необходимо приложить копию приписного свидетельства.",
        ),
        (5, 1, 30, 28, "archive", "Справка выдана."),
        (7, 3, 2, None, "new", ""),
        (8, 1, 5, 4, "done", "Справка готова, можно получить в деканате."),
    ]
    zay_rows = []
    for i, z in enumerate(zay, start=1):
        created = now - timedelta(days=z[2])
        zay_rows.append(
            dict(
                id=i,
                number=f"{today.year}-{i:06d}",
                user_id=z[0],
                zayavleniya_type_id=z[1],
                created_at=created,
                latest_update=created if z[3] is None else now - timedelta(days=z[3]),
                status=z[4],
                answer=z[5],
            )
        )
    op.bulk_insert(
        tbl(
            "zayavleniya",
            id=I,
            number=S,
            user_id=I,
            zayavleniya_type_id=I,
            created_at=DT,
            latest_update=DT,
            status=ZSTATUS,
            answer=T,
        ),
        zay_rows,
    )

    # В PostgreSQL после вставки явных id нужно сдвинуть счётчики автоинкремента
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        for table in (
            "students",
            "groups",
            "semesters",
            "teachers",
            "predmet",
            "group_predmet",
            "schedule_lessons",
            "discipline_lessons",
            "academ_zadolhenosti",
            "news",
            "uvedomlenie",
            "zayavleniya_type",
            "zayavleniya",
        ):
            op.execute(
                sa.text(
                    f"SELECT setval(pg_get_serial_sequence('{table}', 'id'), "
                    f"(SELECT MAX(id) FROM {table}))"
                )
            )


def downgrade() -> None:
    """Downgrade schema: удаляет только тестовые данные (по известным id)."""
    students = "(" + ",".join(str(s[0]) for s in STUDENTS) + ")"
    groups = "(" + ",".join(str(g[0]) for g in GROUPS) + ")"
    gps = "(" + ",".join(str(gp_id(g[0], p[0])) for g in GROUPS for p in PREDMETS) + ")"

    statements = [
        f"DELETE FROM lesson_attendance WHERE student_id IN {students}",
        f"DELETE FROM discipline_lessons WHERE group_predmet_id IN {gps}",
        f"DELETE FROM score_parts WHERE student_id IN {students}",
        f"DELETE FROM students_uvedomlenie WHERE user_id IN {students}",
        f"DELETE FROM zayavleniya WHERE user_id IN {students}",
        f"DELETE FROM academ_zadolhenosti WHERE user_id IN {students}",
        f"DELETE FROM students_groups WHERE student_id IN {students}",
        f"DELETE FROM schedule_lessons WHERE group_id IN {groups}",
        f"DELETE FROM group_predmet WHERE id IN {gps}",
        f"DELETE FROM students WHERE id IN {students}",
        f"DELETE FROM groups WHERE id IN {groups}",
        "DELETE FROM uvedomlenie WHERE id BETWEEN 1 AND 7",
        "DELETE FROM news WHERE id BETWEEN 1 AND 5",
        "DELETE FROM zayavleniya_type WHERE id BETWEEN 1 AND 5",
        "DELETE FROM teachers WHERE id BETWEEN 1 AND 6",
        "DELETE FROM predmet WHERE id BETWEEN 1 AND 6",
        "DELETE FROM semesters WHERE id = 1",
    ]
    for stmt in statements:
        op.execute(sa.text(stmt))
