import type { ReactNode } from 'react';
import styles from './StateMessage.module.css';

// Единый блок для «Загрузка...», «Ничего нет» и ошибок
export default function StateMessage({ children, error = false }: { children: ReactNode; error?: boolean }) {
  return (
    <div className={`${styles.message} ${error ? styles.error : ''}`} role={error ? 'alert' : 'status'}>
      {children}
    </div>
  );
}
