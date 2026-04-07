/**
 * Formats a Date object as an ISO-style date string in YYYY-MM-DD format.
 *
 * @param date - The Date instance to format.
 * @returns A string representation of the date in YYYY-MM-DD format.
 *
 * @example
 * formatDate(new Date("2024-03-07T15:30:00Z")); // "2024-03-07"
 */
export function formatDate(date: Date): string {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");

  return `${year}-${month}-${day}`;
}
