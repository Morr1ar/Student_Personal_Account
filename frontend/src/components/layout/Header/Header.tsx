import { useAuthStore } from '../../../store';
import UserMenu from '../UserMenu/UserMenu';
import styles from './Header.module.css';

export default function Header() {
  const { user } = useAuthStore();

  return (
    <header className={styles.header}>
      <div className={styles.headerContent}>
        {/* Logo */}
        <div className={styles.logoContainer}>
          <svg width="32" height="32" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <circle cx="12" cy="12" r="10" stroke="#06b6d4" strokeWidth="2"/>
            <ellipse cx="12" cy="12" rx="8" ry="4" stroke="#06b6d4" strokeWidth="2" transform="rotate(0 12 12)"/>
            <ellipse cx="12" cy="12" rx="8" ry="4" stroke="#06b6d4" strokeWidth="2" transform="rotate(60 12 12)"/>
            <ellipse cx="12" cy="12" rx="8" ry="4" stroke="#06b6d4" strokeWidth="2" transform="rotate(120 12 12)"/>
          </svg>
        </div>

        {/* User Info */}
        {user && (
          <div className={styles.userInfo}>
            <UserMenu />
          </div>
        )}
      </div>
    </header>
  );
};
