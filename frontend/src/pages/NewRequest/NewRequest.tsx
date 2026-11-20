import { useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useApplicationsStore } from '../../store';
import { getErrorMessage } from '../../api/http';
import StateMessage from '../../components/common/StateMessage/StateMessage';
import styles from './NewRequest.module.css';

export default function NewRequest() {
  const navigate = useNavigate();
  const { requestTypes, isLoadingTypes, typesError, fetchRequestTypes, createApplication } =
    useApplicationsStore();

  const [selected, setSelected] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);

  useEffect(() => {
    fetchRequestTypes();
  }, [fetchRequestTypes]);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (!selected || isSubmitting) return;

    setIsSubmitting(true);
    setSubmitError(null);
    try {
      await createApplication(selected);
      navigate('/requests');
    } catch (err) {
      setSubmitError(getErrorMessage(err, 'Не удалось отправить заявку'));
      setIsSubmitting(false);
    }
  };

  return (
    <form className={styles.page} onSubmit={handleSubmit}>
      <div className={styles.topBar}>
        <Link to="/requests" className={styles.back} aria-label="Назад к заявлениям">
          ←
        </Link>
        <h1 className={styles.title}>Типы заявлений</h1>
      </div>

      {typesError ? (
        <StateMessage error>{typesError}</StateMessage>
      ) : isLoadingTypes && requestTypes.length === 0 ? (
        <StateMessage>Загрузка...</StateMessage>
      ) : (
        <fieldset className={styles.list}>
          <legend className={styles.legend}>Выберите один тип заявления</legend>

          {requestTypes.map((type) => (
            <label
              key={type}
              className={`${styles.option} ${selected === type ? styles['option--selected'] : ''}`}
            >
              {/* radio — можно выбрать только один тип */}
              <input
                type="radio"
                name="requestType"
                value={type}
                checked={selected === type}
                onChange={() => setSelected(type)}
                className={styles.radio}
              />
              <span className={styles.optionText}>{type}</span>
            </label>
          ))}
        </fieldset>
      )}

      {submitError && <StateMessage error>{submitError}</StateMessage>}

      <div className={styles.footer}>
        <button type="submit" className={styles.submit} disabled={!selected || isSubmitting}>
          {isSubmitting ? 'Отправка...' : 'Отправить'}
        </button>
      </div>
    </form>
  );
}
