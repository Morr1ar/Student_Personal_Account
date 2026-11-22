uv sync
Создать бд в postgresql mgimo_challenge
cd backend 
alembic upgrade head
cd ..
Заполнить .env файл по примеру .env.example (DATABASE_NAME = mgimo_challenge
USER_PASSWORD = XXX
DATABASE_USER_NAME = postgres
DATABASE_LOCATION = localhost
DATABASE_PORT = 5432
secret_key_oauth = "SDFG"
)
Запустить бекенд uv run uvicorn backend.app.main:app --reload --port 8000

Часть фронтенда
cd frontend
npm install
npm run dev



Для поднятия контейнера использовать docker compose up --build
