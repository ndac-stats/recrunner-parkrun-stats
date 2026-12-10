
/** Convert an unknown value to a string. */
export function asString(value: unknown): string {
  return value == null ? '' : String(value);
}

/** Convert common boolean representations to a boolean. */
export function asBoolean(value: unknown): boolean {
  if (typeof value === 'boolean') return value;
  if (typeof value === 'number') return value !== 0;

  return ['true', 'yes', '1', 'y'].includes(
    String(value ?? '').trim().toLowerCase()
  );
}

/**
 * Convert a numeric value or numeric string to a number.
 * Removes formatting characters such as units and commas.
 */
export function asNumber(value: unknown): number | undefined {
  if (typeof value === 'number') {
    return Number.isFinite(value) ? value : undefined;
  }

  if (typeof value === 'string') {
    const number = Number(value.replace(/[^0-9.]/g, ''));

    return Number.isFinite(number) ? number : undefined;
  }

  return undefined;
}

/**
 * Normalise dates to YYYY-MM-DD.
 * Preserve the original value if JavaScript cannot parse it.
 */
export function parseDate(value: unknown): string {
  if (!value) return '';

  const raw = String(value);
  const date = new Date(raw);

  return Number.isNaN(date.getTime())
    ? raw
    : date.toISOString().slice(0, 10);
}

/** Convert HH:MM:SS or MM:SS into total seconds. */
export function secondsFromTime(value: unknown): number | undefined {
  if (typeof value !== 'string') return undefined;

  const parts = value.trim().split(':').map(Number);

  if (parts.length < 2 || parts.some(Number.isNaN)) {
    return undefined;
  }

  return parts.reduce((total, part) => total * 60 + part, 0);
}

/** Convert total seconds into HH:MM:SS or MM:SS. */
export function timeFromSeconds(value: number): string | undefined {
  if (!Number.isFinite(value) || value < 0) return undefined;

  const totalSeconds = Math.floor(value);
  const hours = Math.floor(totalSeconds / 3600);
  const minutes = Math.floor((totalSeconds % 3600) / 60);
  const seconds = totalSeconds % 60;

  const pad = (n: number) => String(n).padStart(2, '0');

  if (hours > 0) {
    return `${pad(hours)}:${pad(minutes)}:${pad(seconds)}`;
  }

  return `${pad(minutes)}:${pad(seconds)}`;
}

/** Extract YYYY-MM from a normalised date. */
export function monthKey(date: string): string {
  return date.slice(0, 7);
}

/** Format a normalised date for display using Australian conventions. */
export function formatDate(date: string): string {
  const parsed = new Date(`${date}T00:00:00`);

  if (Number.isNaN(parsed.getTime())) return date;

  return parsed.toLocaleDateString('en-AU', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  });
}
