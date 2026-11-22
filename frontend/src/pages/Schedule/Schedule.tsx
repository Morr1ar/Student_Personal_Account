import { useEffect, useRef, useState } from 'react';
import type { TouchEvent as ReactTouchEvent } from 'react';
import { useScheduleStore } from '../../store';
import StateMessage from '../../components/common/StateMessage/StateMessage';
import type { ScheduleLesson, ScheduleLessonKind } from '../../types/timetable';
import styles from './Schedule.module.css';

const WEEKDAYS = ['ПН', 'ВТ', 'СР', 'ЧТ', 'ПТ', 'СБ', 'ВС'];

// Подписи типов занятий (сервер присылает коды)
const KIND_LABEL: Record<ScheduleLessonKind, string> = {
  lecture: 'ЛК',
  practice: 'ПР',
  lab: 'ЛР',
};

const SWIPE_DISTANCE = 50; // минимальный сдвиг пальца в px

const addDays = (date: Date, days: number) =>
  new Date(date.getFullYear(), date.getMonth(), date.getDate() + days);

// Понедельник той недели, в которую попадает дата
const startOfWeek = (date: Date) => addDays(date, -((date.getDay() + 6) % 7));

const isSameDay = (a: Date, b: Date) =>
  a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth() && a.getDate() === b.getDate();

const pad = (n: number) => String(n).padStart(2, '0');
const toISODate = (d: Date) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;

// Прошла / идёт сейчас / впереди
function getStatus(lesson: ScheduleLesson, now: Date): 'past' | 'current' | 'upcoming' {
  const start = new Date(`${lesson.date}T${lesson.startTime}`);
  const end = new Date(`${lesson.date}T${lesson.endTime}`);
  if (now >= end) return 'past';
  if (now >= start) return 'current';
  return 'upcoming';
}

export default function Schedule() {
  const [today] = useState(() => new Date());
  const todayWeekStart = startOfWeek(today);

  const [weekOffset, setWeekOffset] = useState(0);
  const [dayIndex, setDayIndex] = useState((today.getDay() + 6) % 7);
  const touchStart = useRef<{ x: number; y: number } | null>(null);

  const { week, error, fetchWeek } = useScheduleStore();

  const weekStart = addDays(todayWeekStart, weekOffset * 7);
  const weekStartISO = toISODate(weekStart);
  const weekEnd = addDays(weekStart, 6);
  const selectedDate = addDays(weekStart, dayIndex);

  // Загружаем неделю при открытии страницы и при листании
  useEffect(() => {
    fetchWeek(weekStartISO);
  }, [fetchWeek, weekStartISO]);

  // Данные считаются актуальными, только если они относятся к показанной неделе
  const weekData = week && week.weekStart === weekStartISO ? week : null;
  const lessonsOfDay = (date: Date) =>
    (weekData?.lessons ?? []).filter((l) => l.date === toISODate(date));

  const lessons = lessonsOfDay(selectedDate).sort((a, b) => a.startTime.localeCompare(b.startTime));
  const now = new Date();

  const changeWeek = (delta: number) => setWeekOffset((w) => w + delta);

  const goToToday = () => {
    setWeekOffset(0);
    setDayIndex((today.getDay() + 6) % 7);
  };

  /* --- Свайп пальцем на телефоне --- */
  const onTouchStart = (e: ReactTouchEvent) => {
    const t = e.touches[0];
    touchStart.current = { x: t.clientX, y: t.clientY };
  };

  const onTouchEnd = (e: ReactTouchEvent) => {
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
              {weekData
                ? `${weekData.weekNumber} неделя · ${weekData.parity === 'even' ? 'чётная' : 'нечётная'}`
                : '...'}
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
            const count = lessonsOfDay(date).length;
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

          {error && !weekData ? (
            <StateMessage error>{error}</StateMessage>
          ) : !weekData ? (
            <StateMessage>Загрузка...</StateMessage>
          ) : lessons.length === 0 ? (
            <div className={styles.empty}>В этот день пар нет</div>
          ) : (
            <ul className={styles.lessonList}>
              {lessons.map((lesson) => {
                const status = getStatus(lesson, now);

                return (
                  <li
                    key={lesson.id}
                    className={[
                      styles.lesson,
                      styles[`lesson--${status}`],
                      lesson.isCancelled ? styles['lesson--cancelled'] : '',
                    ].join(' ')}
                  >
                    <div className={styles.time}>
                      <span className={styles.timeStart}>{lesson.startTime}</span>
                      <span className={styles.timeEnd}>{lesson.endTime}</span>
                    </div>

                    <div className={styles.lessonBody}>
                      <div className={styles.lessonTop}>
                        <h3 className={styles.subject}>{lesson.subject}</h3>
                        <span className={`${styles.kind} ${styles[`kind--${KIND_LABEL[lesson.kind]}`]}`}>
                          {KIND_LABEL[lesson.kind]}
                        </span>
                      </div>
                      <p className={styles.meta}>{lesson.teacher}</p>
                      <p className={styles.meta}>
                        {lesson.building ? `${lesson.room} (${lesson.building})` : lesson.room}
                      </p>
                      {lesson.isCancelled ? (
                        <p className={styles.cancelled}>Отменена</p>
                      ) : (
                        status === 'current' && <p className={styles.now}>Идёт сейчас</p>
                      )}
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
