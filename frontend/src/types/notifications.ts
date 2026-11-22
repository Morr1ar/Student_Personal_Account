export type NotificationType = 'news' | 'deadline' | 'schedule_change' | 'request_status' | 'system';

// Ответ GET /api/notifications
export interface Notification {
  id: string;
  title: string;
  message: string;
  createdAt: string;
  read: boolean;
}

export interface NewsItem {
  id: string;
  title: string;
  content: string;
  author: string;
  publishedAt: string;
  imageUrl?: string;
  tags?: string[];
}
