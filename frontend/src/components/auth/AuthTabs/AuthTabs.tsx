import { useState } from 'react';
import styles from './AuthTabs.module.css';

type AuthTabsProps = {
  onLoginClick: () => void;
  onRegisterClick: () => void;
};

export default function AuthTabs({ onLoginClick, onRegisterClick }: AuthTabsProps) {
  const [activeTab, setActiveTab] = useState<'login' | 'register'>('login');

  return (
    <div className={styles.authTabsWrapper}>
      <button
        onClick={() => {
          setActiveTab('login');
          onLoginClick();
        }}
        className={`${styles.authTabButton} ${activeTab === 'login' ? styles['authTabButton--active'] : ''}`}
      >
        Вход
      </button>
      <button
        onClick={() => {
          setActiveTab('register');
          onRegisterClick();
        }}
        className={`${styles.authTabButton} ${activeTab === 'register' ? styles['authTabButton--active'] : ''}`}
      >
        Регистрация
      </button>
    </div>
  );
};
