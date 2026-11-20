import { USE_MOCK } from './config';
import { http } from './http';
import { mockApi } from './mock';
import type { ScheduleLesson } from '../types/timetable';

export const scheduleApi = {
  getLessons: (): Promise<ScheduleLesson[]> =>
    USE_MOCK ? mockApi.schedule.getLessons() : http.get<ScheduleLesson[]>('/schedule'),
};
