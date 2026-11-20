import { USE_MOCK } from './config';
import { http } from './http';
import { mockApi } from './mock';
import type { Application } from '../types/application';

export const applicationsApi = {
  getAll: (): Promise<Application[]> =>
    USE_MOCK ? mockApi.applications.getAll() : http.get<Application[]>('/applications'),

  getTypes: (): Promise<string[]> =>
    USE_MOCK ? mockApi.applications.getTypes() : http.get<string[]>('/applications/types'),

  create: (type: string): Promise<Application> =>
    USE_MOCK ? mockApi.applications.create(type) : http.post<Application>('/applications', { type }),
};
