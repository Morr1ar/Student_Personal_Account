import { USE_MOCK } from './config';
import { http } from './http';
import { mockApi } from './mock';
import type { StudentProfile } from '../types/user';
import type {
  ChangeEmailData,
  ChangePasswordData,
  ChangePhoneData,
  SavedEmail,
  SavedPhone,
} from '../types/profile';

export const profileApi = {
  // Профиль студента; студента сервер определяет по токену
  getMe: (): Promise<StudentProfile> =>
    USE_MOCK ? mockApi.profile.getMe() : http.get<StudentProfile>('/me'),

  updateEmail: (data: ChangeEmailData): Promise<SavedEmail> =>
    USE_MOCK ? mockApi.profile.updateEmail(data) : http.patch<SavedEmail>('/me/mail', data),

  updatePhone: (data: ChangePhoneData): Promise<SavedPhone> =>
    USE_MOCK ? mockApi.profile.updatePhone(data) : http.patch<SavedPhone>('/me/phone', data),

  changePassword: (data: ChangePasswordData): Promise<void> =>
    USE_MOCK ? mockApi.profile.changePassword(data) : http.patch<void>('/me/password', data),
};
