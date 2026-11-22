export type DisciplineType = 'credit' | 'exam'; // зачёт / экзамен
export type LessonKind = 'lecture' | 'practice';
// посетил / пропустил / ещё не наступило / прошло, но преподаватель не отметил
export type LessonStatus = 'attended' | 'missed' | 'upcoming' | 'unmarked';
export type ScorePartKey = 'current' | 'attendance' | 'semester' | 'labor' | 'achievements' | 'additional';

// Ответ на GET /disciplines (карточки на странице «Успеваемость»)
export interface DisciplineSummary {
  id: string;
  name: string;
  type: DisciplineType;
  score: number;           // набрано баллов всего
  maxScore: number;        // максимум баллов (например 130)
  passScore: number;       // порог для «Зачтено» / «3» (например 40)
  pointsPerVisit: number;  // баллов за одно посещение
  remainingVisits: number; // сколько посещений ещё впереди
}

// Составляющая БРС (текущий контроль, посещения и т.д.)
export interface ScorePart {
  key: ScorePartKey;
  label: string;           // подпись, которую увидит студент
  score: number;           // набрано
  max: number;             // максимум по этой составляющей
}

export interface Lesson {
  id: string;
  date: string;            // ISO: 2026-09-11T14:20:00
  kind: LessonKind;
  status: LessonStatus;
}

// Ответ на GET /disciplines/:id (страница дисциплины)
export interface DisciplineDetails extends DisciplineSummary {
  scoreParts: ScorePart[]; // в том порядке, в каком рисуются на шкале
  lessons: Lesson[];
}
