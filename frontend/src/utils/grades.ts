import type { Controls, Discipline } from '../types/discipline';

// Максимумы по составляющим БРС (вместе с посещениями = 130)
export const CONTROL_MAX: Controls = {
  current: 45,
  semester: 40,
  labor: 5,
  achievements: 10,
  additional: 10,
};

// Убираем хвосты вида 2.8600000001
export const fmt = (n: number) => String(Number(n.toFixed(2)));

export function getStats(d: Discipline) {
  const attended = d.lessons.filter((l) => l.status === 'attended').length;
  const missed = d.lessons.filter((l) => l.status === 'missed').length;
  const upcoming = d.lessons.filter((l) => l.status === 'upcoming').length;

  const pointsPerVisit = d.lessons.length ? d.attendanceMax / d.lessons.length : 0;
  const attendancePoints = attended * pointsPerVisit;
  const attendanceLeft = upcoming * pointsPerVisit;

  const { current, semester, labor, achievements, additional } = d.controls;
  const score = attendancePoints + current + semester + labor + achievements + additional;

  return {
    attended,
    missed,
    upcoming,
    pointsPerVisit,
    attendancePoints,
    attendanceLeft,
    score,
    toPass: Math.max(0, d.passScore - score),
    passed: score >= d.passScore,
  };
}
