# Личный кабинет студента

Веб-приложение для управления учёбой и расписанием студента.

## 🚀 Быстрый старт

### Установка зависимостей

```bash
npm install
```

### Запуск разработки

```bash
npm run dev
```

Приложение будет доступно на `http://localhost:3000`

### Сборка для продакшена

```bash
npm run build
```

## 🧪 Тестирование

Все компоненты работают с заглушками (mocks) данных. Для тестирования:

1. Просто запустите `npm run dev`
2. Все API вызовы будут использовать mock-данные из `src/utils/mockData.ts`
3. Данные имитируют реальный бэкенд с задержкой в 300-500мс

## 📁 Структура проекта

```
src/
├── components/      # Переиспользуемые компоненты
│   ├── common/     # Универсальные: Button, Input, Card, Modal, Spinner, Badge
│   ├── auth/       # Вход/регистрация: LoginForm, RegisterForm
│   ├── schedule/   # Расписание: ScheduleList, ScheduleFilter
│   ├── grades/     # Успеваемость: GradeTable, GradeSummary
│   ├── requests/   # Заявки: RequestForm, RequestList
│   ├── notifications/ # Уведомления: NotificationBell, NewsCard
│   └── layout/     # Макет: Header, Sidebar, MainLayout
├── pages/          # Страницы приложения
├── hooks/          # Zustand хуки
├── store/          # Zustand stores
├── types/          # TypeScript типы
├── utils/          # Утилиты и mock-данные
└── routes/         # Маршрутизация
```

## 🔧 Технологии

- **React 18** + **TypeScript**
- **Vite** - быстрый сборщик
- **Zustand** - state management
- **React Router** - навигация
- **Tailwind CSS** - стилизация
- **Zod** - валидация форм

## 🎨 Стили

Используется модульный CSS (`.module.css`) с классами на русском:
- `styles.button` → `.button--primary button--md`
- Все стили определены в соответствующих `.module.css` файлах

## 📊 Mock-данные

Для тестирования без бэкенда используется `src/utils/mockData.ts`:
- Пользователь, расписание, оценки, заявки, уведомления
- Задержка 300-500мс для имитации сети

## 🔐 Аутентификация

По умолчанию работает с моками. Для реального API:
1. Установите `VITE_API_URL` в `.env`
2. Обновите `src/api/client.ts` для реальных запросов
3. В hooks замените `mockApi` на реальные функции

## 📝 Доступные тестовые данные

**Вход:**
- Логин: `student_ivanov`
- Пароль: `password123`

**Регистрация:**
```json
{
  "fio": "Петров Петр Петрович",
  "faculty": "Информационный",
  "department": "Прикладная математика",
  "chair": "Вычислительная математика",
  "course": 2,
  "group": "ИВМ-22",
  "login": "student_petrov",
  "password": "securepass123"
}
```

## 🛠 Разработка

### Добавление нового компонента

1. Создайте файл в соответствующей папке `components/`
2. Добавьте `.module.css` для стилей
3. Экспортируйте из index.ts (если нужно)

### Добавление новой страницы

1. Создайте файл в `pages/`
2. Добавьте маршрут в `routes/index.tsx`
3. Добавьте ссылку в `Sidebar.tsx`

## 📦 Паки для установки

```bash
npm install react-router-dom zustand zod axios react-hook-form
```

## 🔨 Команды npm

- `npm run dev` - запуск разработки
- `npm run build` - сборка для продакшена
- `npm run preview` - предпросмотр сборки
- `npm run lint` - проверка кода

## 📄 Лицензия

MIT
