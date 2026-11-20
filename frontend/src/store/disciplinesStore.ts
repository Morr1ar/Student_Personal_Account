import { create } from 'zustand';
import { disciplinesApi } from '../api/disciplines';
import { getErrorMessage } from '../api/http';
import type { Discipline } from '../types/discipline';

interface DisciplinesState {
  disciplines: Discipline[];
  isLoading: boolean;
  error: string | null;
  fetchDisciplines: () => Promise<void>;
}

export const useDisciplinesStore = create<DisciplinesState>((set) => ({
  disciplines: [],
  isLoading: true,
  error: null,

  fetchDisciplines: async () => {
    set({ isLoading: true, error: null });
    try {
      set({ disciplines: await disciplinesApi.getAll(), isLoading: false });
    } catch (e) {
      set({ error: getErrorMessage(e, 'Не удалось загрузить успеваемость'), isLoading: false });
    }
  },
}));
