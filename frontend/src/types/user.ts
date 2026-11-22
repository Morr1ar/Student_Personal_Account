export type Gender = 'male' | 'female';
export type LearningType = 'budget' | 'target' | 'paid';
export type StudentStatus = 'active' | 'expelled' | 'graduate' | 'academic_leave';
export type StudyForm = 'full_time' | 'part_time' | 'extramural';

export interface StudentProfile {
  id: string;
  fio: string;           // ФИО студента
  faculty: string;       // Формирующее подразделение (институт/факультет)
  department: string;    // Направление подготовки
  chair: string;         // Выпускающее подразделение (кафедра)
  course: number;        // Курс (1-6)
  group: string;         // Группа
  login: string;         // Учебный логин (например ivanov.i.i@edu.mirea.ru); студент его не меняет
  email: string;         // Личная почта студента (любая: mail, gmail и т.д.); студент может менять
  phone: string;         // Контактный телефон

  // Поля страницы профиля: сервер уже может их присылать, на фронтенде пока заглушки
  studentCardNumber?: string;
  birthDate?: string;   // бэкенд возвращает как birth_date (нужна маппинг-функция)
  gender?: Gender;
  learningType?: LearningType;  // бэкенд возвращает как learning_type (нужна маппинг-функция)
  status?: StudentStatus;
  studyForm?: StudyForm;
}
