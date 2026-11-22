import { USE_MOCK } from './config';
import { http } from './http';
import { mockApi } from './mock';
import type { LoginCredentials, TokenResponse } from '../types/auth';

// Выхода на сервере нет: при выходе фронтенд просто удаляет токен (см. store/authStore.ts)
export const authApi = {
  login: (credentials: LoginCredentials): Promise<TokenResponse> =>
    USE_MOCK ? mockApi.auth.login(credentials) : http.post<TokenResponse>('/auth/login', credentials),
};
