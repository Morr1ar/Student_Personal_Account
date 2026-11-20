import { USE_MOCK } from './config';
import { http } from './http';
import { mockApi } from './mock';
import type { Notification } from '../types/notifications';

export const notificationsApi = {
  getAll: (): Promise<Notification[]> =>
    USE_MOCK ? mockApi.notifications.getAll() : http.get<Notification[]>('/notifications'),

  markAsRead: (id: string): Promise<void> =>
    USE_MOCK ? mockApi.notifications.markAsRead(id) : http.post<void>(`/notifications/${id}/read`),

  markAllAsRead: (): Promise<void> =>
    USE_MOCK ? mockApi.notifications.markAllAsRead() : http.post<void>('/notifications/read-all'),
};
