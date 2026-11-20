import { create } from 'zustand';
import { newsApi } from '../api/news';
import { getErrorMessage } from '../api/http';
import type { NewsItem } from '../types/news';

interface NewsState {
  news: NewsItem[];
  isLoading: boolean;
  error: string | null;
  fetchNews: () => Promise<void>;
}

export const useNewsStore = create<NewsState>((set) => ({
  news: [],
  isLoading: true,
  error: null,

  fetchNews: async () => {
    set({ isLoading: true, error: null });
    try {
      set({ news: await newsApi.getAll(), isLoading: false });
    } catch (e) {
      set({ error: getErrorMessage(e, 'Не удалось загрузить новости'), isLoading: false });
    }
  },
}));
