import type { StudentProfile } from '../types/user';

export const mockStudent: StudentProfile = {
  id: '1',
  fio: 'Иванов Иван Иванович',
  faculty: 'Информационный',
  department: 'Информационные системы',
  chair: 'Программная инженерия',
  course: 3,
  group: 'ИВТ-21',
  createdAt: new Date('2024-01-01'),
  updatedAt: new Date()
};
