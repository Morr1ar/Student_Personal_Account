import type { HTMLAttributes, ReactNode } from 'react';
import styles from './Badge.module.css';

interface BadgeProps extends Omit<HTMLAttributes<HTMLSpanElement>, 'variant' | 'size'> {
  children: ReactNode;
  variant?: 'default' | 'success' | 'warning' | 'error' | 'info';
  size?: 'sm' | 'md';
}

export default function Badge({ 
  children, 
  variant = 'default', 
  size = 'sm',
  className = ''
}: BadgeProps) {
  const variantClass = `badge--${variant}`;
  const sizeClass = `badge--${size}`;

  return (
    <span className={`${styles.badge} ${variantClass} ${sizeClass} ${className}`}>
      {children}
    </span>
  );
};
