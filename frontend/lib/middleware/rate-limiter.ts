/**
 * Global rate limiter configuration.
 *
 * Limits each IP address to 100 requests per 15-minute window.
 * Exceeding the limit yields a 429 Too Many Requests response with a
 * structured JSON error body consistent with the rest of the API.
 */

import { rateLimit, type Options } from "express-rate-limit";

/** 15 minutes expressed in milliseconds. */
const WINDOW_MS = 15 * 60 * 1_000;

/** Maximum requests allowed per IP within the window. */
const MAX_REQUESTS = 100;

export const rateLimiterOptions: Partial<Options> = {
  windowMs: WINDOW_MS,
  limit: MAX_REQUESTS,
  statusCode: 429,
  message: {
    error: "Too Many Requests",
    message: "You have exceeded the 100 requests per 15 minutes limit. Please try again later.",
    status: 429,
  },
  /** Send standard RateLimit-* headers so clients can self-throttle. */
  standardHeaders: "draft-8",
  /** Disable the older X-RateLimit-* headers to avoid header duplication. */
  legacyHeaders: false,
};

/**
 * Express middleware that enforces the global rate limit.
 * Attach this to the Express app before any route handlers.
 */
export const globalRateLimiter = rateLimit(rateLimiterOptions);
