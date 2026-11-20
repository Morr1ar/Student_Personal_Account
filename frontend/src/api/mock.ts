// ВСЕ фейковые данные проекта лежат здесь и только здесь.
// Когда бэкенд будет готов, этот файл можно удалить вместе с USE_MOCK.
import type { AuthResponse, LoginCredentials, RegisterData } from '../types/auth';
import type { Application } from '../types/application';
import type { Controls, Discipline, Lesson } from '../types/discipline';
import type { NewsItem } from '../types/news';
import type { Notification } from '../types/notifications';
import type { ScheduleLesson } from '../types/timetable';

// Имитация задержки сети; structuredClone — чтобы стор не менял «серверные» данные
const delay = <T>(data: T, ms = 400): Promise<T> =>
  new Promise((resolve) => setTimeout(() => resolve(structuredClone(data)), ms));

const now = () => new Date().toISOString();

export const mockApi = {
  auth: {
    login: (_credentials: LoginCredentials): Promise<AuthResponse> =>
      delay({
        token: 'mock-token',
        user: {
          id: '1',
          fio: 'Иванов Иван Иванович',
          faculty: 'Институт информационных технологий',
          department: 'Программная инженерия',
          chair: 'Базовая кафедра № 231',
          course: 3,
          group: 'ИКБО-11-24',
          createdAt: now(),
          updatedAt: now(),
        },
      }, 500),

    register: (data: RegisterData): Promise<AuthResponse> =>
      delay({
        token: 'mock-token',
        user: {
          id: '1',
          fio: data.fio,
          faculty: data.faculty,
          department: data.department,
          chair: data.chair,
          course: data.course,
          group: data.group,
          createdAt: now(),
          updatedAt: now(),
        },
      }, 500),

    logout: (): Promise<void> => delay<void>(undefined, 100),
  },

  schedule: { getLessons: (): Promise<ScheduleLesson[]> => delay(timetable) },

  disciplines: { getAll: (): Promise<Discipline[]> => delay(disciplines) },

  news: { getAll: (): Promise<NewsItem[]> => delay(news) },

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
const timetable: ScheduleLesson[] = [
  { id: '1', weekday: 0, slot: 1, subject: 'Разработка баз данных', kind: 'ЛК', teacher: 'Петров А.С.', room: 'А-18 (В-78)' },
  { id: '2', weekday: 0, slot: 2, subject: 'Разработка баз данных', kind: 'ПР', teacher: 'Петров А.С.', room: 'Б-204 (В-78)' },
  { id: '3', weekday: 0, slot: 3, subject: 'Тестирование и верификация ПО', kind: 'ПР', teacher: 'Сидорова Е.В.', room: 'Б-206 (В-78)', parity: 'even' },
  { id: '4', weekday: 1, slot: 0, subject: 'Учебная практика', kind: 'ПР', teacher: 'Кафедра', room: 'В-78' },
  { id: '5', weekday: 1, slot: 1, subject: 'Учебная практика', kind: 'ПР', teacher: 'Кафедра', room: 'В-78' },
  { id: '6', weekday: 1, slot: 2, subject: 'Учебная практика', kind: 'ПР', teacher: 'Кафедра', room: 'В-78' },
  { id: '7', weekday: 1, slot: 3, subject: 'Учебная практика', kind: 'ПР', teacher: 'Кафедра', room: 'В-78' },
  { id: '8', weekday: 2, slot: 1, subject: 'Моделирование бизнес-процессов', kind: 'ЛК', teacher: 'Смирнов И.П.', room: 'А-12 (В-78)' },
  { id: '9', weekday: 2, slot: 2, subject: 'Моделирование бизнес-процессов', kind: 'ПР', teacher: 'Смирнов И.П.', room: 'Б-310 (В-78)' },
  { id: '10', weekday: 2, slot: 3, subject: 'Основы интеллектуального анализа данных', kind: 'ЛК', teacher: 'Кузнецова О.Н.', room: 'А-18 (В-78)' },
  { id: '11', weekday: 3, slot: 2, subject: 'Технологии разработки ПО', kind: 'ЛК', teacher: 'Орлов Д.А.', room: 'А-20 (В-78)' },
  { id: '12', weekday: 3, slot: 3, subject: 'Технологии разработки ПО', kind: 'ПР', teacher: 'Орлов Д.А.', room: 'Б-208 (В-78)' },
  { id: '13', weekday: 3, slot: 4, subject: 'Основы интеллектуального анализа данных', kind: 'ПР', teacher: 'Кузнецова О.Н.', room: 'Б-210 (В-78)' },
  { id: '14', weekday: 4, slot: 2, subject: 'Бэкенд-разработка', kind: 'ПР', teacher: 'Волков М.Ю.', room: 'Б-212 (В-78)' },
  { id: '15', weekday: 4, slot: 3, subject: 'Бэкенд-разработка', kind: 'ЛК', teacher: 'Волков М.Ю.', room: 'А-18 (В-78)' },
  { id: '16', weekday: 4, slot: 4, subject: 'Тестирование и верификация ПО', kind: 'ЛК', teacher: 'Сидорова Е.В.', room: 'А-16 (В-78)', parity: 'odd' },
  { id: '17', weekday: 5, slot: 1, subject: 'Бэкенд-разработка', kind: 'ПР', teacher: 'Волков М.Ю.', room: 'Б-212 (В-78)' },
  { id: '18', weekday: 5, slot: 2, subject: 'Бэкенд-разработка', kind: 'ПР', teacher: 'Волков М.Ю.', room: 'Б-212 (В-78)' },
];

/* ---------- Дисциплины (успеваемость) ---------- */
const DATES = [
  '2026-09-11', '2026-09-25', '2026-10-09', '2026-10-23',
  '2026-11-06', '2026-11-20', '2026-12-04', '2026-12-18',
];

// statuses: a — был, m — пропустил, u — впереди; kinds: L — лекция, P — практика
function genLessons(statuses: string, kinds = 'LPLPLPLP'): Lesson[] {
  return statuses.split('').map((s, i) => ({
    id: String(i + 1),
    date: `${DATES[i]}T14:20`,
    kind: kinds[i] === 'L' ? 'lecture' : 'practice',
    status: s === 'a' ? 'attended' : s === 'm' ? 'missed' : 'upcoming',
  }));
}

const noControls: Controls = { current: 0, semester: 0, labor: 0, achievements: 0, additional: 0 };

const disciplines: Discipline[] = [
  { id: '1', name: 'Бэкенд-разработка', type: 'credit', maxScore: 130, passScore: 40, attendanceMax: 20,
    controls: noControls, lessons: genLessons('aaaaauuu') },
  { id: '2', name: 'Моделирование бизнес-процессов', type: 'exam', maxScore: 130, passScore: 40, attendanceMax: 20,
    controls: { ...noControls, current: 12.5 }, lessons: genLessons('aaamuuuu') },
  { id: '3', name: 'Основы интеллектуального анализа данных', type: 'exam', maxScore: 130, passScore: 40, attendanceMax: 20,
    controls: noControls, lessons: genLessons('mmmmmuuu') },
  { id: '4', name: 'Разработка баз данных', type: 'exam', maxScore: 130, passScore: 40, attendanceMax: 20,
    controls: { ...noControls, current: 12.4 }, lessons: genLessons('aaammuuu') },
  { id: '5', name: 'Тестирование и верификация программного обеспечения', type: 'credit', maxScore: 130, passScore: 40, attendanceMax: 20,
    controls: { ...noControls, current: 19 }, lessons: genLessons('aaaaauu', 'LPLPLPL') },
  { id: '6', name: 'Технологии разработки программного обеспечения', type: 'credit', maxScore: 130, passScore: 40, attendanceMax: 20,
    controls: noControls, lessons: genLessons('mmmmmuuu') },
];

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
  { id: '1', title: 'Изменился статус заявки', message: 'Ваша заявка на справку об обучении была одобрена.', type: 'request_status', read: false, createdAt: '2026-10-27' },
  { id: '2', title: 'О возможности получения Материальной помощи', message: 'Информация о программах материальной поддержки для студентов.', type: 'news', read: false, createdAt: '2025-10-16' },
  { id: '3', title: 'Изменился статус заявки', message: 'Ваша заявка на выписку из журнала была отклонена.', type: 'request_status', read: true, createdAt: '2024-11-23' },
  { id: '4', title: 'Изменился статус заявки', message: 'Ваша заявка на справку об обучении находится на рассмотрении.', type: 'request_status', read: true, createdAt: '2024-11-22' },
  { id: '5', title: 'Изменился статус заявки', message: 'Ваша заявка на справку об обучении была одобрена.', type: 'request_status', read: true, createdAt: '2024-11-21' },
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
    type: 'Справка с места учёбы', status: 'processed',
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
    type: 'Согласие на передачу данных в ГУП МСР', status: 'processed',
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
