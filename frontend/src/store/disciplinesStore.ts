import { create } from 'zustand';
import { disciplinesApi } from '../api/disciplines';
import { getErrorMessage } from '../api/http';
import type { DisciplineDetails, DisciplineSummary } from '../types/discipline';

interface DisciplinesState {
  // список для страницы «Успеваемость»
  disciplines: DisciplineSummary[];
  isLoading: boolean;
  error: string | null;
  fetchDisciplines: () => Promise<void>;

  // открытая дисциплина
  details: DisciplineDetails | null;
  isLoadingDetails: boolean;
  detailsError: string | null;
  fetchDetails: (id: string) => Promise<void>;
}

let latestDetailsId = '';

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

  details: null,
  isLoadingDetails: true,
  detailsError: null,

  fetchDetails: async (id) => {
    latestDetailsId = id;
    set({ isLoadingDetails: true, detailsError: null });
    try {
      const details = await disciplinesApi.getById(id);
      if (latestDetailsId !== id) return;
      set({ details, isLoadingDetails: false });
    } catch (e) {
      if (latestDetailsId !== id) return;
      set({ detailsError: getErrorMessage(e, 'Не удалось загрузить дисциплину'), isLoadingDetails: false });
    }
  },
}));
