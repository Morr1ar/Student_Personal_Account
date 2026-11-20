export type DisciplineType = 'credit' | 'exam';
export type LessonKind = 'lecture' | 'practice';
export type LessonStatus = 'attended' | 'missed' | 'upcoming';

export interface Lesson {
  id: string;
  date: string; // ISO: 2026-09-11T14:20
  kind: LessonKind;
  status: LessonStatus;
}

export interface Controls {
  current: number;      // текущий контроль
  semester: number;     // семестровый контроль
  labor: number;        // трудовая деятельность
  achievements: number; // достижения
  additional: number;   // дополнительные
}

export interface Discipline {
  id: string;
  name: string;
  type: DisciplineType;  // credit = зачёт, exam = экзамен
  maxScore: number;
  passScore: number;     // порог для «Зачтено» / «3»
  attendanceMax: number; // максимум баллов за посещения
  controls: Controls;    // набранные баллы (без посещений)
  lessons: Lesson[];
}
