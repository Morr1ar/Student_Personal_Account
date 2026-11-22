// Элемент ответа GET /api/academic-debts
export interface AcademicDebt {
  id: string;
  subject: string;  // название дисциплины
  deadline: string; // срок сдачи, 'YYYY-MM-DD'
}
