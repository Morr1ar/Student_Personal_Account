import { create } from 'zustand';
import { applicationsApi } from '../api/applications';
import { getErrorMessage } from '../api/http';
import type { Application } from '../types/application';

interface ApplicationsState {
  applications: Application[];
  isLoading: boolean;
  error: string | null;

  requestTypes: string[];
  isLoadingTypes: boolean;
  typesError: string | null;

  fetchApplications: () => Promise<void>;
  fetchRequestTypes: () => Promise<void>;
  // выбрасывает ошибку, чтобы страница могла показать её пользователю
  createApplication: (type: string) => Promise<void>;
}

export const useApplicationsStore = create<ApplicationsState>((set) => ({
  applications: [],
  isLoading: true,
  error: null,

  requestTypes: [],
  isLoadingTypes: true,
  typesError: null,

  fetchApplications: async () => {
    set({ isLoading: true, error: null });
    try {
      set({ applications: await applicationsApi.getAll(), isLoading: false });
    } catch (e) {
      set({ error: getErrorMessage(e, 'Не удалось загрузить заявления'), isLoading: false });
    }
  },

  fetchRequestTypes: async () => {
    set({ isLoadingTypes: true, typesError: null });
    try {
      set({ requestTypes: await applicationsApi.getTypes(), isLoadingTypes: false });
    } catch (e) {
      set({ typesError: getErrorMessage(e, 'Не удалось загрузить типы заявлений'), isLoadingTypes: false });
    }
  },

  createApplication: async (type) => {
    const created = await applicationsApi.create(type);
    set((state) => ({ applications: [created, ...state.applications] }));
  },
}));
