export type NotificationType = 'news' | 'deadline' | 'schedule_change' | 'request_status' | 'system';

export interface Notification {
  id: string;
  type: NotificationType;
  title: string;
  message: string;
  createdAt: string;
  read: boolean;
  link?: string;
  priority?: 'low' | 'normal' | 'high';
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
