/**
 * Options for controlling how a Date is formatted.
 */
export interface IFormatDateOptions {
  /** BCP 47 locale string, e.g. "en-US". Defaults to the runtime's default locale. */
  locale?: string;
  /** Whether to include the time portion (HH:MM:SS). Defaults to false. */
  includeTime?: boolean;
  /** Whether to use a short month/day representation. Defaults to false (long form). */
  short?: boolean;
}

/**
 * Formats a {@link Date} object into a human-readable string.
 *
 * @param date    - The Date to format.
 * @param options - Optional formatting preferences.
 * @returns A locale-aware, readable date (and optionally time) string.
 *
 * @example
 * formatDate(new Date("2024-06-15T09:05:00Z"));
 * // → "June 15, 2024"
 *
 * formatDate(new Date("2024-06-15T09:05:00Z"), { includeTime: true });
 * // → "June 15, 2024, 9:05:00 AM"
 *
 * formatDate(new Date("2024-06-15"), { short: true });
 * // → "Jun 15, 2024"
 */
export function formatDate(
  date: Date,
  options: IFormatDateOptions = {},
): string {
  const { locale, includeTime = false, short = false } = options;

  const dateFormatOptions: Intl.DateTimeFormatOptions = {
    year: "numeric",
    month: short ? "short" : "long",
    day: "numeric",
    ...(includeTime && {
      hour: "numeric",
      minute: "2-digit",
      second: "2-digit",
    }),
  };

  return new Intl.DateTimeFormat(locale, dateFormatOptions).format(date);
}
