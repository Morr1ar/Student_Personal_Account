import { useEffect, useRef, useState } from 'react';
import type { FormEvent } from 'react';
import { createPortal } from 'react-dom';
import { useAuthStore } from '../../../store';
import { getErrorMessage } from '../../../api/http';
import Input from '../../common/Input/Input';
import Button from '../../common/Button/Button';
import styles from './EditProfileModal.module.css';

export type EditKind = 'email' | 'phone' | 'password';

type Field = 'email' | 'phone' | 'currentPassword' | 'newPassword' | 'repeatPassword';

const TITLES: Record<EditKind, string> = {
  email: 'Изменить личную почту',
  phone: 'Изменить телефон',
  password: 'Изменить пароль',
};

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const MIN_PASSWORD_LENGTH = 6;

// Приводит телефон к виду +7 (999) 123-45-67 или возвращает null, если номер неверный
function normalizePhone(raw: string): string | null {
  let digits = raw.replace(/\D/g, '');
  if (digits.length === 11 && (digits[0] === '7' || digits[0] === '8')) digits = digits.slice(1);
  if (digits.length !== 10) return null;
  return `+7 (${digits.slice(0, 3)}) ${digits.slice(3, 6)}-${digits.slice(6, 8)}-${digits.slice(8)}`;
}

interface Props {
  kind: EditKind;
  onClose: () => void;
}

export default function EditProfileModal({ kind, onClose }: Props) {
  const user = useAuthStore((state) => state.user);
  const updateEmail = useAuthStore((state) => state.updateEmail);
  const updatePhone = useAuthStore((state) => state.updatePhone);
  const changePassword = useAuthStore((state) => state.changePassword);

  const [email, setEmail] = useState(user?.email ?? '');
  const [phone, setPhone] = useState(user?.phone ?? '');
  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [repeatPassword, setRepeatPassword] = useState('');

  const [fieldErrors, setFieldErrors] = useState<Partial<Record<Field, string>>>({});
  const [formError, setFormError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [done, setDone] = useState(false);

  const firstFieldRef = useRef<HTMLInputElement>(null);

  // Всегда актуальный onClose, не пересоздавая подписку на Esc
  const onCloseRef = useRef(onClose);
  useEffect(() => {
    onCloseRef.current = onClose;
  });

  // Фокус в первое поле, Esc закрывает окно, страница под ним не прокручивается
  useEffect(() => {
    firstFieldRef.current?.focus();

    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onCloseRef.current();
    };
    document.addEventListener('keydown', onKeyDown);
    const previousOverflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';

    return () => {
      document.removeEventListener('keydown', onKeyDown);
      document.body.style.overflow = previousOverflow;
    };
  }, []);

  // Домен учебной почты (например edu.mirea.ru): на него личную почту менять нельзя
  const loginDomain = user?.login?.includes('@') ? user.login.split('@')[1].toLowerCase() : null;

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (isSubmitting) return;
    setFormError(null);

    // 1. Проверка полей
    const errors: Partial<Record<Field, string>> = {};
    let save: (() => Promise<void>) | null = null;

    if (!currentPassword) errors.currentPassword = 'Введите текущий пароль';

    if (kind === 'email') {
      const value = email.trim();
      if (!EMAIL_RE.test(value)) {
        errors.email = 'Введите корректный e-mail';
      } else if (loginDomain && value.toLowerCase().endsWith(`@${loginDomain}`)) {
        errors.email = 'Это учебная почта вуза (ваш логин). Укажите личную почту: Mail.ru, Gmail и т.д.';
      }
      if (Object.keys(errors).length === 0) {
        save = () => updateEmail({ email: value, current_password: currentPassword });
      }
    } else if (kind === 'phone') {
      const value = normalizePhone(phone);
      if (!value) errors.phone = 'Введите номер из 10 цифр, например +7 (999) 123-45-67';
      if (Object.keys(errors).length === 0 && value) {
        save = () => updatePhone({ phone: value, current_password: currentPassword });
      }
    } else {
      if (newPassword.length < MIN_PASSWORD_LENGTH) {
        errors.newPassword = `Пароль должен быть не короче ${MIN_PASSWORD_LENGTH} символов`;
      } else if (newPassword === currentPassword) {
        errors.newPassword = 'Новый пароль должен отличаться от текущего';
      }
      if (newPassword !== repeatPassword) errors.repeatPassword = 'Пароли не совпадают';

      if (Object.keys(errors).length === 0) {
        save = () => changePassword({ current_password: currentPassword, new_password: newPassword });
      }
    }

    setFieldErrors(errors);
    if (!save) return;

    // 2. Сохранение
    setIsSubmitting(true);
    try {
      await save();
      setDone(true);
    } catch (err) {
      setFormError(getErrorMessage(err, 'Не удалось сохранить изменения'));
    } finally {
      setIsSubmitting(false);
    }
  };

  // Поле текущего пароля есть во всех трёх формах: для почты и телефона это подтверждение
  const currentPasswordField = (
    <Input
      ref={kind === 'password' ? firstFieldRef : undefined}
      id="edit-profile-current-password"
      label={kind === 'password' ? 'Текущий пароль' : 'Текущий пароль (для подтверждения)'}
      type="password"
      autoComplete="current-password"
      value={currentPassword}
      onChange={(e) => setCurrentPassword(e.target.value)}
      error={fieldErrors.currentPassword}
    />
  );

  const modal = (
    <div
      className={styles.overlay}
      onMouseDown={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div className={styles.dialog} role="dialog" aria-modal="true" aria-labelledby="edit-profile-title">
        <div className={styles.header}>
          <h2 id="edit-profile-title" className={styles.title}>
            {TITLES[kind]}
          </h2>
          <button type="button" className={styles.close} onClick={onClose} aria-label="Закрыть">
            ×
          </button>
        </div>

        {done ? (
          <>
            <p className={styles.success} role="status">
              {kind === 'password' ? 'Пароль изменён' : 'Данные сохранены'}
            </p>
            <div className={styles.actions}>
              <Button type="button" onClick={onClose}>
                Закрыть
              </Button>
            </div>
          </>
        ) : (
          <form onSubmit={handleSubmit} noValidate className={styles.form}>
            {kind === 'email' && (
              <>
                <p className={styles.hint}>
                  Это ваша личная почта (Mail.ru, Gmail и т.д.) для связи с вами.
                  {user?.login ? <> Учебный логин ({user.login}) здесь не меняется.</> : null}
                </p>
                <Input
                  ref={firstFieldRef}
                  id="edit-profile-email"
                  label="Личная почта"
                  type="email"
                  placeholder="name@gmail.com"
                  autoComplete="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  error={fieldErrors.email}
                />
                {currentPasswordField}
              </>
            )}

            {kind === 'phone' && (
              <>
                <Input
                  ref={firstFieldRef}
                  id="edit-profile-phone"
                  label="Новый телефон"
                  type="tel"
                  placeholder="+7 (999) 123-45-67"
                  autoComplete="tel"
                  value={phone}
                  onChange={(e) => setPhone(e.target.value)}
                  error={fieldErrors.phone}
                />
                {currentPasswordField}
              </>
            )}

            {kind === 'password' && (
              <>
                {currentPasswordField}
                <Input
                  id="edit-profile-new-password"
                  label="Новый пароль"
                  type="password"
                  placeholder={`Минимум ${MIN_PASSWORD_LENGTH} символов`}
                  autoComplete="new-password"
                  value={newPassword}
                  onChange={(e) => setNewPassword(e.target.value)}
                  error={fieldErrors.newPassword}
                />
                <Input
                  id="edit-profile-repeat-password"
                  label="Повторите новый пароль"
                  type="password"
                  autoComplete="new-password"
                  value={repeatPassword}
                  onChange={(e) => setRepeatPassword(e.target.value)}
                  error={fieldErrors.repeatPassword}
                />
              </>
            )}

            {formError && (
              <p className={styles.formError} role="alert">
                {formError}
              </p>
            )}

            <div className={styles.actions}>
              <Button type="button" variant="secondary" onClick={onClose} disabled={isSubmitting}>
                Отмена
              </Button>
              <Button type="submit" disabled={isSubmitting}>
                {isSubmitting ? 'Сохранение...' : 'Сохранить'}
              </Button>
            </div>
          </form>
        )}
      </div>
    </div>
  );

  // Портал в body: иначе окно окажется внутри шапки (z-index 30) и нижнее меню (z-index 40) перекроет его
  return createPortal(modal, document.body);
}
