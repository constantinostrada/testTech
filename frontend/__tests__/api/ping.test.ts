/**
 * @jest-environment node
 */
import { GET } from "@/app/api/ping/route";

describe("GET /api/ping", () => {
  it("returns status ok", async () => {
    const response = GET();
    const body = await response.json();

    expect(response.status).toBe(200);
    expect(body.status).toBe("ok");
  });

  it("returns a valid ISO-8601 timestamp", async () => {
    const before = Date.now();
    const response = GET();
    const after = Date.now();
    const body = await response.json();

    const ts = new Date(body.timestamp).getTime();
    expect(ts).toBeGreaterThanOrEqual(before);
    expect(ts).toBeLessThanOrEqual(after);
  });
});
