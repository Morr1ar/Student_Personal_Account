import { useState } from 'react';
import { useForm } from 'react-hook-form';

import Input from '../../common/Input/Input';
import Button from '../../common/Button/Button';
import Spinner from '../../common/Spinner/Spinner';
import styles from './RegisterForm.module.css';

interface RegisterFormProps {
  onSwitchToLogin: () => void;
}

export default function RegisterForm(props: RegisterFormProps) {
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  
  const {
    register,
    handleSubmit,
    formState: { errors }
  } = useForm();

  const { onSwitchToLogin } = props;

  const onSubmit = async (_data: any) => {
    setIsLoading(true);
    setError('');
    
    // Mock registration - в реальности здесь будет API запрос
    setTimeout(() => {
      props.onSwitchToLogin();
      setIsLoading(false);
    }, 500);
  };

  return (
    <div className={styles.registerForm}>
      <form onSubmit={handleSubmit(onSubmit)} className={styles.registerFormWrapper}>
        <div className={styles.formGroup}>
          <Input
            label="ФИО"
            type="text"
            placeholder="Иванов Иван Иванович"
            id="register-form-fio"
            {...register('fio')}
            error={(errors.fio?.message || '') as string}
          />
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div className={styles.formGroup}>
            <Input
              label="Факультет"
              type="text"
              placeholder="Информационный"
              id="register-form-faculty"
              {...register('faculty')}
              error={(errors.faculty?.message || '') as string}
            />
          </div>
          <div className={styles.formGroup}>
            <Input
              label="Группа"
              type="text"
              placeholder="ИВТ-21"
              id="register-form-group"
              {...register('group')}
              error={(errors.group?.message || '') as string}
            />
          </div>
        </div>

        <div className={styles.formGroup}>
          <Input
            label="Направление"
            type="text"
            placeholder="Информационные системы"
            id="register-form-department"
            {...register('department')}
            error={(errors.department?.message || '') as string}
          />
        </div>

        <div className={styles.formGroup}>
          <Input
            label="Кафедра"
            type="text"
            placeholder="Программная инженерия"
            id="register-form-chair"
            {...register('chair')}
            error={(errors.chair?.message || '') as string}
          />
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div className={styles.formGroup}>
            <Input
              label="Курс"
              type="number"
              min={1}
              max={6}
              id="register-form-course"
              {...register('course')}
              error={(errors.course?.message || '') as string}
            />
          </div>
          <div className={styles.formGroup}>
            <Input
              label="Логин"
              type="text"
              placeholder="student_ivanov"
              id="register-form-login"
              {...register('login')}
              error={(errors.login?.message || '') as string}
            />
          </div>
        </div>

        <div className={styles.formGroup}>
          <Input
            label="Пароль"
            type="password"
            placeholder="Минимум 6 символов"
            id="register-form-password"
            {...register('password')}
            error={(errors.password?.message || '') as string}
          />
        </div>

        {error && (
          <p className={styles.errorMessage}>{error}</p>
        )}

        <Button type="submit" disabled={isLoading} className={styles.submitButton}>
          {isLoading ? <Spinner size="sm" /> : 'Зарегистрироваться'}
        </Button>

        <p className={styles.switchToLoginText}>
          Уже есть аккаунт?{' '}
          <button
            type="button"
            onClick={onSwitchToLogin}
            className={styles.switchLink}
          >
            Войти
          </button>
        </p>
      </form>
    </div>
  );
};
