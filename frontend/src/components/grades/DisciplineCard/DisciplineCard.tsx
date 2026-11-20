import { Link } from 'react-router-dom';
import { fmt, getStats } from '../../../utils/grades';
import type { Discipline } from '../../../types/discipline';
import styles from './DisciplineCard.module.css';

export default function DisciplineCard({ discipline }: { discipline: Discipline }) {
  const { id, name, type, maxScore, passScore } = discipline;
  const s = getStats(discipline);

  const isCredit = type === 'credit';
  const passLabel = isCredit ? 'Зачтено' : '3';

  const scorePercent = Math.min(100, (s.score / maxScore) * 100);
  const passPercent = Math.min(100, (passScore / maxScore) * 100);

  return (
    <Link to={`/grades/${id}`} className={styles.card}>
      <h2 className={styles.title}>{name}</h2>

      <span className={`${styles.badge} ${isCredit ? styles.badgeCredit : styles.badgeExam}`}>
        {isCredit ? 'зач' : 'экз'}
      </span>

      <div className={styles.scoreRow}>
        <span className={styles.scoreLabel}>БРС</span>
        <span className={styles.scoreValue}>
          {fmt(s.score)} из {fmt(maxScore)}
        </span>
      </div>

      <div
        className={styles.progress}
        role="progressbar"
        aria-valuemin={0}
        aria-valuemax={maxScore}
        aria-valuenow={s.score}
        aria-label={`Баллы по дисциплине ${name}`}
      >
        <div
          className={`${styles.progressFill} ${s.passed ? styles.progressFillPassed : ''}`}
          style={{ width: `${scorePercent}%` }}
        />
        <div className={styles.threshold} style={{ left: `${passPercent}%` }}>
          <span className={styles.thresholdLabel}>{passLabel}</span>
        </div>
      </div>

      <dl className={styles.stats}>
        <div className={styles.stat}>
          <dt className={styles.statLabel}>За одно посещение</dt>
          <dd className={styles.statValue}>+{fmt(s.pointsPerVisit)}</dd>
        </div>

        <div className={styles.stat}>
          <dt className={styles.statLabel}>Ещё можно за посещения</dt>
          <dd className={styles.statValue}>+{fmt(s.attendanceLeft)}</dd>
        </div>

        <div className={styles.stat}>
          <dt className={styles.statLabel}>До «{passLabel}» нужно</dt>
          <dd className={`${styles.statValue} ${s.passed ? styles.statValueDone : ''}`}>
            {s.passed ? 'набрано' : `ещё ${fmt(s.toPass)}`}
          </dd>
        </div>
      </dl>
    </Link>
  );
}
