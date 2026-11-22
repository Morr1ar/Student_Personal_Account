// Запросы на изменение данных профиля (поля в snake_case, как в API)

export interface ChangeEmailData {
  email: string;
  current_password: string; // текущий пароль для подтверждения
}

export interface ChangePhoneData {
  phone: string;
  current_password: string;
}

export interface ChangePasswordData {
  current_password: string;
  new_password: string;
}

// Ответы на изменение почты и телефона: сохранённое значение
export interface SavedEmail {
  email: string;
}

export interface SavedPhone {
  phone: string;
}
