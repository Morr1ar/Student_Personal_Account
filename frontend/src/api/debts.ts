import { USE_MOCK } from './config';
import { http } from './http';
import { mockApi } from './mock';
import type { AcademicDebt } from '../types/debt';

export const debtsApi = {
  getAll: (): Promise<AcademicDebt[]> =>
    USE_MOCK ? mockApi.debts.getAll() : http.get<AcademicDebt[]>('/academic-debts'),
};
