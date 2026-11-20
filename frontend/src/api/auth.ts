import { USE_MOCK } from './config';
import { http } from './http';
import { mockApi } from './mock';
import type { AuthResponse, LoginCredentials, RegisterData } from '../types/auth';

export const authApi = {
  login: (credentials: LoginCredentials): Promise<AuthResponse> =>
    USE_MOCK ? mockApi.auth.login(credentials) : http.post<AuthResponse>('/auth/login', credentials),

  register: (data: RegisterData): Promise<AuthResponse> =>
    USE_MOCK ? mockApi.auth.register(data) : http.post<AuthResponse>('/auth/register', data),

  logout: (): Promise<void> =>
    USE_MOCK ? mockApi.auth.logout() : http.post<void>('/auth/logout'),
};
