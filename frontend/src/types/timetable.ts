export interface ScheduleLesson {
  id: string;
  weekday: number;               // 0 = ПН ... 6 = ВС
  slot: number;                  // номер пары (индекс в SLOTS из utils/scheduleConstants.ts)
  subject: string;
  kind: 'ЛК' | 'ПР' | 'ЛР';
  teacher: string;
  room: string;
  parity?: 'odd' | 'even';       // если пара только на нечётной/чётной неделе
}
