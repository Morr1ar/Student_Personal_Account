import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { useAuthStore } from '../../../store';
import { getErrorMessage } from '../../../api/http';
import type { LoginCredentials } from '../../../types/auth';
import Input from '../../common/Input/Input';
import Button from '../../common/Button/Button';
import Spinner from '../../common/Spinner/Spinner';
import styles from './LoginForm.module.css';

interface LoginFormProps {
  onSuccess?: () => void;
}

export default function LoginForm(props: LoginFormProps) {
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');

  const login = useAuthStore((state) => state.login);

  const {
    register,
    handleSubmit,
    formState: { errors }
  } = useForm<LoginCredentials>();

  const onSubmit = async (data: LoginCredentials) => {
    setIsLoading(true);
    setError('');

    try {
      await login(data);
      props.onSuccess?.();
      // Переход на расписание делает страница Login, как только вход выполнен
    } catch (err) {
      setError(getErrorMessage(err, 'Ошибка входа. Попробуйте ещё раз.'));
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className={styles.loginForm}>
      <form onSubmit={handleSubmit(onSubmit)} className={styles.loginFormWrapper}>
        <div className={styles.formGroup}>
          <Input
            label="Логин"
            type="text"
            placeholder="Введите логин"
            id="login-form-username"
            autoComplete="username"
            {...register('username', { required: 'Введите логин' })}
            error={errors.username?.message}
          />
        </div>

        <div className={styles.formGroup}>
          <Input
            label="Пароль"
            type="password"
            placeholder="Введите пароль"
            id="login-form-password"
            autoComplete="current-password"
            {...register('password', { required: 'Введите пароль' })}
            error={errors.password?.message}
          />
        </div>

        {error && (
          <p className={styles.errorMessage}>{error}</p>
        )}

        <Button type="submit" disabled={isLoading} className={styles.submitButton}>
          {isLoading ? <Spinner size="sm" /> : 'Войти'}
        </Button>
      </form>
    </div>
  );
};
