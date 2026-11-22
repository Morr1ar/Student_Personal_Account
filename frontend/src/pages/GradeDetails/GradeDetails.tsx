import { Fragment, useEffect } from 'react';
import { Link, useParams } from 'react-router-dom';
import { useDisciplinesStore } from '../../store';
import StateMessage from '../../components/common/StateMessage/StateMessage';
import { fmt, getProgress } from '../../utils/grades';
import type { Lesson, LessonKind, ScorePartKey } from '../../types/discipline';
import styles from './GradeDetails.module.css';

const STATUS_TEXT = {
  attended: 'Посетил',
  missed: 'Пропустил',
  upcoming: 'Впереди',
  unmarked: 'Не отмечено',
} as const;

// Цвета составляющих БРС (подписи и порядок приходят с сервера)
const PART_COLORS: Record<ScorePartKey, string> = {
  current: '#8b5cf6',
  attendance: '#22c55e',
  semester: '#3b82f6',
  labor: '#f59e0b',
  achievements: '#ec4899',
  additional: '#14b8a6',
};
const FALLBACK_COLOR = '#9ca3af';

function formatLessonDate(iso: string) {
  const date = new Date(iso);
  const day = date.toLocaleDateString('ru-RU', { day: 'numeric', month: 'long' });
  const time = date.toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' });
  return `${day} в ${time}`;
}

export default function GradeDetails() {
  const { id } = useParams<{ id: string }>();
  const { details, isLoadingDetails, detailsError, fetchDetails } = useDisciplinesStore();

  useEffect(() => {
    if (id) fetchDetails(id);
  }, [id, fetchDetails]);

  // В сторе может лежать ранее открытая дисциплина: берём её, только если это та же
  const discipline = details && details.id === id ? details : null;

  if (!discipline) {
    return (
      <div className={styles.page}>
        <Link to="/grades" className={styles.back}>← К успеваемости</Link>
        {detailsError ? (
          <StateMessage error>{detailsError}</StateMessage>
        ) : (
          isLoadingDetails && <StateMessage>Загрузка...</StateMessage>
        )}
      </div>
    );
  }

  const { name, type, score, maxScore, passScore, pointsPerVisit, scoreParts, lessons } = discipline;
  const progress = getProgress(discipline);

  const isCredit = type === 'credit';
  const passLabel = isCredit ? 'Зачтено' : '3';

  const pct = (value: number) => Math.min(100, (value / maxScore) * 100);
  const lessonPct = (count: number) => (lessons.length ? (count / lessons.length) * 100 : 0);

  const attended = lessons.filter((l) => l.status === 'attended').length;
  const missed = lessons.filter((l) => l.status === 'missed').length;
  const unmarked = lessons.filter((l) => l.status === 'unmarked').length;

  const kindStats = (kind: LessonKind) => {
    const list = lessons.filter((l) => l.kind === kind);
    return { total: list.length, attended: list.filter((l) => l.status === 'attended').length };
  };
  const lectures = kindStats('lecture');
  const practices = kindStats('practice');

  const sortedLessons: Lesson[] = [...lessons].sort((a, b) => a.date.localeCompare(b.date));

  return (
    <div className={styles.page}>
      <div className={styles.topBar}>
        <Link to="/grades" className={styles.back} aria-label="Назад к успеваемости">←</Link>
        <h1 className={styles.pageTitle}>{name}</h1>
      </div>

      <div className={styles.layout}>
        {/* ---------- Левая колонка ---------- */}
        <div className={styles.column}>
          {/* Блок 1: итог */}
          <section className={styles.card}>
            <div className={styles.summaryTop}>
              <span className={styles.bigScore}>{fmt(score)}</span>
              <span className={`${styles.badge} ${isCredit ? styles.badgeCredit : styles.badgeExam}`}>
                {isCredit ? 'зач' : 'экз'}
              </span>
            </div>

            <dl className={styles.stats}>
              <div className={styles.stat}>
                <dt className={styles.statLabel}>За одно посещение</dt>
                <dd className={styles.statValue}>+{fmt(pointsPerVisit)}</dd>
              </div>
              <div className={styles.stat}>
                <dt className={styles.statLabel}>Ещё можно за посещения</dt>
                <dd className={styles.statValue}>+{fmt(progress.attendanceLeft)}</dd>
              </div>
              <div className={styles.stat}>
                <dt className={styles.statLabel}>До «{passLabel}» нужно</dt>
                <dd className={`${styles.statValue} ${progress.passed ? styles.done : ''}`}>
                  {progress.passed ? 'набрано' : `ещё ${fmt(progress.toPass)}`}
                </dd>
              </div>
            </dl>
          </section>

          {/* Блок 2: шкала БРС */}
          <section className={styles.card}>
            <div className={styles.rowBetween}>
              <span className={styles.muted}>БРС</span>
              <strong>{fmt(score)} из {fmt(maxScore)}</strong>
            </div>

            <div className={styles.scaleWrap}>
              <div className={styles.threshold} style={{ left: `${pct(passScore)}%` }}>
                <span className={styles.thresholdLabel}>
                  {passLabel} · {fmt(passScore)}
                </span>
              </div>

              <div
                className={styles.scale}
                role="img"
                aria-label={`Набрано ${fmt(score)} баллов из ${fmt(maxScore)}`}
              >
                {scoreParts.map((p) => (
                  <Fragment key={p.key}>
                    <div
                      className={styles.segment}
                      style={{ width: `${pct(p.score)}%`, background: PART_COLORS[p.key] ?? FALLBACK_COLOR }}
                    />
                    {p.key === 'attendance' && progress.attendanceLeft > 0 && (
                      <div className={styles.segmentHatched} style={{ width: `${pct(progress.attendanceLeft)}%` }} />
                    )}
                  </Fragment>
                ))}
              </div>
            </div>

            <ul className={styles.legend}>
              {scoreParts.map((p) => (
                <li
                  key={p.key}
                  className={styles.legendItem}
                  style={{ borderLeftColor: PART_COLORS[p.key] ?? FALLBACK_COLOR }}
                >
                  <span className={styles.legendLabel}>{p.label}</span>
                  <strong className={styles.legendValue}>
                    {fmt(p.score)} из {fmt(p.max)}
                  </strong>
                </li>
              ))}
            </ul>

            <p className={styles.hint}>
              <span className={styles.hintSwatch} /> Полосатый участок: баллы, которые ещё можно получить за посещения
            </p>
          </section>
        </div>

        {/* ---------- Правая колонка ---------- */}
        <div className={styles.column}>
          {/* Блок 3: посещения */}
          <section className={styles.card}>
            <div className={styles.rowBetween}>
              <span className={styles.muted}>Посещения</span>
              <strong>{attended} из {lessons.length}</strong>
            </div>

            <div className={styles.attendanceBar}>
              <div style={{ width: `${lessonPct(attended)}%`, background: '#22c55e' }} />
              <div style={{ width: `${lessonPct(missed)}%`, background: '#ef4444' }} />
              <div style={{ width: `${lessonPct(unmarked)}%`, background: '#f59e0b' }} />
            </div>

            <div className={styles.kindGrid}>
              <div className={styles.kindCard}>
                <div className={styles.rowBetween}>
                  <span className={styles.kindTitle}>Лекции</span>
                  <span className={styles.kindCount}>{lectures.attended} из {lectures.total}</span>
                </div>
                <div className={styles.miniBar}>
                  <div
                    style={{
                      width: `${lectures.total ? (lectures.attended / lectures.total) * 100 : 0}%`,
                      background: '#2563eb',
                    }}
                  />
                </div>
              </div>

              <div className={styles.kindCard}>
                <div className={styles.rowBetween}>
                  <span className={styles.kindTitle}>Практики</span>
                  <span className={styles.kindCount}>{practices.attended} из {practices.total}</span>
                </div>
                <div className={styles.miniBar}>
                  <div
                    style={{
                      width: `${practices.total ? (practices.attended / practices.total) * 100 : 0}%`,
                      background: '#0d9488',
                    }}
                  />
                </div>
              </div>
            </div>
          </section>

          {/* Список занятий */}
          <ul className={styles.lessonList}>
            {sortedLessons.map((lesson) => (
              <li
                key={lesson.id}
                className={`${styles.lesson} ${styles[`lesson--${lesson.status}`]}`}
              >
                <div className={styles.lessonInfo}>
                  <span className={styles.lessonDate}>{formatLessonDate(lesson.date)}</span>
                  <span className={styles.lessonStatus}>{STATUS_TEXT[lesson.status]}</span>
                </div>
                <span
                  className={`${styles.kindBadge} ${
                    lesson.kind === 'lecture' ? styles.kindLecture : styles.kindPractice
                  }`}
                >
                  {lesson.kind === 'lecture' ? 'ЛК' : 'ПР'}
                </span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}
