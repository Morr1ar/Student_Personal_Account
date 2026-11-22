import { create } from 'zustand';
import { debtsApi } from '../api/debts';
import { getErrorMessage } from '../api/http';
import type { AcademicDebt } from '../types/debt';

interface DebtsState {
  debts: AcademicDebt[];
  isLoading: boolean;
  error: string | null;
  fetchDebts: () => Promise<void>;
}

export const useDebtsStore = create<DebtsState>((set) => ({
  debts: [],
  isLoading: true,
  error: null,

  fetchDebts: async () => {
    set({ isLoading: true, error: null });
    try {
      set({ debts: await debtsApi.getAll(), isLoading: false });
    } catch (e) {
      set({ error: getErrorMessage(e, 'Не удалось загрузить задолженности'), isLoading: false });
    }
  },
}));
