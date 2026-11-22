import { useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuthStore, useNotificationsStore } from '../../store';
import { useDebtsStore } from '../../store/debtsStore';
import Card from '../../components/common/Card/Card';
import Badge from '../../components/common/Badge/Badge';
import { formatPhone } from '../../utils/phone';
import type { Gender, StudentStatus } from '../../types/user';
import styles from './Profile.module.css';

const GENDER_LABEL: Record<Gender, string> = {
  male: 'Мужской',
  female: 'Женский',
};

const STATUS_LABEL: Record<StudentStatus, string> = {
  active: 'активный',
  expelled: 'отчислен',
  graduate: 'выпускник',
  academic_leave: 'академический отпуск',
};

// Целевой приём тоже госбюджетное место
const LEARNING_TYPE_LABEL: Record<string, string> = {
  budget: 'Госбюджетное место',
  target: 'Госбюджетное место',
  paid: 'Платное',
};

const STUDY_FORM_LABEL: Record<string, string> = {
  full_time: 'Очная',
  part_time: 'Очно-заочная',
  extramural: 'Заочная',
};

const EMPTY = '—';

// 'YYYY-MM-DD' -> локальная дата (без сдвига из-за часового пояса)
function parseDate(value: string): Date {
  const [y, m, d] = value.split('-').map(Number);
  return new Date(y, m - 1, d);
}

function plural(n: number, forms: [string, string, string]): string {
  const mod10 = n % 10;
  const mod100 = n % 100;
  if (mod10 === 1 && mod100 !== 11) return forms[0];
  if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) return forms[1];
  return forms[2];
}

// «20 лет (26.06.2006)»
function formatAge(birthDate: string): string {
  const birth = parseDate(birthDate);
  const now = new Date();
  let age = now.getFullYear() - birth.getFullYear();
  const hadBirthday =
    now.getMonth() > birth.getMonth() ||
    (now.getMonth() === birth.getMonth() && now.getDate() >= birth.getDate());
  if (!hadBirthday) age -= 1;

  return `${age} ${plural(age, ['год', 'года', 'лет'])} (${birth.toLocaleDateString('ru-RU')})`;
}

// «27.10.2026 в 12:00»
function formatDateTime(iso: string): string {
  const date = new Date(iso);
  const time = date.toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' });
  return `${date.toLocaleDateString('ru-RU')} в ${time}`;
}

export default function Profile() {
  const user = useAuthStore((state) => state.user);
  const refreshProfile = useAuthStore((state) => state.refreshProfile);

  const {
    notifications,
    isLoading: notificationsLoading,
    error: notificationsError,
    fetchNotifications,
  } = useNotificationsStore();
  const { debts, isLoading: debtsLoading, error: debtsError, fetchDebts } = useDebtsStore();

  // При открытии страницы перечитываем профиль, чтобы данные были свежими
  useEffect(() => {
    refreshProfile();
    fetchNotifications();
    fetchDebts();
  }, [refreshProfile, fetchNotifications, fetchDebts]);

  if (!user) return null;

  // На странице профиля показываем 5 последних уведомлений, на странице «Уведомления» все
  const latestNotifications = [...notifications]
    .sort((a, b) => b.createdAt.localeCompare(a.createdAt))
    .slice(0, 5);
  const unreadCount = notifications.filter((n) => !n.read).length;

  return (
    <div className={styles.profilePage}>
      {/* Header Card - Personal Info */}
      <Card className={styles.headerCard}>
        <div className={styles.cardHeader}>
          <h1 className={styles.fullName}>{user.fio}</h1>

          <div className={styles.badgeGroup}>
            <Badge variant="info">{user.group}</Badge>
            <span className={styles.cardInfo}>Курс {user.course}</span>
            {user.status && <span className={styles.cardInfo}>{STATUS_LABEL[user.status]}</span>}
          </div>
        </div>

        <div className={styles.infoGrid}>
          <div className={styles.infoRow}>
            <span className={styles.label}>Логин (учебная почта)</span>
            <span className={styles.value}>{user.login}</span>
          </div>

          <div className={styles.infoRow}>
            <span className={styles.label}>Пол</span>
            <span className={styles.value}>{user.gender ? GENDER_LABEL[user.gender] : EMPTY}</span>
          </div>

          <div className={styles.infoRow}>
            <span className={styles.label}>Личный номер</span>
            <span className={styles.value}>{formatPhone(user.studentCardNumber ?? EMPTY)}</span>
          </div>

          <div className={styles.infoRow}>
            <span className={styles.label}>Личная почта</span>
            <span className={styles.value}>{user.email}</span>
          </div>

          <div className={styles.infoRow}>
            <span className={styles.label}>Возраст</span>
            <span className={styles.value}>{(user as any).birth_date ? formatAge((user as any).birth_date) : EMPTY}</span>
          </div>

          <div className={styles.infoRow}>
            <span className={styles.label}>Вид возмещения затрат</span>
            <span className={styles.value}>
              {user.learningType && LEARNING_TYPE_LABEL[user.learningType] ? LEARNING_TYPE_LABEL[user.learningType] : EMPTY}
            </span>
          </div>

          <div className={styles.infoRow}>
            <span className={styles.label}>Контактный номер</span>
            <span className={styles.value}>{formatPhone(user.phone) ?? EMPTY}</span>
          </div>
        </div>
      </Card>

      {/* Main Content Grid */}
      <div className={styles.mainGrid}>
        {/* Left Column */}
        <div className={styles.leftColumn}>
          {/* Education Info */}
          <Card title="Информация об обучении">
            <div className={styles.educationInfo}>
              <div className={styles.infoRow}>
                <span className={styles.label}>Формирующее подразделение</span>
                <span className={styles.value}>{user.faculty}</span>
              </div>

              <div className={styles.infoRow}>
                <span className={styles.label}>Выпускающее подразделение</span>
                <span className={styles.value}>{user.chair}</span>
              </div>

              <div className={styles.infoRow}>
                <span className={styles.label}>Направление подготовки (специальность)</span>
                <span className={styles.value}>{user.department}</span>
              </div>

              <div className={styles.infoRow}>
                <span className={styles.label}>Форма обучения</span>
                <span className={styles.value}>{(user as any).study_form ? STUDY_FORM_LABEL[(user as any).study_form] : EMPTY}</span>
              </div>
            </div>
          </Card>

          {/* Academic Debts */}
          <Card title="Академические задолженности">
            {debtsError ? (
              <div className={styles.emptyState}>
                <p>{debtsError}</p>
              </div>
            ) : debtsLoading && debts.length === 0 ? (
              <div className={styles.emptyState}>
                <p>Загрузка...</p>
              </div>
            ) : debts.length === 0 ? (
              <div className={styles.emptyState}>
                <p>Академических задолженностей нет</p>
              </div>
            ) : (
              <ul className={styles.debtList}>
                {debts.map((debt) => (
                  <li key={debt.id} className={styles.debtItem}>
                    <span className={styles.debtSubject}>{debt.subject}</span>
                    <span className={styles.debtDeadline}>
                      до {parseDate(debt.deadline).toLocaleDateString('ru-RU')}
                    </span>
                  </li>
                ))}
              </ul>
            )}
          </Card>
        </div>

        {/* Right Column */}
        <div className={styles.rightColumn}>
          {/* Notifications */}
          <Card title="Уведомления">
            <div className={styles.notificationsHeader}>
              <span className={styles.notificationsCount}>
                {unreadCount > 0 ? `${unreadCount} новых` : 'Нет новых'}
              </span>
              <Link to="/notifications" className={styles.seeAllLink}>Все уведомления →</Link>
            </div>

            {notificationsError ? (
              <div className={styles.emptyState}>
                <p>{notificationsError}</p>
              </div>
            ) : notificationsLoading && notifications.length === 0 ? (
              <div className={styles.emptyState}>
                <p>Загрузка...</p>
              </div>
            ) : latestNotifications.length === 0 ? (
              <div className={styles.emptyState}>
                <p>Нет уведомлений</p>
              </div>
            ) : (
              <div className={styles.notificationList}>
                {latestNotifications.map((notification) => (
                  <div key={notification.id} className={styles.notificationItem}>
                    <div className={styles.notificationIcon}>
                      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                        <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9" />
                        <path d="M13.73 21a2 2 0 0 1-3.46 0" />
                      </svg>
                    </div>
                    <div className={styles.notificationContent}>
                      <span className={styles.notificationTitle}>{notification.title}</span>
                      <span className={styles.notificationDate}>{formatDateTime(notification.createdAt)}</span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </Card>
        </div>
      </div>
    </div>
  );
};
