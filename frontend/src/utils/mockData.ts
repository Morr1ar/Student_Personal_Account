import type { StudentProfile } from '../types/user';

export const mockStudent: StudentProfile = {
  id: '1',
  fio: 'Иванов Иван Иванович',
  login: 'student_ivanov@edu.mirea.ru',
  email: 'ivan.ivanov@gmail.com',
  phone: '+7 (999) 123-45-67',
  studentCardNumber: 'ИВТ-21',
  birthDate: '2005-01-01',
  gender: 'male',
  learningType: 'budget',
  status: 'active',
  studyForm: 'full_time',
  faculty: 'Информационный',
  department: 'Информационные системы',
  chair: 'Программная инженерия',
  course: 3,
  group: 'ИВТ-21'
};
