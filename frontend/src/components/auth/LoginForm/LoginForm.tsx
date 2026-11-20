import { useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { useAuthStore } from '../../../store';
import Input from '../../common/Input/Input';
import Button from '../../common/Button/Button';
import Spinner from '../../common/Spinner/Spinner';
import styles from './LoginForm.module.css';

interface LoginFormProps {
  onSwitchToRegister?: () => void;
  onSuccess?: () => void;
}

export default function LoginForm(props: LoginFormProps) {
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const navigate = useNavigate();
  const location = useLocation();
  
  const { login } = useAuthStore();
  
  const {
    register,
    handleSubmit,
    formState: { errors }
  } = useForm();

  const handleSuccess = () => {
    props.onSuccess?.();
  };

  const onSubmit = async (data: any) => {
    setIsLoading(true);
    setError('');
    
    try {
      await login(data);
      // Получаем куда перенаправлять или используем дефолтную страницу
      const from = (location.state as any)?.from?.pathname || '/schedule';
      navigate(from, { replace: true });
      handleSuccess();
    } catch (err: any) {
      setError(err.response?.data?.message || 'Ошибка входа. Попробуйте ещё раз.');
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
            id="login-form-login"
            {...register('login')}
            error={(errors.login?.message || '') as string}
          />
        </div>

        <div className={styles.formGroup}>
          <Input
            label="Пароль"
            type="password"
            placeholder="Введите пароль"
            id="login-form-password"
            {...register('password')}
            error={(errors.password?.message || '') as string}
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
