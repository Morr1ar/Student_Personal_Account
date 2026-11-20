import { useEffect } from 'react';
import DisciplineCard from '../../components/grades/DisciplineCard/DisciplineCard';
import StateMessage from '../../components/common/StateMessage/StateMessage';
import { useDisciplinesStore } from '../../store';
import styles from './Grades.module.css';

export default function Grades() {
  const { disciplines, isLoading, error, fetchDisciplines } = useDisciplinesStore();

  useEffect(() => {
    fetchDisciplines();
  }, [fetchDisciplines]);

  return (
    <div className={styles.gradesPage}>
      <h1 className={styles.gradesTitle}>Успеваемость</h1>

      {error ? (
        <StateMessage error>{error}</StateMessage>
      ) : isLoading && disciplines.length === 0 ? (
        <StateMessage>Загрузка...</StateMessage>
      ) : disciplines.length === 0 ? (
        <StateMessage>Дисциплин пока нет</StateMessage>
      ) : (
        <div className={styles.gradesGrid}>
          {disciplines.map((discipline) => (
            <DisciplineCard key={discipline.id} discipline={discipline} />
          ))}
        </div>
      )}
    </div>
  );
}
