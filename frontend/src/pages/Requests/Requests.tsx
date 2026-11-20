import { useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useApplicationsStore } from '../../store';
import StateMessage from '../../components/common/StateMessage/StateMessage';
import type { ApplicationStatus } from '../../types/application';
import styles from './Requests.module.css';

const STATUS_LABEL: Record<ApplicationStatus, string> = {
  new: 'В обработке',
  processed: 'Обработано',
  done: 'Выполнено',
  archive: 'Архив',
};

const formatDate = (iso: string) => new Date(iso).toLocaleDateString('ru-RU');
const formatTime = (iso: string) => new Date(iso).toLocaleTimeString('ru-RU');

export default function Requests() {
  const { applications, isLoading, error, fetchApplications } = useApplicationsStore();

  useEffect(() => {
    fetchApplications();
  }, [fetchApplications]);

  const sorted = [...applications].sort((a, b) => b.createdAt.localeCompare(a.createdAt));

  return (
    <div className={styles.requestsPage}>
      <header className={styles.header}>
        <h1 className={styles.title}>Заявления</h1>
        <Link to="/requests/new" className={styles.addButton}>
          Добавить заявку
        </Link>
      </header>

      {error ? (
        <StateMessage error>{error}</StateMessage>
      ) : isLoading && applications.length === 0 ? (
        <StateMessage>Загрузка...</StateMessage>
      ) : sorted.length === 0 ? (
        <StateMessage>Заявлений пока нет</StateMessage>
      ) : (
        <div className={styles.tableWrap}>
          <table className={styles.table}>
            <thead>
              <tr>
                <th>№ заявления</th>
                <th>Дата подачи</th>
                <th>Дата изменения</th>
                <th>Тип заявки</th>
                <th>Статус</th>
                <th>Ответ исполнителя</th>
              </tr>
            </thead>
            <tbody>
              {sorted.map((app) => (
                <tr key={app.id}>
                  <td className={styles.number}>{app.number}</td>
                  <td className={styles.date}>
                    {formatDate(app.createdAt)}
                    <br />
                    {formatTime(app.createdAt)}
                  </td>
                  <td className={styles.date}>
                    {formatDate(app.updatedAt)}
                    <br />
                    {formatTime(app.updatedAt)}
                  </td>
                  <td className={styles.type}>{app.type}</td>
                  <td>
                    <span className={`${styles.status} ${styles[`status--${app.status}`]}`}>
                      {STATUS_LABEL[app.status]}
                    </span>
                  </td>
                  <td className={styles.response}>{app.response}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
