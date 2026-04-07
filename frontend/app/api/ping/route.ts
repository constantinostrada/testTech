import { NextResponse } from "next/server";

/**
 * GET /api/ping
 *
 * Lightweight health-check shortcut. Responds before any other API routes
 * and requires no authentication or backend connectivity.
 *
 * @returns {{ status: "ok", timestamp: string }} ISO-8601 timestamp of the server time.
 */
export function GET(): NextResponse {
  return NextResponse.json({
    status: "ok",
    timestamp: new Date().toISOString(),
  });
}
