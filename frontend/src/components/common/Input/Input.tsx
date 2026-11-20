import type { ReactNode } from 'react';
import { forwardRef } from 'react';
import styles from './Input.module.css';

interface InputProps {
  label?: string;
  error?: string;
  icon?: ReactNode;
  id: string;
  name?: string;
  placeholder?: string;
  type?: string;
  value?: string | number;
  min?: string | number;
  max?: string | number;
  onChange?: (e: React.ChangeEvent<HTMLInputElement>) => void;
  onBlur?: (e: React.FocusEvent<HTMLInputElement>) => void;
  className?: string;
  autoComplete?: string;
}

export default forwardRef<HTMLInputElement, InputProps>(function Input(
  { label, error, className = '', icon, id, name, placeholder, type = 'text', value, min, max, onChange, onBlur, autoComplete, ...inputProps }: InputProps,
  ref
) {
  return (
    <div className={styles.inputWrapper}>
      {label && (
        <label htmlFor={id} className={styles.inputLabel}>
          {label}
        </label>
      )}
      <div className={`${styles.inputContainer} ${icon ? styles['inputContainer--withIcon'] : ''}`}>
        <input
          ref={ref}
          id={id}
          name={name}
          placeholder={placeholder}
          type={type}
          value={value}
          min={min}
          max={max}
          onChange={onChange}
          onBlur={onBlur}
          autoComplete={autoComplete}
          className={`${styles.inputBase} ${className}`}
          {...inputProps}
        />
      </div>
      {error && <p className={styles.inputError}>{error}</p>}
    </div>
  );
});
