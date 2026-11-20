// true  -> фейковые данные из api/mock.ts
// false -> настоящие запросы на бэкенд
// Переключается в файле .env: VITE_USE_MOCK=false (после смены перезапустите npm run dev)
export const USE_MOCK = import.meta.env.VITE_USE_MOCK !== 'false';

export const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:3000/api';
