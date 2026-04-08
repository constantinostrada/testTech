import { NextResponse } from "next/server";

interface IStatusResponse {
  timestamp: string;
  nodeVersion: string;
  environment: string;
}

/**
 * GET /status
 *
 * Returns the current server timestamp, the running Node.js version,
 * and the active environment name (NODE_ENV).
 */
export function GET(): NextResponse<{ data: IStatusResponse }> {
  const data: IStatusResponse = {
    timestamp: new Date().toISOString(),
    nodeVersion: process.version,
    environment: process.env.NODE_ENV ?? "development",
  };

  return NextResponse.json({ data }, { status: 200 });
}
