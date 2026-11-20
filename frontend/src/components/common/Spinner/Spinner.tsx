import type { HTMLAttributes } from 'react';
import styles from './Spinner.module.css';

interface SpinnerProps extends Omit<HTMLAttributes<HTMLDivElement>, 'size'> {
  size?: 'sm' | 'md' | 'lg';
}

export default function Spinner({ size = 'md', className = '' }: SpinnerProps) {
  const sizeClass = `spinner--${size}`;

  return (
    <div className={`${styles.spinnerContainer} ${className}`}>
      <div className={`${styles.spinner} ${sizeClass}`} />
    </div>
  );
};
