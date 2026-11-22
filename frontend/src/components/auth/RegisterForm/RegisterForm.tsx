import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { useAuthStore } from '../../../store';
import { getErrorMessage } from '../../../api/http';
import Input from '../../common/Input/Input';
import Button from '../../common/Button/Button';
import Spinner from '../../common/Spinner/Spinner';
import styles from './RegisterForm.module.css';

interface RegisterFormProps {
  onSwitchToLogin: () => void;
}

interface RegisterFormValues {
  fio: string;
  faculty: string;
  group: string;
  department: string;
  chair: string;
  course: string; // из поля ввода приходит строкой, ниже переводим в число
  login: string;
  password: string;
}

export default function RegisterForm({ onSwitchToLogin }: RegisterFormProps) {
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');

  const registerUser = useAuthStore((state) => state.register);

  const {
    register,
    handleSubmit,
    formState: { errors }
  } = useForm<RegisterFormValues>();

  const onSubmit = async (data: RegisterFormValues) => {
    setIsLoading(true);
    setError('');

    try {
      await registerUser({ ...data, course: Number(data.course) });
      // После регистрации студент сразу входит: страница Login перенаправит на расписание
    } catch (err) {
      setError(getErrorMessage(err, 'Не удалось зарегистрироваться. Попробуйте ещё раз.'));
    } finally {
      setIsLoading(false);
    }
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
            {...register('fio', { required: 'Введите ФИО' })}
            error={errors.fio?.message}
          />
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div className={styles.formGroup}>
            <Input
              label="Факультет"
              type="text"
              placeholder="Информационный"
              id="register-form-faculty"
              {...register('faculty', { required: 'Введите факультет' })}
              error={errors.faculty?.message}
            />
          </div>
          <div className={styles.formGroup}>
            <Input
              label="Группа"
              type="text"
              placeholder="ИВТ-21"
              id="register-form-group"
              {...register('group', { required: 'Введите группу' })}
              error={errors.group?.message}
            />
          </div>
        </div>

        <div className={styles.formGroup}>
          <Input
            label="Направление"
            type="text"
            placeholder="Информационные системы"
            id="register-form-department"
            {...register('department', { required: 'Введите направление' })}
            error={errors.department?.message}
          />
        </div>

        <div className={styles.formGroup}>
          <Input
            label="Кафедра"
            type="text"
            placeholder="Программная инженерия"
            id="register-form-chair"
            {...register('chair', { required: 'Введите кафедру' })}
            error={errors.chair?.message}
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
              {...register('course', {
                required: 'Введите курс',
                validate: (value) => (Number(value) >= 1 && Number(value) <= 6) || 'Курс от 1 до 6',
              })}
              error={errors.course?.message}
            />
          </div>
          <div className={styles.formGroup}>
            <Input
              label="Логин"
              type="text"
              placeholder="student_ivanov"
              id="register-form-login"
              autoComplete="username"
              {...register('login', { required: 'Введите логин' })}
              error={errors.login?.message}
            />
          </div>
        </div>

        <div className={styles.formGroup}>
          <Input
            label="Пароль"
            type="password"
            placeholder="Минимум 6 символов"
            id="register-form-password"
            autoComplete="new-password"
            {...register('password', {
              required: 'Введите пароль',
              minLength: { value: 6, message: 'Минимум 6 символов' },
            })}
            error={errors.password?.message}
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
