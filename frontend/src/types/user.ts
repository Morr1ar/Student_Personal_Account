export interface StudentProfile {
  id: string;
  fio: string;           // ФИО студента
  faculty: string;       // Факультет
  department: string;    // Направление
  chair: string;         // Кафедра
  course: number;        // Курс (1-5)
  group: string;         // Группа
  createdAt: string;     // ISO-строка (с сервера приходит JSON, а в нём нет Date)
  updatedAt: string;
}
