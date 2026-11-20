import { create } from 'zustand';
import { scheduleApi } from '../api/schedule';
import { getErrorMessage } from '../api/http';
import type { ScheduleLesson } from '../types/timetable';

interface ScheduleState {
  lessons: ScheduleLesson[];
  isLoading: boolean;
  error: string | null;
  fetchSchedule: () => Promise<void>;
}

export const useScheduleStore = create<ScheduleState>((set) => ({
  lessons: [],
  isLoading: true,
  error: null,

  fetchSchedule: async () => {
    set({ isLoading: true, error: null });
    try {
      set({ lessons: await scheduleApi.getLessons(), isLoading: false });
    } catch (e) {
      set({ error: getErrorMessage(e, 'Не удалось загрузить расписание'), isLoading: false });
    }
  },
}));
