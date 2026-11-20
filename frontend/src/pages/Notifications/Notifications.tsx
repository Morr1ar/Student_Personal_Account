import { useEffect } from 'react';
import { useNotificationsStore } from '../../store';
import Card from '../../components/common/Card/Card';
import StateMessage from '../../components/common/StateMessage/StateMessage';
import styles from './Notifications.module.css';

export default function Notifications() {
  const { notifications, isLoading, error, fetchNotifications } = useNotificationsStore();

  useEffect(() => {
    fetchNotifications();
  }, [fetchNotifications]);

  return (
    <div className={styles.notificationsPage}>
      <h1 className={styles.pageTitle}>Уведомления</h1>

      {error ? (
        <StateMessage error>{error}</StateMessage>
      ) : isLoading && notifications.length === 0 ? (
        <StateMessage>Загрузка...</StateMessage>
      ) : notifications.length === 0 ? (
        <StateMessage>Нет уведомлений</StateMessage>
      ) : (
        <Card>
          <div className={styles.notificationList}>
            {notifications.map((notification) => (
              <div key={notification.id} className={styles.notificationItem}>
                <div className={styles.notificationIcon}>
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9" />
                    <path d="M13.73 21a2 2 0 0 1-3.46 0" />
                  </svg>
                </div>
                <div className={styles.notificationContent}>
                  <span className={styles.notificationTitle}>{notification.title}</span>
                  <p className={styles.notificationMessage}>{notification.message}</p>
                  <span className={styles.notificationDate}>
                    {new Date(notification.createdAt).toLocaleDateString('ru-RU')}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </Card>
      )}
    </div>
  );
}
