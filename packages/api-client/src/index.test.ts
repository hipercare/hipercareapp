import { afterEach, describe, expect, it, vi } from "vitest";

import {
  createDocumentProcessingJob,
  getAsyncJob,
  getCurrentUser,
  getHealth,
  hasCapability,
  requestJson,
} from "./index";

afterEach(() => vi.unstubAllGlobals());

describe("API client", () => {
  it("rejects non-API destinations", async () => {
    await expect(requestJson("https://example.invalid/records")).rejects.toThrow("same-origin");
  });

  it("uses same-origin credentials", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValue(new Response(JSON.stringify({ status: "ok" }), { status: 200 }));
    vi.stubGlobal("fetch", fetchMock);
    await getHealth();
    expect(fetchMock).toHaveBeenCalledWith(
      "/api/v1/health/",
      expect.objectContaining({ credentials: "include" }),
    );
  });

  it("uses the authenticated context endpoint for deployment capabilities", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValue(
        new Response(
          JSON.stringify({ id: "1", email: "synthetic@example.invalid", memberships: [] }),
          { status: 200 },
        ),
      );
    vi.stubGlobal("fetch", fetchMock);
    await getCurrentUser();
    expect(fetchMock).toHaveBeenCalledWith(
      "/api/v1/me/",
      expect.objectContaining({ credentials: "include" }),
    );
  });

  it("supports capability-driven presentation without treating profiles as editions", () => {
    expect(
      hasCapability(
        {
          organization_id: "00000000-0000-4000-8000-000000000001",
          organization_name: "Synthetic Clinic",
          role: "physician",
          deployment_configured: true,
          deployment_mode: "native",
          care_setting_profile: "clinic",
          repository_key: "native",
          jurisdiction_code: "us",
          country_pack_version: "foundation-1",
          configuration_version: 1,
          capabilities: ["patients.read", "encounters.outpatient"],
        },
        "encounters.outpatient",
      ),
    ).toBe(true);
  });

  it("creates identifier-only synthetic document jobs and supports polling", async () => {
    const job = { id: "00000000-0000-4000-8000-000000000001" };
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(new Response(JSON.stringify(job), { status: 202 }))
      .mockResolvedValueOnce(new Response(JSON.stringify(job), { status: 200 }));
    vi.stubGlobal("fetch", fetchMock);
    await createDocumentProcessingJob({
      organization_id: "00000000-0000-4000-8000-000000000002",
      idempotency_key: "synthetic-job-1",
      input_reference: "urn:hipercare:synthetic-document:00000000-0000-4000-8000-000000000003",
    });
    expect(fetchMock).toHaveBeenCalledWith(
      "/api/v1/document-processing-jobs/",
      expect.objectContaining({ method: "POST", credentials: "include" }),
    );

    await getAsyncJob("00000000-0000-4000-8000-000000000001");
    expect(fetchMock).toHaveBeenLastCalledWith(
      "/api/v1/jobs/00000000-0000-4000-8000-000000000001/",
      expect.objectContaining({ credentials: "include" }),
    );
  });
});
