import { describe, expect, it } from "vitest";
import { applyDemo, canViewDemo, demoIntent, initialDemo } from "./governance-demo";

describe("non-network synthetic governance simulation", () => {
  it("shows acceptance, prospective revocation and independent self preview", () => {
    const pending = applyDemo(initialDemo, "patient", "request", 0);
    expect(canViewDemo("practitioner", pending)).toBe(false);
    const active = applyDemo(pending, "practitioner", "accept", 1);
    expect(canViewDemo("practitioner", active)).toBe(true);
    expect(canViewDemo("outsider", active)).toBe(false);
    const revoked = applyDemo(active, "patient", "revoke", 2);
    expect(canViewDemo("practitioner", revoked)).toBe(false);
    expect(canViewDemo("patient", revoked)).toBe(true);
    expect(initialDemo.history).toEqual([]);
  });
  it("rejects stale transitions without changing prior state", () => {
    const pending = applyDemo(initialDemo, "patient", "request", 0);
    expect(() => applyDemo(pending, "practitioner", "accept", 0)).toThrow("conflict");
    expect(() => applyDemo(pending, "outsider", "accept", 1)).toThrow("unavailable");
    expect(pending.status).toBe("pending");
    expect(demoIntent().schema_version).toBe("1.0.0");
  });
});
