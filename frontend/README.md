# Frontend — Личный кабинет студента

React-приложение для личного кабинета студента с современным стеком технологий.

## 🛠️ Технологии

| Технология | Версия | Описание |
|------------|--------|----------|
| React | 18.x | Основной фреймворк UI |
| TypeScript | 5.x | Статическая типизация |
| Vite | 5.x | Молниеносная сборка и dev-сервер |
| Zustand | 4.x | Легкий state management без boilerplate |
| React Router DOM | 6.x | Роутинг между страницами |
| React Hook Form | 7.x | Формы с валидацией |
| CSS Modules | - | Изолированные стили |

## 📦 Установка

```bash
npm install
```

## 🚀 Запуск

```bash
npm run dev
```

Сервер запустится на порту **3000** (или другом, если порт занят). Откройте в браузере `http://localhost:3000`.

## 🔗 Интеграция с Backend

Фронтенд делает HTTP-запросы к API на порту 8000. Конфигурация задаётся в файле `.env`:

```env
VITE_API_URL=http://localhost:8000/api
VITE_USE_MOCK=false  # false = реальные запросы, true = фейковые данные для тестов
```

## Структура кода

```
src/
├── api/              # API клиенты (auth, profile, schedule...) и mock-данные
│   ├── auth.ts       # Вход/выход
│   ├── profile.ts    # Профиль студента
│   ├── schedule.ts   # Расписание
│   ├── disciplines.ts # Успеваемость
│   └── http.ts       # Общая логика HTTP-запросов (OAuth2, токены)
├── components/       # Reusable компоненты
│   ├── auth/         # LoginForm, RegisterForm
│   ├── profile/      # EditProfileModal
│   ├── common/       # Card, Badge, Button, Input
│   └── layout/       # MainLayout, UserMenu
├── pages/            # Страницы приложения
│   ├── Login/        # Экран входа
│   ├── Profile/      # Профиль студента
│   ├── Schedule/     # Расписание
│   ├── Grades/       # Успеваемость
│   └── ...           # Остальные страницы
├── store/            # Zustand stores
│   ├── authStore.ts  # Авторизация, профиль
│   ├── notificationsStore.ts
│   └── ...
├── types/            # TypeScript интерфейсы
│   ├── user.ts       # StudentProfile
│   ├── auth.ts       # LoginCredentials, TokenResponse
│   └── ...
├── utils/            # Вспомогательные функции (formatPhone и т.д.)
└── routes/           # Конфигурация роутинга
```

## Стилизация

Используются CSS Modules для изоляции стилей между компонентами.

Пример:
```css
/* Profile.module.css */
.profilePage {
  max-width: 1200px;
  margin: 0 auto;
  padding: 16px;
}

@media (max-width: 768px) {
  .profilePage {
    padding: 8px;
  }
}
```

## Безопасность

- Валидация данных на клиенте и сервере
- JWT токены хранятся в localStorage с ограниченным сроком жизни
