import { useEffect } from 'react';
import { useNewsStore } from '../../store';
import StateMessage from '../../components/common/StateMessage/StateMessage';
import styles from './News.module.css';

const isSameDay = (a: Date, b: Date) =>
  a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth() && a.getDate() === b.getDate();

// Сегодня / вчера: показываем время, раньше: показываем дату
function formatNewsDate(iso: string) {
  const date = new Date(iso);
  const now = new Date();
  const yesterday = new Date(now.getFullYear(), now.getMonth(), now.getDate() - 1);
  const time = date.toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' });

  if (isSameDay(date, now)) return `Сегодня в ${time}`;
  if (isSameDay(date, yesterday)) return `Вчера в ${time}`;

  return date.toLocaleDateString('ru-RU', {
    day: 'numeric',
    month: 'long',
    year: date.getFullYear() === now.getFullYear() ? undefined : 'numeric',
  });
}

export default function News() {
  const { news, isLoading, error, fetchNews } = useNewsStore();

  useEffect(() => {
    fetchNews();
  }, [fetchNews]);

  const sorted = [...news].sort((a, b) => b.date.localeCompare(a.date));

  return (
    <div className={styles.newsPage}>
      <h1 className={styles.newsTitle}>Новости</h1>

      {error ? (
        <StateMessage error>{error}</StateMessage>
      ) : isLoading && news.length === 0 ? (
        <StateMessage>Загрузка...</StateMessage>
      ) : sorted.length === 0 ? (
        <StateMessage>Новостей пока нет</StateMessage>
      ) : (
        <ul className={styles.newsList}>
          {sorted.map((item) => (
            <li key={item.id}>
              <article className={styles.newsCard}>
                <time className={styles.newsDate} dateTime={item.date}>
                  {formatNewsDate(item.date)}
                </time>
                <h2 className={styles.newsItemTitle}>{item.title}</h2>
                <p className={styles.newsText}>{item.text}</p>
              </article>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
