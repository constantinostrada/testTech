/**
 * Health check utility.
 *
 * Returns a snapshot of the current process health that can be consumed by
 * monitoring endpoints or internal diagnostics.
 */

/** Shape of the value returned by {@link checkHealth}. */
export interface IHealthStatus {
  /** Constant "ok" — presence of this response already signals liveness. */
  status: "ok";
  /** ISO-8601 timestamp recorded at the moment of the check. */
  timestamp: string;
  /** Process uptime in seconds, sourced from `process.uptime()`. */
  uptime: number;
}

/**
 * Returns the current health status of the application.
 *
 * @returns An {@link IHealthStatus} object with status, timestamp, and uptime.
 *
 * @example
 * ```ts
 * const health = checkHealth();
 * // { status: "ok", timestamp: "2024-01-15T10:30:00.000Z", uptime: 42.3 }
 * ```
 */
export function checkHealth(): IHealthStatus {
  return {
    status: "ok",
    timestamp: new Date().toISOString(),
    uptime: process.uptime(),
  };
}
