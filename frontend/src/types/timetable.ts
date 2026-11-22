export type ScheduleLessonKind = 'lecture' | 'practice' | 'lab';
export type WeekParity = 'odd' | 'even';

export interface ScheduleLesson {
  id: string;
  date: string;        // 'YYYY-MM-DD'
  startTime: string;   // 'HH:mm'
  endTime: string;     // 'HH:mm'
  subject: string;
  kind: ScheduleLessonKind;
  teacher: string;
  room: string;        // аудитория, например 'А-18'
  building?: string;   // корпус, например 'В-78'
  isCancelled?: boolean;
}

// Ответ на GET /schedule?weekStart=YYYY-MM-DD
export interface ScheduleWeek {
  weekStart: string;   // 'YYYY-MM-DD', понедельник этой недели
  weekNumber: number;  // номер недели семестра
  parity: WeekParity;  // чётность недели
  lessons: ScheduleLesson[];
}
