import { create } from 'zustand';
import { scheduleApi } from '../api/schedule';
import { getErrorMessage } from '../api/http';
import type { ScheduleWeek } from '../types/timetable';

interface ScheduleState {
  week: ScheduleWeek | null; // последняя загруженная неделя
  isLoading: boolean;
  error: string | null;
  fetchWeek: (weekStart: string) => Promise<void>;
}

// Если студент быстро листает недели, ответы могут прийти не по порядку.
// Принимаем только ответ на самый последний запрос.
let latestWeekStart = '';

export const useScheduleStore = create<ScheduleState>((set) => ({
  week: null,
  isLoading: true,
  error: null,

  fetchWeek: async (weekStart) => {
    latestWeekStart = weekStart;
    set({ isLoading: true, error: null });
    try {
      const week = await scheduleApi.getWeek(weekStart);
      if (latestWeekStart !== weekStart) return;
      set({ week, isLoading: false });
    } catch (e) {
      if (latestWeekStart !== weekStart) return;
      set({ error: getErrorMessage(e, 'Не удалось загрузить расписание'), isLoading: false });
    }
  },
}));
