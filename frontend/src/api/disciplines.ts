import { USE_MOCK } from './config';
import { http } from './http';
import { mockApi } from './mock';
import type { Discipline } from '../types/discipline';

export const disciplinesApi = {
  getAll: (): Promise<Discipline[]> =>
    USE_MOCK ? mockApi.disciplines.getAll() : http.get<Discipline[]>('/disciplines'),
};
