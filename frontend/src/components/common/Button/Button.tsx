import type { ButtonHTMLAttributes, ReactNode } from 'react';
import styles from './Button.module.css';

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'outline' | 'danger';
  size?: 'sm' | 'md' | 'lg';
  children: ReactNode;
}

export default function Button({ 
  variant = 'primary', 
  size = 'md', 
  className = '', 
  children,
  type,
  disabled, 
  ...buttonProps 
}: ButtonProps) {
  const baseStyles = `${styles.button}`;
  const variantClass = `button--${variant}`;
  const sizeClass = `button--${size}`;

  return (
    <button
      className={`${baseStyles} ${variantClass} ${sizeClass} ${className}`}
      type={type}
      disabled={disabled}
      {...buttonProps}
    >
      {children}
    </button>
  );
};
