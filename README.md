# Личный кабинет студента (STMS)

Клиентская часть веб-приложения для личного кабинета студента, разработанная на React + TypeScript. Приложение обеспечивает доступ к расписанию, успеваемости, уведомлениям и заявкам через защищённый API.

## Архитектура

**Frontend:**
- React 18 + Vite (быстрая разработка и сборка)
- TypeScript для типобезопасности
- Zustand для управления состоянием
- React Router для навигации
- CSS Modules для изоляции стилей

**Backend:** FastAPI (Python) с PostgreSQL и SQLAlchemy ORM

## Запуск

### Бэкенд
```bash
cd backend
uv run uvicorn backend.app.main:app --reload --port 8000
```

### Фронтенд
```bash
cd frontend
npm install
npm run dev
```

Приложение доступно по адресу `http://localhost:3000`.

## 📁 Структура проекта

```
AI_Student_Personal_Account/
├── backend/          # Серверная часть (FastAPI)
│   ├── app/          # Основной код приложения
│   │   ├── routers/  # API роутеры
│   │   ├── models/   # SQLAlchemy модели
│   │   └── schemas/  # Pydantic схемы
│   └── .venv/        # Виртуальное окружение Python
├── frontend/         # Клиентская часть (React)
│   ├── src/
│   │   ├── api/      # API клиенты и mock-данные
│   │   ├── components/  # Reusable компоненты
│   │   ├── pages/    # Страницы приложения
│   │   ├── store/    # Zustand stores
│   │   └── types/    # TypeScript интерфейсы
│   └── public/       # Статические файлы
├── REPORT/           # Отчёт по курсовой
└── README.md         # Этот файл
```

## Настройка

### Переменные окружения

**Frontend (`.env` в папке frontend):**
```env
VITE_API_URL=http://localhost:8000/api
VITE_USE_MOCK=false  # true для тестовых данных, false для реального API
```

## Технологии

- **Frontend:** React 18, TypeScript 5, Vite 5, Zustand, React Hook Form
- **Backend:** FastAPI 0.104, SQLAlchemy, PostgreSQL 17, Pydantic
- **DevOps:** uv (Python менеджер), npm

## Тестовые данные

Для входа используйте:
- Логин: `smirnov.ad@example.net`
- Пароль: `password123`

##  Разработка

### Команды npm
- `npm run dev` — запуск в режиме разработки
- `npm run build` — сборка для продакшена

### Команды Python
- `uv pip install -r requirements.txt` — установка зависимостей
- `uv run uvicorn backend.app.main:app --reload` — запуск сервера
