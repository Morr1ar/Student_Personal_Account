
import { useNavigate, useLocation } from 'react-router-dom';
import LoginForm from '../../components/auth/LoginForm/LoginForm';
import styles from './Login.module.css';

export default function Login() {
  const navigate = useNavigate();
  const location = useLocation();

  const from = (location.state as any)?.from?.pathname || '/schedule';

  return (
    <div className={styles.loginPage}>
      <div className={styles.loginContainer}>
        <div className={styles.loginHeader}>
          <h1 className={styles.loginTitle}>Личный кабинет студента</h1>
          <p className={styles.loginSubtitle}>Управление учёбой и расписанием</p>
        </div>

        <LoginForm 
          onSwitchToRegister={() => {}} 
          onSuccess={() => navigate(from, { replace: true })}
        />
      </div>
    </div>
  );
};
