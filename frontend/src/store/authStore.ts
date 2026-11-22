import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { authApi } from '../api/auth';
import { profileApi } from '../api/profile';
import { configureHttp } from '../api/http';
import type { StudentProfile } from '../types/user';
import type { LoginCredentials } from '../types/auth';
import type { ChangeEmailData, ChangePasswordData, ChangePhoneData } from '../types/profile';

interface AuthState {
  user: StudentProfile | null;
  token: string | null;
  isAuthenticated: boolean;
  login: (credentials: LoginCredentials) => Promise<void>;
  // На сервере выхода нет: просто забываем токен и профиль
  logout: () => void;
  clearSession: () => void;
  // Перечитывает профиль с сервера (вызывается при открытии страницы профиля)
  refreshProfile: () => Promise<void>;
  // выбрасывают ошибку, чтобы форма могла показать её пользователю
  updateEmail: (data: ChangeEmailData) => Promise<void>;
  updatePhone: (data: ChangePhoneData) => Promise<void>;
  changePassword: (data: ChangePasswordData) => Promise<void>;
}

const EMPTY_SESSION = { user: null, token: null, isAuthenticated: false };

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      ...EMPTY_SESSION,

      login: async (credentials) => {
        const { access_token } = await authApi.login(credentials);

        // Токен нужен http-клиенту, чтобы запросить профиль: «вошедшим» студент становится только после этого
        set({ token: access_token });
        try {
          const user = await profileApi.getMe();
          set({ user, isAuthenticated: true });
        } catch (error) {
          set(EMPTY_SESSION);
          throw error;
        }
      },

      logout: () => set(EMPTY_SESSION),

      clearSession: () => set(EMPTY_SESSION),

      refreshProfile: async () => {
        try {
          const user = await profileApi.getMe();
          set({ user });
        } catch {
          // нет связи или сервер недоступен: остаётся сохранённый профиль
        }
      },

      updateEmail: async (data) => {
        const saved = await profileApi.updateEmail(data);
        set((state) => ({ user: state.user ? { ...state.user, personal_email: saved.personal_email } : state.user }));
      },

      updatePhone: async (data) => {
        const saved = await profileApi.updatePhone(data);
        set((state) => ({ user: state.user ? { ...state.user, phone_number: saved.phone_number } : state.user }));
      },

      changePassword: async (data) => {
        await profileApi.changePassword(data);
      },
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({
        user: state.user,
        token: state.token,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
);

// http-клиент берёт токен отсюда и разлогинивает при ответе 401
configureHttp({
  getToken: () => useAuthStore.getState().token,
  onUnauthorized: () => useAuthStore.getState().clearSession(),
});
