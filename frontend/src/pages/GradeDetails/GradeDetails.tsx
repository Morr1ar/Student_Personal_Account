import { Fragment, useEffect } from 'react';
import { Link, useParams } from 'react-router-dom';
import { useDisciplinesStore } from '../../store';
import { CONTROL_MAX, fmt, getStats } from '../../utils/grades';
import type { Lesson, LessonKind } from '../../types/discipline';
import StateMessage from '../../components/common/StateMessage/StateMessage';
import styles from './GradeDetails.module.css';

const STATUS_TEXT = {
  attended: 'Посетил',
  missed: 'Пропустил',
  upcoming: 'Впереди',
} as const;

function formatLessonDate(iso: string) {
  const date = new Date(iso);
  const day = date.toLocaleDateString('ru-RU', { day: 'numeric', month: 'long' });
  const time = date.toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' });
  return `${day} в ${time}`;
}

export default function GradeDetails() {
  const { id } = useParams<{ id: string }>();
  const { disciplines, isLoading, error, fetchDisciplines } = useDisciplinesStore();

  useEffect(() => {
    fetchDisciplines();
  }, [fetchDisciplines]);

  const discipline = disciplines.find((d) => d.id === id);

  if (!discipline) {
    return (
      <div className={styles.page}>
        <Link to="/grades" className={styles.back}>← К успеваемости</Link>
        {isLoading ? <StateMessage>Загрузка...</StateMessage>
          : error ? <StateMessage error>{error}</StateMessage>
          : <StateMessage>Дисциплина не найдена</StateMessage>}
      </div>
    );
  }

  const { name, type, maxScore, passScore, attendanceMax, controls, lessons } = discipline;
  const s = getStats(discipline);

  const isCredit = type === 'credit';
  const passLabel = isCredit ? 'Зачтено' : '3';

  const pct = (value: number) => Math.min(100, (value / maxScore) * 100);
  const lessonPct = (count: number) => (lessons.length ? (count / lessons.length) * 100 : 0);

  // Составляющие БРС (порядок = порядок на шкале)
  const parts = [
    { key: 'current', label: 'Текущий контроль', value: controls.current, max: CONTROL_MAX.current, color: '#8b5cf6' },
    { key: 'attendance', label: 'Посещения', value: s.attendancePoints, max: attendanceMax, color: '#22c55e' },
    { key: 'semester', label: 'Семестровый контроль', value: controls.semester, max: CONTROL_MAX.semester, color: '#3b82f6' },
    { key: 'labor', label: 'Трудовая деятельность', value: controls.labor, max: CONTROL_MAX.labor, color: '#f59e0b' },
    { key: 'achievements', label: 'Достижения', value: controls.achievements, max: CONTROL_MAX.achievements, color: '#ec4899' },
    { key: 'additional', label: 'Дополнительные', value: controls.additional, max: CONTROL_MAX.additional, color: '#14b8a6' },
  ];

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
              <span className={styles.bigScore}>{fmt(s.score)}</span>
              <span className={`${styles.badge} ${isCredit ? styles.badgeCredit : styles.badgeExam}`}>
                {isCredit ? 'зач' : 'экз'}
              </span>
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
                <dd className={`${styles.statValue} ${s.passed ? styles.done : ''}`}>
                  {s.passed ? 'набрано' : `ещё ${fmt(s.toPass)}`}
                </dd>
              </div>
            </dl>
          </section>

          {/* Блок 2: шкала БРС */}
          <section className={styles.card}>
            <div className={styles.rowBetween}>
              <span className={styles.muted}>БРС</span>
              <strong>{fmt(s.score)} из {fmt(maxScore)}</strong>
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
                aria-label={`Набрано ${fmt(s.score)} баллов из ${fmt(maxScore)}`}
              >
                {parts.map((p) => (
                  <Fragment key={p.key}>
                    <div className={styles.segment} style={{ width: `${pct(p.value)}%`, background: p.color }} />
                    {p.key === 'attendance' && s.attendanceLeft > 0 && (
                      <div className={styles.segmentHatched} style={{ width: `${pct(s.attendanceLeft)}%` }} />
                    )}
                  </Fragment>
                ))}
              </div>
            </div>

            <ul className={styles.legend}>
              {parts.map((p) => (
                <li key={p.key} className={styles.legendItem} style={{ borderLeftColor: p.color }}>
                  <span className={styles.legendLabel}>{p.label}</span>
                  <strong className={styles.legendValue}>
                    {fmt(p.value)} из {fmt(p.max)}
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
              <strong>{s.attended} из {lessons.length}</strong>
            </div>

            <div className={styles.attendanceBar}>
              <div style={{ width: `${lessonPct(s.attended)}%`, background: '#22c55e' }} />
              <div style={{ width: `${lessonPct(s.missed)}%`, background: '#ef4444' }} />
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
