import { NavLink } from 'react-router-dom';
import { navigation } from '../navigation';
import styles from './BottomNavigation.module.css';

export default function BottomNavigation() {
  return (
    <nav className={styles.bottomNav} aria-label="Основное меню">
      <div className={styles.navContainer}>
        {navigation.map((item) => (
          <NavLink
            key={item.name}
            to={item.href}
            aria-label={item.name}
            title={item.name}
            className={({ isActive }) => `${styles.navLink} ${isActive ? styles['navLink--active'] : ''}`}
          >
            <svg className={styles.navIcon} fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d={item.icon} />
            </svg>
          </NavLink>
        ))}
      </div>
    </nav>
  );
}
