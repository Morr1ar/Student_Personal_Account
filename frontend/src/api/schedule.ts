import { USE_MOCK } from './config';
import { http } from './http';
import { mockApi } from './mock';
import type { ScheduleWeek } from '../types/timetable';

export const scheduleApi = {
  // weekStart — понедельник нужной недели, 'YYYY-MM-DD'
  getWeek: (weekStart: string): Promise<ScheduleWeek> =>
    USE_MOCK
      ? mockApi.schedule.getWeek(weekStart)
      : http.get<ScheduleWeek>(`/schedule?weekStart=${encodeURIComponent(weekStart)}`),
};
