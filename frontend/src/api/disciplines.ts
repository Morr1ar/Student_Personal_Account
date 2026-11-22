import { USE_MOCK } from './config';
import { http } from './http';
import { mockApi } from './mock';
import type { DisciplineDetails, DisciplineSummary } from '../types/discipline';

export const disciplinesApi = {
  getAll: (): Promise<DisciplineSummary[]> =>
    USE_MOCK ? mockApi.disciplines.getAll() : http.get<DisciplineSummary[]>('/disciplines'),

  getById: (id: string): Promise<DisciplineDetails> =>
    USE_MOCK
      ? mockApi.disciplines.getById(id)
      : http.get<DisciplineDetails>(`/disciplines/${encodeURIComponent(id)}`),
};
