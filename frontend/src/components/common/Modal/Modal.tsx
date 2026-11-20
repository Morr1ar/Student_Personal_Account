import { createPortal } from 'react-dom';
import type { HTMLAttributes, ReactNode } from 'react';
import styles from './Modal.module.css';

interface ModalProps extends Omit<HTMLAttributes<HTMLDivElement>, 'isOpen'> {
  isOpen: boolean;
  onClose: () => void;
  title: string;
  children: ReactNode;
  size?: 'sm' | 'md' | 'lg';
}

export default function Modal({ 
  isOpen, 
  onClose, 
  title, 
  children,
  size = 'md',
  className = ''
}: ModalProps) {
  if (!isOpen) return null;

  const sizeClass = `modalPanel--${size}`;

  return createPortal(
    <div className={styles.modalOverlay} role="dialog" aria-modal="true">
      <div className={styles.modalBackdrop} onClick={onClose} />
      <div className={`${styles.modalPanel} ${sizeClass} ${className}`}>
        <div className={styles.modalDialog}>
          <div className={styles.modalHeader}>
            <h3 className={styles.modalHeaderTitle}>{title}</h3>
          </div>
          <div className={styles.modalBody}>
            {children}
          </div>
        </div>
      </div>
    </div>,
    document.body
  );
};
