import { describe, expect, it } from "vitest";

import { formatServiceState } from "./App";

describe("formatServiceState", () => {
  it("uses explicit non-clinical platform states", () => {
    expect(formatServiceState(undefined, false)).toBe("Checking");
    expect(formatServiceState({ service: "core-api", status: "ok", version: "v1" }, false)).toBe(
      "Ready",
    );
    expect(formatServiceState(undefined, true)).toBe("Unavailable");
  });
});
