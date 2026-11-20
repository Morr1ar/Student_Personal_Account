import Header from '../Header/Header';
import Sidebar from '../Sidebar/Sidebar';
import BottomNavigation from '../BottomNavigation/BottomNavigation';
import styles from './MainLayout.module.css';

export default function MainLayout({ children }: { children: React.ReactNode | null }) {
  return (
    <div className={styles.mainLayout}>
      <Header />
      <div className={styles.contentContainer}>
        <Sidebar />
        <main className={styles.mainContent}>{children}</main>
      </div>
      <BottomNavigation />
    </div>
  );
}
