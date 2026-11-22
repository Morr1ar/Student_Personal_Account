import { API_URL } from './config';

// Единственное место, где приложение ходит на сервер.
// Делает fetch, подставляет токен, разбирает JSON и ошибки.

export class ApiError extends Error {
  status: number;

  constructor(status: number, message: string) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

interface HttpHandlers {
  getToken: () => string | null;
  onUnauthorized: () => void;
}

let handlers: HttpHandlers = {
  getToken: () => null,
  onUnauthorized: () => {},
};

// Вызывается один раз в store/authStore.ts: так http не зависит от стора
export function configureHttp(next: Partial<HttpHandlers>) {
  handlers = { ...handlers, ...next };
}

async function request<T>(method: string, path: string, body?: unknown): Promise<T> {
  const headers: Record<string, string> = { Accept: 'application/json' };
  if (body !== undefined) headers['Content-Type'] = 'application/json';

  const token = handlers.getToken();
  if (token) headers.Authorization = `Bearer ${token}`;

  let response: Response;
  try {
    response = await fetch(`${API_URL}${path}`, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  } catch {
    throw new ApiError(0, 'Нет соединения с сервером');
  }

  if (!response.ok) {
    if (response.status === 401) handlers.onUnauthorized();

    let message = response.statusText || 'Ошибка запроса';
    try {
      const data = await response.json();
      if (data && typeof data.message === 'string') message = data.message;
      else if (data && typeof data.detail === 'string') message = data.detail; // так отвечает FastAPI
    } catch {
      // тело ответа не JSON — оставляем statusText
    }
    throw new ApiError(response.status, message);
  }

  if (response.status === 204) return undefined as T;
  return (await response.json()) as T;
}

export const http = {
  get: <T>(path: string) => request<T>('GET', path),
  post: <T>(path: string, body?: unknown) => request<T>('POST', path, body),
  put: <T>(path: string, body?: unknown) => request<T>('PUT', path, body),
  patch: <T>(path: string, body?: unknown) => request<T>('PATCH', path, body),
  delete: <T>(path: string) => request<T>('DELETE', path),
};

export function getErrorMessage(error: unknown, fallback: string): string {
  return error instanceof Error && error.message ? error.message : fallback;
}
