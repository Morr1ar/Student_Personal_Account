// Российский номер: 10 цифр без кода страны. Принимает любой привычный вид:
// +79160000001, 89160000001, 9160000001, +7 (916) 000-00-01
function getNationalDigits(raw: string): string | null {
  let digits = raw.replace(/\D/g, '');
  if (digits.length === 11 && (digits[0] === '7' || digits[0] === '8')) digits = digits.slice(1);
  return digits.length === 10 ? digits : null;
}

// Для показа студенту: +79160000001 -> +7 (916) 000-00-01.
// Если номер не удалось разобрать (чужой формат), возвращается как есть.
export function formatPhone(raw: string | null | undefined): string {
  if (!raw) return '';
  const d = getNationalDigits(raw);
  if (!d) return raw;
  return `+7 (${d.slice(0, 3)}) ${d.slice(3, 6)}-${d.slice(6, 8)}-${d.slice(8)}`;
}

// Для отправки на сервер: любой ввод -> +79160000001, а если номер неверный, то null
export function toApiPhone(raw: string): string | null {
  const d = getNationalDigits(raw);
  return d ? `+7${d}` : null;
}
