import { useEffect, useRef, useState } from 'react';
import { useScheduleStore } from '../../store';
import { SEMESTER_START, SLOTS } from '../../utils/scheduleConstants';
import StateMessage from '../../components/common/StateMessage/StateMessage';
import styles from './Schedule.module.css';

const WEEKDAYS = ['ПН', 'ВТ', 'СР', 'ЧТ', 'ПТ', 'СБ', 'ВС'];
const WEEK_MS = 7 * 24 * 60 * 60 * 1000;

const addDays = (date: Date, days: number) =>
  new Date(date.getFullYear(), date.getMonth(), date.getDate() + days);

// Понедельник той недели, в которую попадает дата
const startOfWeek = (date: Date) => addDays(date, -((date.getDay() + 6) % 7));

const isSameDay = (a: Date, b: Date) =>
  a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth() && a.getDate() === b.getDate();

const toMinutes = (time: string) => {
  const [h, m] = time.split(':').map(Number);
  return h * 60 + m;
};

const SWIPE_DISTANCE = 50; // минимальный сдвиг пальца в px

export default function Schedule() {
  const { lessons: timetable, isLoading, error, fetchSchedule } = useScheduleStore();
  useEffect(() => {
    fetchSchedule();
  }, [fetchSchedule]);

  const [today] = useState(() => new Date());
  const todayWeekStart = startOfWeek(today);

  const [weekOffset, setWeekOffset] = useState(0);
  const [dayIndex, setDayIndex] = useState((today.getDay() + 6) % 7);
  const touchStart = useRef<{ x: number; y: number } | null>(null);

  const weekStart = addDays(todayWeekStart, weekOffset * 7);
  const weekEnd = addDays(weekStart, 6);
  const selectedDate = addDays(weekStart, dayIndex);

  const weekNumber =
    Math.round((weekStart.getTime() - startOfWeek(SEMESTER_START).getTime()) / WEEK_MS) + 1;
  const isEvenWeek = weekNumber % 2 === 0;

  const hasLessons = (weekday: number) =>
    timetable.filter(
      (l) => l.weekday === weekday && (!l.parity || (l.parity === 'even') === isEvenWeek)
    );

  const lessons = hasLessons(dayIndex).sort((a, b) => a.slot - b.slot);

  // Статус пары: прошла / идёт сейчас / впереди
  const nowMinutes = today.getHours() * 60 + today.getMinutes();
  const dayStart = (d: Date) => new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime();
  const getStatus = (slot: number): 'past' | 'current' | 'upcoming' => {
    if (dayStart(selectedDate) < dayStart(today)) return 'past';
    if (dayStart(selectedDate) > dayStart(today)) return 'upcoming';
    const { start, end } = SLOTS[slot];
    if (nowMinutes >= toMinutes(end)) return 'past';
    if (nowMinutes >= toMinutes(start)) return 'current';
    return 'upcoming';
  };

  const changeWeek = (delta: number) => setWeekOffset((w) => w + delta);

  const goToToday = () => {
    setWeekOffset(0);
    setDayIndex((today.getDay() + 6) % 7);
  };

  /* --- Свайп пальцем на телефоне --- */
  const onTouchStart = (e: React.TouchEvent) => {
    const t = e.touches[0];
    touchStart.current = { x: t.clientX, y: t.clientY };
  };

  const onTouchEnd = (e: React.TouchEvent) => {
    if (!touchStart.current) return;
    const t = e.changedTouches[0];
    const dx = t.clientX - touchStart.current.x;
    const dy = t.clientY - touchStart.current.y;
    touchStart.current = null;

    // горизонтальный жест, а не прокрутка страницы вниз/вверх
    if (Math.abs(dx) > SWIPE_DISTANCE && Math.abs(dx) > Math.abs(dy) * 1.5) {
      changeWeek(dx < 0 ? 1 : -1); // влево = следующая неделя
    }
  };

  const rangeLabel = `${weekStart.toLocaleDateString('ru-RU', { day: 'numeric', month: 'long' })} – ${weekEnd.toLocaleDateString('ru-RU', { day: 'numeric', month: 'long' })}`;

  return (
    <div className={styles.schedulePage}>
      {/* Заголовок */}
      <header className={styles.header}>
        <div className={styles.headerText}>
          <h1 className={styles.title}>Расписание</h1>
          <p className={styles.weekInfo}>
            <span className={styles.weekBadge}>
              {weekNumber} неделя · {isEvenWeek ? 'чётная' : 'нечётная'}
            </span>
            <span className={styles.weekRange}>{rangeLabel}</span>
          </p>
        </div>

        <div className={styles.controls}>
          {weekOffset !== 0 && (
            <button type="button" className={styles.todayButton} onClick={goToToday}>
              Сегодня
            </button>
          )}
          {/* Стрелки видны только на десктопе, на телефоне — свайп */}
          <button
            type="button"
            className={styles.arrow}
            onClick={() => changeWeek(-1)}
            aria-label="Предыдущая неделя"
          >
            ‹
          </button>
          <button
            type="button"
            className={styles.arrow}
            onClick={() => changeWeek(1)}
            aria-label="Следующая неделя"
          >
            ›
          </button>
        </div>
      </header>

      {/* Дни недели + пары: область, реагирующая на свайп */}
      <div className={styles.swipeArea} onTouchStart={onTouchStart} onTouchEnd={onTouchEnd}>
        <div className={styles.days} role="tablist" aria-label="Дни недели">
          {WEEKDAYS.map((name, i) => {
            const date = addDays(weekStart, i);
            const count = hasLessons(i).length;
            const isSelected = i === dayIndex;
            const isToday = isSameDay(date, today);

            return (
              <button
                key={name}
                type="button"
                role="tab"
                aria-selected={isSelected}
                aria-label={date.toLocaleDateString('ru-RU', { weekday: 'long', day: 'numeric', month: 'long' })}
                className={[
                  styles.day,
                  isSelected ? styles['day--selected'] : '',
                  isToday ? styles['day--today'] : '',
                ].join(' ')}
                onClick={() => setDayIndex(i)}
              >
                <span className={styles.dayName}>{name}</span>
                <span className={styles.dayNumber}>{date.getDate()}</span>
                <span className={styles.dots} aria-hidden="true">
                  {Array.from({ length: Math.min(count, 6) }).map((_, k) => (
                    <span key={k} className={styles.dot} />
                  ))}
                </span>
              </button>
            );
          })}
        </div>

        <section className={styles.daySection}>
          <div className={styles.dayHeader}>
            <h2 className={styles.dayTitle}>
              {isSameDay(selectedDate, today)
                ? 'Сегодня'
                : selectedDate.toLocaleDateString('ru-RU', { weekday: 'long', day: 'numeric', month: 'long' })}
            </h2>
            <span className={styles.lessonCount}>
              {lessons.length ? `Пар: ${lessons.length}` : ''}
            </span>
          </div>

          {lessons.length === 0 ? (
            <div className={styles.empty}>В этот день пар нет</div>
          ) : (
            <ul className={styles.lessonList}>
              {lessons.map((lesson) => {
                const { start, end } = SLOTS[lesson.slot];
                const status = getStatus(lesson.slot);

                if (error) return <StateMessage error>{error}</StateMessage>;
                if (isLoading && timetable.length === 0) return <StateMessage>Загрузка...</StateMessage>;

                return (
                  <li
                    key={lesson.id}
                    className={`${styles.lesson} ${styles[`lesson--${status}`]}`}
                  >
                    <div className={styles.time}>
                      <span className={styles.timeStart}>{start}</span>
                      <span className={styles.timeEnd}>{end}</span>
                    </div>

                    <div className={styles.lessonBody}>
                      <div className={styles.lessonTop}>
                        <h3 className={styles.subject}>{lesson.subject}</h3>
                        <span className={`${styles.kind} ${styles[`kind--${lesson.kind}`]}`}>
                          {lesson.kind}
                        </span>
                      </div>
                      <p className={styles.meta}>{lesson.teacher}</p>
                      <p className={styles.meta}>{lesson.room}</p>
                      {status === 'current' && <p className={styles.now}>Идёт сейчас</p>}
                    </div>
                  </li>
                );
              })}
            </ul>
          )}
        </section>
      </div>
    </div>
  );
}
