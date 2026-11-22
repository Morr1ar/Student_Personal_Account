// Запросы на изменение данных профиля (поля в snake_case, как в API)

export interface ChangeEmailData {
  personal_email: string;
  current_password: string; // текущий пароль для подтверждения
}

export interface ChangePhoneData {
  phone_number: string;
  current_password: string;
}

export interface ChangePasswordData {
  current_password: string;
  new_password: string;
}

// Ответы на изменение почты и телефона: сохранённое значение
export interface SavedEmail {
  personal_email: string;
}

export interface SavedPhone {
  phone_number: string;
}
