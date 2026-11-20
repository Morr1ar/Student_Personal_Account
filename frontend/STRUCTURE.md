# Структура проекта - Личный кабинет студента

## 📁 Общая структура

```
frontend2/
├── public/                    # Статические файлы
├── src/
│   ├── api/                  # API сервисы и запросы
│   │   └── auth.ts          # Авторизация (пример)
│   │
│   ├── assets/              # Изображения, шрифты и т.д.
│   │
│   ├── components/          # Рефакторинг: каждый компонент с CSS в отдельной папке
│   │   ├── auth/           # Авторизация и регистрация
│   │   │   ├── LoginForm/
│   │   │   │   ├── LoginForm.tsx
│   │   │   │   └── LoginForm.module.css
│   │   │   └── RegisterForm/
│   │   │       ├── RegisterForm.tsx
│   │   │       └── RegisterForm.module.css
│   │   │
│   │   ├── common/         # Общие компоненты
│   │   │   ├── Button/
│   │   │   ├── Card/
│   │   │   ├── Input/
│   │   │   ├── Modal/
│   │   │   ├── Spinner/
│   │   │   └── Badge/
│   │   │
│   │   ├── grades/         # Успеваемость
│   │   │   ├── GradeTable/
│   │   │   └── GradeSummary/
│   │   │
│   │   ├── layout/         # Макет приложения
│   │   │   ├── Header/
│   │   │   ├── Sidebar/
│   │   │   └── MainLayout/
│   │   │
│   │   ├── notifications/  # Уведомления
│   │   │   ├── NotificationBell/
│   │   │   ├── NotificationList/
│   │   │   └── NewsCard/
│   │   │
│   │   └── requests/       # Заявки и справки
│   │       ├── RequestForm/
│   │       ├── RequestList/
│   │       └── RequestStatus/
│   │
│   ├── hooks/               # Кастомные хуки
│   │   ├── useAuth.ts
│   │   ├── useGrades.ts
│   │   ├── useNotifications.ts
│   │   ├── useRequests.ts
│   │   └── useSchedule.ts
│   │
│   ├── pages/              # Страницы приложения (теперь в подпапках)
│   │   ├── Grades/
│   │   │   ├── Grades.tsx
│   │   │   └── Grades.module.css
│   │   ├── Login/
│   │   │   ├── Login.tsx
│   │   │   └── Login.module.css
│   │   ├── Notifications/
│   │   │   ├── Notifications.tsx
│   │   │   └── Notifications.module.css
│   │   ├── News/
│   │   │   ├── News.tsx
│   │   │   └── News.module.css
│   │   ├── Profile/
│   │   │   ├── Profile.tsx
│   │   │   └── Profile.module.css
│   │   ├── Requests/
│   │   │   ├── Requests.tsx
│   │   │   └── Requests.module.css
│   │   └── Schedule/
│   │       ├── Schedule.tsx
│   │       └── Schedule.module.css
│   │
│   ├── routes/             # Маршрутизация
│   │   ├── PrivateRoute.tsx
│   │   ├── PrivateRoute.module.css
│   │   └── index.tsx
│   │
│   ├── store/              # Zustand стора
│   │   ├── authStore.ts
│   │   ├── index.ts
│   │   ├── notificationsStore.ts
│   │   └── uiStore.ts
│   │
│   ├── types/              # TypeScript типы
│   │
│   ├── utils/              # Утилиты
│   │
│   ├── App.tsx             # Корневой компонент
│   ├── index.css           # Глобальные стили (без Tailwind)
│   └── main.tsx            # Точка входа
│
├── package.json
├── tsconfig.json
└── vite.config.ts
```

## 📋 Список компонентов

### Общие компоненты (`src/components/common/`)
1. **Button** - Кнопка
2. **Card** - Карточка
3. **Input** - Поле ввода
4. **Modal** - Модальное окно
5. **Spinner** - Загрузчик
6. **Badge** - Бейдж

### Компоненты аутентификации (`src/components/auth/`)
1. **LoginForm** - Форма входа
2. **RegisterForm** - Форма регистрации (заглушка)
3. **AuthTabs** - Переключатель Login/Register

### Страницы (`src/pages/`)
1. **Login** - Страница входа и регистрации
2. **Profile** - Профиль студента
3. **Schedule** - Расписание занятий
4. **Grades** - Успеваемость
5. **Requests** - Заявки и справки
6. **Notifications** - Уведомления
7. **News** - Новости

### Компоненты расписания (`src/components/schedule/`)
1. **ScheduleList** - Список занятий на день
2. **ScheduleFilter** - Фильтр по датам
3. **ClassroomInfo** - Информация об аудитории

### Компоненты успеваемости (`src/components/grades/`)
1. **GradeTable** - Таблица оценок
2. **GradeSummary** - Сводка успеваемости

### Компоненты уведомлений (`src/components/notifications/`)
1. **NotificationBell** - Колокольчик уведомлений
2. **NotificationList** - Список уведомлений
3. **NewsCard** - Карточка новости

### Компоненты заявок (`src/components/requests/`)
1. **RequestForm** - Форма заявки
2. **RequestList** - Список заявок
3. **RequestStatus** - Статус заявки

## 🛠️ Технологии

- **React 18** + **TypeScript**
- **React Router DOM v6**
- **Zustand** (state management)
- **Axios** (HTTP запросы)
- **Zod** (валидация)
- **React Hook Form** (формы)
- **CSS Modules** (.module.css)

## 📦 Структура данных

### StudentProfile (src/types/user.ts)
```typescript
interface StudentProfile {
  id: string;
  fio: string;           // ФИО студента
  faculty: string;       // Факультет
  department: string;    // Направление
  chair: string;         // Кафедра
  course: number;        // Курс (1-5)
  group: string;         // Группа
  createdAt: Date;
  updatedAt: Date;
}
```

## 🔗 Маршрутизация

| Путь          | Компонент      | Описание                    |
|---------------|----------------|-----------------------------|
| `/login`      | Login          | Вход/регистрация           |
| `/` → `/schedule` | Schedule   | Расписание (по умолчанию)  |
| `/profile`    | Profile        | Профиль студента           |
| `/grades`     | Grades         | Успеваемость               |
| `/requests`   | Requests       | Заявки и справки           |
| `/notifications` | Notifications | Уведомления              |
| `/news`       | News           | Новости                    |

## 🎨 Стилизация

- **CSS Modules** для каждого компонента (`.module.css`)
- **Глобальные стили** в `src/index.css`
- Нет Tailwind CSS

## 🔧 Валидация

- **Zod** для валидации форм данных
- **React Hook Form** для управления состоянием форм

## 📝 Примечания

1. Все компоненты имеют `export default`
2. Импорты используют дефолтный экспорт: `import Component from './Component'`
3. Каждый компонент хранится вместе со своим CSS файлом в отдельной папке
4. Страница входа объединяет вход и регистрацию (переключение вкладками)
5. Регистрация не требует пользовательского ввода - данные выдаются автоматически
