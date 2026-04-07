import { formatDate } from "./formatDate";

// Pin a fixed Date so tests are locale- and timezone-independent in assertion style.
// All assertions use en-US locale explicitly for determinism.
const TEST_DATE = new Date("2024-06-15T09:05:00Z");

describe("formatDate", () => {
  it("returns a long-form date string by default", () => {
    const result = formatDate(TEST_DATE, { locale: "en-US" });
    expect(result).toBe("June 15, 2024");
  });

  it("returns a short-form date string when short is true", () => {
    const result = formatDate(TEST_DATE, { locale: "en-US", short: true });
    expect(result).toBe("Jun 15, 2024");
  });

  it("includes the time when includeTime is true", () => {
    const result = formatDate(TEST_DATE, {
      locale: "en-US",
      includeTime: true,
    });
    // Should contain the date portion.
    expect(result).toContain("June 15, 2024");
    // Should contain an AM/PM marker (12-hour clock for en-US).
    expect(result).toMatch(/AM|PM/);
  });

  it("combines short and includeTime options", () => {
    const result = formatDate(TEST_DATE, {
      locale: "en-US",
      short: true,
      includeTime: true,
    });
    expect(result).toContain("Jun 15, 2024");
    expect(result).toMatch(/AM|PM/);
  });

  it("formats different dates correctly", () => {
    // Use noon UTC to avoid any local-timezone date boundary crossing.
    const midYear = new Date("2000-07-04T12:00:00Z");
    const result = formatDate(midYear, { locale: "en-US" });
    expect(result).toBe("July 4, 2000");
  });

  it("defaults to the runtime locale when none is specified", () => {
    // Just verifies it returns a non-empty string without throwing.
    const result = formatDate(TEST_DATE);
    expect(typeof result).toBe("string");
    expect(result.length).toBeGreaterThan(0);
  });
});
