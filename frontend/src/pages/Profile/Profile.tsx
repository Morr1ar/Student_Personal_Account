import type { StudentProfile } from '../../types/user';
import { useAuthStore } from '../../store';
import Card from '../../components/common/Card/Card';
import Badge from '../../components/common/Badge/Badge';
import styles from './Profile.module.css';

interface UserProfile extends Omit<StudentProfile, 'id' | 'createdAt' | 'updatedAt'> {
  email?: string;
  gender?: 'male' | 'female';
  personalNumber?: string;
  age?: number;
  birthDate?: Date;
  reimbursementType?: 'state-funded' | 'contract' | 'other';
  contactNumber?: string;
}

export default function Profile() {
  const userProfile = useAuthStore((state) => state.user);

  if (!userProfile) return null;

  const profileData: UserProfile = {
    fio: userProfile.fio,
    group: userProfile.group,
    faculty: userProfile.faculty,
    department: userProfile.department,
    chair: userProfile.chair,
    course: userProfile.course,
    email: `${userProfile.fio.toLowerCase().replace(' ', '.')}@edu.mirea.ru`,
    gender: 'male',
    personalNumber: Math.random().toString(36).substring(2, 10).toUpperCase(),
    age: 20,
    birthDate: new Date('2006-06-26'),
    reimbursementType: 'state-funded',
    contactNumber: '+7 (***) ***-**52'
  };

  return (
    <div className={styles.profilePage}>
      {/* Header Card - Personal Info */}
      <Card className={styles.headerCard}>
        <div className={styles.cardHeader}>
          <h1 className={styles.fullName}>{userProfile.fio}</h1>

          <div className={styles.badgeGroup}>
            <Badge variant="info">ИКБО-11-24</Badge>
            <span className={styles.cardInfo}>Курс {profileData.course}</span>
            <span className={styles.cardInfo}>активный</span>
          </div>
        </div>

        <div className={styles.infoGrid}>
          <div className={styles.infoRow}>
            <span className={styles.label}>Логин</span>
            <span className={styles.value}>{profileData.email}</span>
          </div>

          <div className={styles.infoRow}>
            <span className={styles.label}>Пол</span>
            <span className={styles.value}>
              {profileData.gender === 'male' ? 'Мужской' : 'Женский'}
            </span>
          </div>

          <div className={styles.infoRow}>
            <span className={styles.label}>Личный номер</span>
            <span className={styles.value}>{profileData.personalNumber}</span>
          </div>

          <div className={styles.infoRow}>
            <span className={styles.label}>Почта</span>
            <span className={styles.value}>{profileData.email}</span>
          </div>

          <div className={styles.infoRow}>
            <span className={styles.label}>Возраст</span>
            <span className={styles.value}>
              {profileData.age} лет ({profileData.birthDate?.toLocaleDateString('ru-RU')})
            </span>
          </div>

          <div className={styles.infoRow}>
            <span className={styles.label}>Вид возмещения затрат</span>
            <span className={styles.value}>
              {profileData.reimbursementType === 'state-funded' ? 'Госбюджетное место' : 'Платное'}
            </span>
          </div>

          <div className={styles.infoRow}>
            <span className={styles.label}>Контактный номер</span>
            <span className={styles.value}>{profileData.contactNumber}</span>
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
                <span className={styles.value}>Институт информационных технологий</span>
              </div>

              <div className={styles.infoRow}>
                <span className={styles.label}>Выпускающее подразделение</span>
                <span className={styles.value}>Базовая кафедра № 231 - информационные процессы и системы</span>
              </div>

              <div className={styles.infoRow}>
                <span className={styles.label}>Направление подготовки (специальность)</span>
                <span className={styles.value}>Программная инженерия (Разработка программных продуктов и проектирование информационных систем)</span>
              </div>

              <div className={styles.infoRow}>
                <span className={styles.label}>Форма обучения</span>
                <span className={styles.value}>Очная</span>
              </div>

              <div className={styles.infoRow}>
                <span className={styles.label}>Целевой прием</span>
                <span className={styles.value}>Нет</span>
              </div>
            </div>
          </Card>

          {/* Academic Debts (Empty) */}
          <Card title="Академические задолженности">
            <div className={styles.emptyState}>
              <p>Академических задолжностей нет</p>
            </div>
          </Card>
        </div>

        {/* Right Column */}
        <div className={styles.rightColumn}>


          {/* Notifications */}
          <Card title="Уведомления">
            <div className={styles.notificationsHeader}>
              <span className={styles.notificationsCount}>5 новых</span>
              <a href="/notifications" className={styles.seeAllLink}>Все уведомления →</a>
            </div>

            <div className={styles.notificationList}>
              {[1, 2, 3, 4, 5].map((index) => (
                <div key={index} className={styles.notificationItem}>
                  <div className={styles.notificationIcon}>
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9" />
                      <path d="M13.73 21a2 2 0 0 1-3.46 0" />
                    </svg>
                  </div>
                  <div className={styles.notificationContent}>
                    <span className={styles.notificationTitle}>Изменился статус заявки</span>
                    <span className={styles.notificationDate}>27.10.2026 в 00:00</span>
                  </div>
                </div>
              ))}
            </div>
          </Card>
        </div>
      </div>
    </div>
  );
};
