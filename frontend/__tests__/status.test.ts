/**
 * @jest-environment node
 */

import { GET } from "@/app/status/route";

describe("GET /status", () => {
  it("returns 200", async () => {
    const response = GET();
    expect(response.status).toBe(200);
  });

  it("returns a data envelope", async () => {
    const response = GET();
    const body = await response.json();
    expect(body).toHaveProperty("data");
  });

  it("returns a valid ISO 8601 timestamp", async () => {
    const before = Date.now();
    const response = GET();
    const after = Date.now();

    const { data } = await response.json();
    const ts = new Date(data.timestamp).getTime();

    expect(ts).toBeGreaterThanOrEqual(before);
    expect(ts).toBeLessThanOrEqual(after);
  });

  it("returns the current Node.js version", async () => {
    const response = GET();
    const { data } = await response.json();
    expect(data.nodeVersion).toBe(process.version);
  });

  it("returns the active environment name", async () => {
    const response = GET();
    const { data } = await response.json();
    expect(data.environment).toBe(process.env.NODE_ENV ?? "development");
  });
});
