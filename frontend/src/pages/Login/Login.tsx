import { Navigate } from 'react-router-dom';
import { useAuthStore } from '../../store';
import LoginForm from '../../components/auth/LoginForm/LoginForm';
import styles from './Login.module.css';

export default function Login() {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);

  // Как только вход выполнен — всегда уходим на расписание
  if (isAuthenticated) return <Navigate to="/schedule" replace />;

  return (
    <div className={styles.loginPage}>
      <div className={styles.loginContainer}>
        <div className={styles.loginHeader}>
          <h1 className={styles.loginTitle}>Личный кабинет студента</h1>
          <p className={styles.loginSubtitle}>Управление учёбой и расписанием</p>
        </div>

        <LoginForm />
      </div>
    </div>
  );
}
