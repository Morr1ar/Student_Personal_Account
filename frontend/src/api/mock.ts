// ВСЕ фейковые данные проекта лежат здесь и только здесь.
// Когда бэкенд будет готов, этот файл можно удалить вместе с USE_MOCK.
import { ApiError } from './http';
import type { LoginCredentials, TokenResponse } from '../types/auth';
import type { StudentProfile } from '../types/user';
import type { Application } from '../types/application';
import type { AcademicDebt } from '../types/debt';
import type {
  DisciplineDetails,
  DisciplineSummary,
  DisciplineType,
  Lesson,
  ScorePart,
} from '../types/discipline';
import type { NewsItem } from '../types/news';
import type { Notification } from '../types/notifications';
import type { ScheduleLesson, ScheduleLessonKind, ScheduleWeek, WeekParity } from '../types/timetable';
import type {
  ChangeEmailData,
  ChangePasswordData,
  ChangePhoneData,
  SavedEmail,
  SavedPhone,
} from '../types/profile';

// Имитация задержки сети; structuredClone — чтобы стор не менял «серверные» данные
const delay = <T>(data: T, ms = 400): Promise<T> =>
  new Promise((resolve) => setTimeout(() => resolve(structuredClone(data)), ms));

const now = () => new Date().toISOString();

const mockStudent: StudentProfile = {
  id: '1',
  fio: 'Иванов Иван Иванович',
  login: 'ivanov.i.i@edu.mirea.ru', // учебный логин вуза
  email: 'ivan.ivanov@gmail.com',   // личная почта студента
  phone: '+7 (999) 123-45-67',
  studentCardNumber: '24ИО11Н7',
  birthDate: '2006-06-26',
  gender: 'male',
  learningType: 'budget',
  status: 'active',
  group: 'ИКБО-11-24',
  course: 3,
  faculty: 'Институт информационных технологий',
  chair: 'Базовая кафедра № 231 - информационные процессы и системы',
  department: 'Программная инженерия',
  studyForm: 'full_time',
};

export const mockApi = {
  auth: {
    login: (_credentials: LoginCredentials): Promise<TokenResponse> =>
      delay({ access_token: 'mock-token', token_type: 'bearer' }, 500),
  },

  schedule: {
    getWeek: (weekStart: string): Promise<ScheduleWeek> => delay(buildWeek(weekStart)),
  },

  disciplines: {
    getAll: (): Promise<DisciplineSummary[]> => delay(disciplineSummaries),

    getById: async (id: string): Promise<DisciplineDetails> => {
      const found = disciplineDetails.find((d) => d.id === id);
      if (!found) throw new ApiError(404, 'Дисциплина не найдена');
      return delay(found);
    },
  },

  news: { getAll: (): Promise<NewsItem[]> => delay(news) },

  debts: { getAll: (): Promise<AcademicDebt[]> => delay(academicDebts) },

  profile: {
    getMe: (): Promise<StudentProfile> => delay(mockStudent, 300),

    // Мок не хранит пароли, поэтому текущий пароль не проверяет
    updateEmail: (data: ChangeEmailData): Promise<SavedEmail> => delay({ personal_email: data.personal_email }, 500),
    updatePhone: (data: ChangePhoneData): Promise<SavedPhone> => delay({ phone_number: data.phone_number }, 500),
    changePassword: (_data: ChangePasswordData): Promise<void> => delay<void>(undefined, 500),
  },

  notifications: {
    getAll: (): Promise<Notification[]> => delay(notificationsState),

    markAsRead: (id: string): Promise<void> => {
      notificationsState = notificationsState.map((n) => (n.id === id ? { ...n, read: true } : n));
      return delay<void>(undefined, 150);
    },

    markAllAsRead: (): Promise<void> => {
      notificationsState = notificationsState.map((n) => ({ ...n, read: true }));
      return delay<void>(undefined, 150);
    },
  },

  applications: {
    getAll: (): Promise<Application[]> => delay(loadApplications()),

    getTypes: (): Promise<string[]> => delay(requestTypes, 200),

    create: (type: string): Promise<Application> => {
      const created = now();
      const application: Application = {
        id: String(Date.now()),
        number: String(Math.floor(10_000_000 + Math.random() * 90_000_000)),
        createdAt: created,
        updatedAt: created,
        type,
        status: 'new',
        response: '',
      };
      saveApplications([application, ...loadApplications()]);
      return delay(application);
    },
  },
};

/* ---------- Расписание ---------- */
// Шаблон недели. Сервер в реальности отдаёт готовые пары на конкретные даты;
// здесь мок сам превращает шаблон в даты нужной недели.
interface TemplateLesson {
  id: string;
  weekday: number; // 0 = ПН ... 6 = ВС
  slot: number;    // номер пары в SLOTS
  subject: string;
  kind: ScheduleLessonKind;
  teacher: string;
  room: string;
  building: string;
  parity?: WeekParity;
}

const SLOTS = [
  { start: '09:00', end: '10:30' },
  { start: '10:40', end: '12:10' },
  { start: '12:40', end: '14:10' },
  { start: '14:20', end: '15:50' },
  { start: '16:20', end: '17:50' },
  { start: '18:00', end: '19:30' },
];

const SEMESTER_START = new Date(2026, 8, 1); // 1 сентября 2026
const WEEK_MS = 7 * 24 * 60 * 60 * 1000;

const t = (
  id: string, weekday: number, slot: number, subject: string, kind: ScheduleLessonKind,
  teacher: string, room: string, building = 'В-78', parity?: WeekParity
): TemplateLesson => ({ id, weekday, slot, subject, kind, teacher, room, building, parity });

const timetable: TemplateLesson[] = [
  t('1', 0, 1, 'Разработка баз данных', 'lecture', 'Петров А.С.', 'А-18'),
  t('2', 0, 2, 'Разработка баз данных', 'practice', 'Петров А.С.', 'Б-204'),
  t('3', 0, 3, 'Тестирование и верификация ПО', 'practice', 'Сидорова Е.В.', 'Б-206', 'В-78', 'even'),
  t('4', 1, 0, 'Учебная практика', 'practice', 'Кафедра', 'каф.'),
  t('5', 1, 1, 'Учебная практика', 'practice', 'Кафедра', 'каф.'),
  t('6', 1, 2, 'Учебная практика', 'practice', 'Кафедра', 'каф.'),
  t('7', 1, 3, 'Учебная практика', 'practice', 'Кафедра', 'каф.'),
  t('8', 2, 1, 'Моделирование бизнес-процессов', 'lecture', 'Смирнов И.П.', 'А-12'),
  t('9', 2, 2, 'Моделирование бизнес-процессов', 'practice', 'Смирнов И.П.', 'Б-310'),
  t('10', 2, 3, 'Основы интеллектуального анализа данных', 'lecture', 'Кузнецова О.Н.', 'А-18'),
  t('11', 3, 2, 'Технологии разработки ПО', 'lecture', 'Орлов Д.А.', 'А-20'),
  t('12', 3, 3, 'Технологии разработки ПО', 'practice', 'Орлов Д.А.', 'Б-208'),
  t('13', 3, 4, 'Основы интеллектуального анализа данных', 'practice', 'Кузнецова О.Н.', 'Б-210'),
  t('14', 4, 2, 'Бэкенд-разработка', 'practice', 'Волков М.Ю.', 'Б-212'),
  t('15', 4, 3, 'Бэкенд-разработка', 'lecture', 'Волков М.Ю.', 'А-18'),
  t('16', 4, 4, 'Тестирование и верификация ПО', 'lecture', 'Сидорова Е.В.', 'А-16', 'В-78', 'odd'),
  t('17', 5, 1, 'Бэкенд-разработка', 'practice', 'Волков М.Ю.', 'Б-212'),
  t('18', 5, 2, 'Бэкенд-разработка', 'practice', 'Волков М.Ю.', 'Б-212'),
];

const pad = (n: number) => String(n).padStart(2, '0');
const toISODate = (d: Date) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
const mondayOf = (d: Date) => new Date(d.getFullYear(), d.getMonth(), d.getDate() - ((d.getDay() + 6) % 7));

function buildWeek(weekStartISO: string): ScheduleWeek {
  const [y, m, d] = weekStartISO.split('-').map(Number);
  const weekStart = new Date(y, m - 1, d);

  const weekNumber = Math.round((weekStart.getTime() - mondayOf(SEMESTER_START).getTime()) / WEEK_MS) + 1;
  const parity: WeekParity = weekNumber % 2 === 0 ? 'even' : 'odd';

  const lessons: ScheduleLesson[] =
    weekNumber < 1
      ? [] // до начала семестра пар нет
      : timetable
          .filter((item) => !item.parity || item.parity === parity)
          .map((item) => {
            const date = toISODate(new Date(y, m - 1, d + item.weekday));
            const slot = SLOTS[item.slot];
            return {
              id: `${date}-${item.id}`,
              date,
              startTime: slot.start,
              endTime: slot.end,
              subject: item.subject,
              kind: item.kind,
              teacher: item.teacher,
              room: item.room,
              building: item.building,
            };
          });

  return { weekStart: weekStartISO, weekNumber, parity, lessons };
}

/* ---------- Дисциплины (успеваемость) ---------- */
const DATES = [
  '2026-09-11', '2026-09-25', '2026-10-09', '2026-10-23',
  '2026-11-06', '2026-11-20', '2026-12-04', '2026-12-18',
];

// statuses: a — был, m — пропустил, u — впереди, n — прошло, но не отмечено;
// kinds: L — лекция, P — практика
function genLessons(statuses: string, kinds = 'LPLPLPLP'): Lesson[] {
  return statuses.split('').map((s, i) => ({
    id: String(i + 1),
    date: `${DATES[i]}T14:20:00`,
    kind: kinds[i] === 'L' ? 'lecture' : 'practice',
    status: s === 'a' ? 'attended' : s === 'm' ? 'missed' : s === 'n' ? 'unmarked' : 'upcoming',
  }));
}

const round2 = (n: number) => Math.round(n * 100) / 100;
const ATTENDANCE_MAX = 20;

function buildDiscipline(o: {
  id: string;
  name: string;
  type: DisciplineType;
  statuses: string;
  kinds?: string;
  current?: number; // баллы за текущий контроль
}): DisciplineDetails {
  const lessons = genLessons(o.statuses, o.kinds);
  const attended = lessons.filter((l) => l.status === 'attended').length;
  const upcoming = lessons.filter((l) => l.status === 'upcoming').length;

  const scoreParts: ScorePart[] = [
    { key: 'current', label: 'Текущий контроль', score: o.current ?? 0, max: 45 },
    { key: 'attendance', label: 'Посещения', score: round2((attended * ATTENDANCE_MAX) / lessons.length), max: ATTENDANCE_MAX },
    { key: 'semester', label: 'Семестровый контроль', score: 0, max: 40 },
    { key: 'labor', label: 'Трудовая деятельность', score: 0, max: 5 },
    { key: 'achievements', label: 'Достижения', score: 0, max: 10 },
    { key: 'additional', label: 'Дополнительные', score: 0, max: 10 },
  ];

  return {
    id: o.id,
    name: o.name,
    type: o.type,
    score: round2(scoreParts.reduce((sum, p) => sum + p.score, 0)),
    maxScore: 130,
    passScore: 40,
    pointsPerVisit: round2(ATTENDANCE_MAX / lessons.length),
    remainingVisits: upcoming,
    scoreParts,
    lessons,
  };
}

const disciplineDetails: DisciplineDetails[] = [
  buildDiscipline({ id: '1', name: 'Бэкенд-разработка', type: 'credit', statuses: 'aaaaanuu' }),
  buildDiscipline({ id: '2', name: 'Моделирование бизнес-процессов', type: 'exam', statuses: 'aaamanuu', current: 12.5 }),
  buildDiscipline({ id: '3', name: 'Основы интеллектуального анализа данных', type: 'exam', statuses: 'mmmmmnuu' }),
  buildDiscipline({ id: '4', name: 'Разработка баз данных', type: 'exam', statuses: 'aaammnuu', current: 12.4 }),
  buildDiscipline({ id: '5', name: 'Тестирование и верификация программного обеспечения', type: 'credit', statuses: 'aaaaanu', kinds: 'LPLPLPL', current: 19 }),
  buildDiscipline({ id: '6', name: 'Технологии разработки программного обеспечения', type: 'credit', statuses: 'mmmmmnuu' }),
];

// В списке сервер отдаёт только краткие данные, без шкалы и занятий
const disciplineSummaries: DisciplineSummary[] = disciplineDetails.map((d) => ({
  id: d.id,
  name: d.name,
  type: d.type,
  score: d.score,
  maxScore: d.maxScore,
  passScore: d.passScore,
  pointsPerVisit: d.pointsPerVisit,
  remainingVisits: d.remainingVisits,
}));

/* ---------- Академические задолженности ---------- */
// Сейчас долгов нет. Чтобы увидеть блок с долгом, добавьте сюда, например:
// { id: '1', subject: 'Математический анализ', deadline: '2026-12-20' }
const academicDebts: AcademicDebt[] = [];

/* ---------- Новости ---------- */
const news: NewsItem[] = [
  { id: '1', title: 'Изменение в расписании на пятницу',
    text: 'В пятницу занятия по дисциплине «Бэкенд-разработка» пройдут в аудитории А-18. Время начала не изменилось.',
    date: '2026-11-19T10:15' },
  { id: '2', title: 'Открыта запись на консультации перед зачётной неделей',
    text: 'Запись на консультации доступна в разделе «Заявки». Количество мест ограничено, поторопитесь.',
    date: '2026-11-18T16:40' },
  { id: '3', title: 'Обновление баллов БРС',
    text: 'Преподаватели обновили баллы за посещаемость за октябрь. Проверить результаты можно в разделе «Успеваемость».',
    date: '2026-11-14T12:00' },
  { id: '4', title: 'Студенческая конференция',
    text: 'Приглашаем принять участие в ежегодной студенческой научной конференции. Заявки на доклады принимаются до конца месяца.',
    date: '2026-11-10T09:30' },
  { id: '5', title: 'Технические работы в личном кабинете',
    text: 'В ночь на воскресенье с 02:00 до 04:00 личный кабинет может быть временно недоступен.',
    date: '2026-11-05T18:20' },
];

/* ---------- Уведомления ---------- */
let notificationsState: Notification[] = [
  { id: '1', title: 'Изменился статус заявки', message: 'Ваша заявка на справку об обучении была одобрена.', read: false, createdAt: '2026-10-27T12:00:00' },
  { id: '2', title: 'О возможности получения Материальной помощи', message: 'Информация о программах материальной поддержки для студентов.', read: false, createdAt: '2025-10-16T12:00:00' },
  { id: '3', title: 'Изменился статус заявки', message: 'Ваша заявка на выписку из журнала была отклонена.', read: true, createdAt: '2024-11-23T12:00:00' },
  { id: '4', title: 'Изменился статус заявки', message: 'Ваша заявка на справку об обучении находится на рассмотрении.', read: true, createdAt: '2024-11-22T12:00:00' },
  { id: '5', title: 'Изменился статус заявки', message: 'Ваша заявка на справку об обучении была одобрена.', read: true, createdAt: '2024-11-21T12:00:00' },
];

/* ---------- Заявления ---------- */
const requestTypes = [
  'Справка с места учёбы',
  'Справка-вызов',
  'Справка об обучении',
  'Заявление на академический отпуск',
  'Заявление на материальную помощь',
  'Заявление на выдачу дубликата студенческого билета',
  'Заявка на предоставление места в общежитии',
  'Согласие на передачу данных в ГУП МСР',
];

const initialApplications: Application[] = [
  {
    id: '1', number: '14029648', createdAt: '2026-10-26T09:21:58', updatedAt: '2026-10-27T21:33:15',
    type: 'Справка с места учёбы', status: 'done',
    response:
      'Здравствуйте. Справка готова!\n1. Справка оформлена в электронном виде и подписана квалифицированной электронной подписью\n2. Справка действительна до конца учебного года\n3. Справка доступна в течение 30 календарных дней по ссылке\n4. По истечении 30 календарных дней доступ по ссылке будет закрыт',
  },
  {
    id: '2', number: '10188197', createdAt: '2024-11-21T17:39:25', updatedAt: '2024-12-23T09:05:58',
    type: 'Справка с места учёбы', status: 'archive',
    response: 'Здравствуйте! Срок действия ссылки для доступа к документу истёк! Напоминаем, что данный документ действителен до конца учебного года.',
  },
  {
    id: '3', number: '9820739', createdAt: '2024-09-01T21:54:42', updatedAt: '2024-09-04T16:53:23',
    type: 'Согласие на передачу данных в ГУП МСР', status: 'done',
    response: 'Здравствуйте. Ваши данные приняты ГУП МСР. Теперь Вы можете оформить социальную карту москвича.',
  },
];

// Новые заявки в моке сохраняем в localStorage, чтобы они переживали обновление страницы
const APPLICATIONS_KEY = 'mock-applications';

function loadApplications(): Application[] {
  try {
    const raw = localStorage.getItem(APPLICATIONS_KEY);
    if (raw) return JSON.parse(raw) as Application[];
  } catch {
    // нет доступа к localStorage — используем начальные данные
  }
  return initialApplications;
}

function saveApplications(list: Application[]) {
  try {
    localStorage.setItem(APPLICATIONS_KEY, JSON.stringify(list));
  } catch {
    // не страшно
  }
}
