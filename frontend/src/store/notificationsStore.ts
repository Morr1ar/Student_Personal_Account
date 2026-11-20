import { create } from 'zustand';
import { notificationsApi } from '../api/notifications';
import { getErrorMessage } from '../api/http';
import type { Notification } from '../types/notifications';

interface NotificationsState {
  notifications: Notification[];
  isLoading: boolean;
  error: string | null;
  fetchNotifications: () => Promise<void>;
  markAsRead: (id: string) => Promise<void>;
  markAllAsRead: () => Promise<void>;
}

export const useNotificationsStore = create<NotificationsState>((set) => ({
  notifications: [],
  isLoading: true,
  error: null,

  fetchNotifications: async () => {
    set({ isLoading: true, error: null });
    try {
      set({ notifications: await notificationsApi.getAll(), isLoading: false });
    } catch (e) {
      set({ error: getErrorMessage(e, 'Не удалось загрузить уведомления'), isLoading: false });
    }
  },

  markAsRead: async (id) => {
    await notificationsApi.markAsRead(id);
    set((state) => ({
      notifications: state.notifications.map((n) => (n.id === id ? { ...n, read: true } : n)),
    }));
  },

  markAllAsRead: async () => {
    await notificationsApi.markAllAsRead();
    set((state) => ({ notifications: state.notifications.map((n) => ({ ...n, read: true })) }));
  },
}));
