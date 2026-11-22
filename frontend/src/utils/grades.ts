import type { DisciplineSummary } from '../types/discipline';

// Убираем хвосты вида 2.8600000001
export const fmt = (n: number) => String(Number(n.toFixed(2)));

// Производные значения: баллы и порог присылает сервер, остальное считаем здесь
export function getProgress(d: DisciplineSummary) {
  return {
    attendanceLeft: d.pointsPerVisit * d.remainingVisits, // ещё можно получить за посещения
    toPass: Math.max(0, d.passScore - d.score),           // до «Зачтено» / «3»
    passed: d.score >= d.passScore,
  };
}
