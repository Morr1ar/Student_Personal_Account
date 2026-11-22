import { useEffect, useRef, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { useAuthStore } from '../../../store';
import EditProfileModal from '../../profile/EditProfileModal/EditProfileModal';
import type { EditKind } from '../../profile/EditProfileModal/EditProfileModal';
import styles from './UserMenu.module.css';

export default function UserMenu() {
  const [isOpen, setIsOpen] = useState(false);
  const [editKind, setEditKind] = useState<EditKind | null>(null);
  const { user, logout } = useAuthStore();
  const { pathname } = useLocation();
  const navigate = useNavigate();

  const buttonRef = useRef<HTMLButtonElement>(null);
  const dropdownRef = useRef<HTMLDivElement>(null);

  // Переход на другую страницу закрывает меню
  // (шапка не перерисовывается при смене страницы, поэтому само оно не закрылось бы)
  useEffect(() => {
    setIsOpen(false);
  }, [pathname]);

  // Пока меню открыто: клик мимо него и Esc тоже закрывают его
  useEffect(() => {
    if (!isOpen) return;

    const onPointerDown = (e: PointerEvent) => {
      const target = e.target as Node;
      if (buttonRef.current?.contains(target) || dropdownRef.current?.contains(target)) return;
      setIsOpen(false);
    };
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setIsOpen(false);
    };

    document.addEventListener('pointerdown', onPointerDown);
    document.addEventListener('keydown', onKeyDown);
    return () => {
      document.removeEventListener('pointerdown', onPointerDown);
      document.removeEventListener('keydown', onKeyDown);
    };
  }, [isOpen]);

  if (!user) return null;

  const fioParts = user.fio.split(' ').filter(Boolean);
  const shortFio = fioParts[1] ? `${fioParts[0]} ${fioParts[1][0]}.` : (fioParts[0] ?? '');

  // Выхода на сервере нет: logout просто удаляет токен
  const handleLogout = () => {
    logout();
    navigate('/login', { replace: true });
  };

  // Закрываем выпадающее меню и открываем окно изменения данных
  const openEdit = (kind: EditKind) => {
    setIsOpen(false);
    setEditKind(kind);
  };

  return (
    <>
      <button
        ref={buttonRef}
        type="button"
        className={styles.userMenuButton}
        onClick={() => setIsOpen(!isOpen)}
        aria-label="User menu"
        aria-expanded={isOpen}
      >
        <div className={styles.userAvatar}>
          <svg className={styles.userAvatarIcon} viewBox="0 0 24 24" fill="none" stroke="currentColor"
               strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
            <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" />
            <circle cx="12" cy="7" r="4" />
          </svg>
        </div>
        <span className={styles.userName}>{shortFio}</span>
        <svg
          className={`${styles.dropdownIcon} ${isOpen ? styles['dropdownIcon--open'] : ''}`}
          width="16"
          height="16"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="2"
        >
          <path d={isOpen ? "M18 15l-6-6-6 6" : "M6 9l6 6 6-6"} />
        </svg>
      </button>

      {isOpen && (
        <div ref={dropdownRef} className={styles.userDropdown}>
          {user.studentCardNumber && (
            <div className={styles.dropdownHeader}>
              <span className={styles.userNumber}>{user.studentCardNumber}</span>
            </div>
          )}

          <div className={styles.dropdownMenu}>
            <button type="button" className={styles.menuItem} onClick={() => openEdit('email')}>
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <rect x="2" y="4" width="20" height="16" rx="2" />
                <path d="m22 7-10 7L2 7" />
              </svg>
              Изменить e-mail
            </button>

            <button type="button" className={styles.menuItem} onClick={() => openEdit('password')}>
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
              </svg>
              Изменить пароль
            </button>

            <button type="button" className={styles.menuItem} onClick={() => openEdit('phone')}>
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/>
              </svg>
              Изменить телефон
            </button>

            <button
              type="button"
              className={styles.menuItem}
              onClick={() => {
                setIsOpen(false);
                handleLogout();
              }}
            >
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>
                <polyline points="16 17 21 12 16 7"/>
                <line x1="21" y1="12" x2="9" y2="12"/>
              </svg>
              Выйти
            </button>
          </div>
        </div>
      )}

      {/* Вне выпадающего блока: при закрытии меню окно не должно исчезать */}
      {editKind && <EditProfileModal kind={editKind} onClose={() => setEditKind(null)} />}
    </>
  );
};
