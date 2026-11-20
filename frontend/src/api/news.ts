import { USE_MOCK } from './config';
import { http } from './http';
import { mockApi } from './mock';
import type { NewsItem } from '../types/news';

export const newsApi = {
  getAll: (): Promise<NewsItem[]> =>
    USE_MOCK ? mockApi.news.getAll() : http.get<NewsItem[]>('/news'),
};
