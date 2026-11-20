import type { HTMLAttributes, ReactNode } from 'react';
import styles from './Card.module.css';

interface CardProps extends Omit<HTMLAttributes<HTMLDivElement>, 'title'> {
  children: ReactNode;
  className?: string;
  title?: string;
}

export default function Card({ children, className = '', title }: CardProps) {
  return (
    <div className={`${styles.card} ${className}`}>
      {title && (
        <div className={styles.cardWithTitle}>
          <div className={styles.cardHeader}>
            <h3 className={styles.cardTitle}>{title}</h3>
          </div>
          <div className={styles.cardContent}>
            {children}
          </div>
        </div>
      )}
      {!title && (
        <div className={styles.cardContent}>
          {children}
        </div>
      )}
    </div>
  );
};
