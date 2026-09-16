import { afterEach, describe, expect, it, vi } from "vitest";
import { getSyntheticRun, reviewSyntheticRun } from "./pipelines";

afterEach(() => vi.unstubAllGlobals());
describe("synthetic review transport", () => {
  it("denies missing CSRF and invalid run IDs before network I/O", async () => {
    const fetcher = vi.fn();
    vi.stubGlobal("fetch", fetcher);
    expect(() => getSyntheticRun("patient-content")).toThrow();
    expect(() =>
      reviewSyntheticRun(
        "00000000-0000-0000-0000-000000000001",
        {
          action: "accept",
          statement: "demo_unchecked",
          expected_revision: 2,
          idempotency_key: "00000000-0000-0000-0000-000000000002",
        },
        "",
      ),
    ).toThrow();
    expect(fetcher).not.toHaveBeenCalled();
  });
  it("uses fixed same-origin path, no cache, CSRF and body-only review fields", async () => {
    const fetcher = vi
      .fn()
      .mockResolvedValue(new Response("{}", { headers: { "Cache-Control": "no-store" } }));
    vi.stubGlobal("fetch", fetcher);
    await reviewSyntheticRun(
      "00000000-0000-0000-0000-000000000001",
      {
        action: "edit",
        statement: "demo_checked",
        expected_revision: 2,
        idempotency_key: "00000000-0000-0000-0000-000000000002",
      },
      "a".repeat(32),
    );
    expect(fetcher.mock.calls[0]?.[0]).toBe(
      "/api/v1/synthetic-pipeline-runs/00000000-0000-0000-0000-000000000001/review/",
    );
    expect(fetcher.mock.calls[0]?.[1]).toMatchObject({
      cache: "no-store",
      redirect: "error",
      credentials: "same-origin",
    });
  });
});
