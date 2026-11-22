export interface LoginCredentials {
  login: string;
  password: string;
}

// Ответ POST /api/auth/login. Профиля здесь нет: после входа он запрашивается отдельно (GET /api/me)
export interface TokenResponse {
  access_token: string;
  token_type: string; // 'bearer'
}
