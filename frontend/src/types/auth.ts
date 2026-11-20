import type { StudentProfile } from './user';

export interface LoginCredentials {
  login: string;
  password: string;
}

// При регистрации вводятся данные профиля; id и даты выдаёт сервер
export type RegisterData = Omit<StudentProfile, 'id' | 'createdAt' | 'updatedAt'> & {
  login: string;
  password: string;
};

export interface AuthResponse {
  user: StudentProfile;
  token: string;
}
