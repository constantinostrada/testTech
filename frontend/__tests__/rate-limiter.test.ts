import {
  globalRateLimiter,
  rateLimiterOptions,
} from "@/lib/middleware/rate-limiter";

describe("rateLimiterOptions", () => {
  it("enforces a 15-minute window (900 000 ms)", () => {
    expect(rateLimiterOptions.windowMs).toBe(15 * 60 * 1_000);
  });

  it("allows at most 100 requests per window", () => {
    expect(rateLimiterOptions.limit).toBe(100);
  });

  it("returns HTTP 429 when the limit is exceeded", () => {
    expect(rateLimiterOptions.statusCode).toBe(429);
  });

  it("includes a clear error message in the response body", () => {
    const message = rateLimiterOptions.message as {
      error: string;
      message: string;
      status: number;
    };

    expect(message.error).toBe("Too Many Requests");
    expect(typeof message.message).toBe("string");
    expect(message.message.length).toBeGreaterThan(0);
    expect(message.status).toBe(429);
  });

  it("sends standard RateLimit-* headers", () => {
    expect(rateLimiterOptions.standardHeaders).toBeTruthy();
  });

  it("disables legacy X-RateLimit-* headers", () => {
    expect(rateLimiterOptions.legacyHeaders).toBe(false);
  });
});

describe("globalRateLimiter", () => {
  it("is a callable Express middleware function", () => {
    expect(typeof globalRateLimiter).toBe("function");
  });

  it("exposes a resetKey method for programmatic key reset", () => {
    expect(typeof globalRateLimiter.resetKey).toBe("function");
  });
});
