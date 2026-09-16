// Consumer contract only; the UI does not activate a clinical feature.
import { readResource, searchResources } from "@ehrfire/client";
import { afterEach, describe, expect, it, vi } from "vitest";

const tenant = "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa";
afterEach(() => vi.unstubAllGlobals());

describe("isolated EHRFire browser contract", () => {
  it("keeps search content in a CSRF-protected same-origin body", async () => {
    const fetch = vi.fn<typeof globalThis.fetch>().mockResolvedValue(
      new Response(JSON.stringify({ resourceType: "Bundle", type: "searchset" }), {
        headers: { "Content-Type": "application/fhir+json", "Cache-Control": "no-store" },
      }),
    );
    vi.stubGlobal("fetch", fetch);
    await searchResources(tenant, "Patient", { name: "SYNTHETIC" }, "synthetic-csrf");
    expect(fetch).toHaveBeenCalledWith(
      "/fhir/R5/Patient/_search",
      expect.objectContaining({
        method: "POST",
        credentials: "include",
        cache: "no-store",
        redirect: "error",
        body: "name=SYNTHETIC",
        headers: {
          Accept: "application/fhir+json",
          "X-EHRFIRE-Tenant-ID": tenant,
          "Content-Type": "application/x-www-form-urlencoded",
          "X-CSRFToken": "synthetic-csrf",
        },
      }),
    );
  });

  it("does not cache a prior success or expose an upstream denial body", async () => {
    const fetch = vi
      .fn<typeof globalThis.fetch>()
      .mockResolvedValueOnce(
        new Response(JSON.stringify({ resourceType: "Patient", id: "synthetic" }), {
          headers: { "Content-Type": "application/fhir+json" },
        }),
      )
      .mockResolvedValueOnce(new Response("SYNTHETIC private", { status: 403 }));
    vi.stubGlobal("fetch", fetch);
    await expect(readResource(tenant, "Patient", "synthetic")).resolves.toHaveProperty(
      "id",
      "synthetic",
    );
    await expect(readResource(tenant, "Patient", "synthetic")).rejects.toThrow(
      "EHRFire request failed (403)",
    );
    expect(fetch).toHaveBeenCalledTimes(2);
  });
});
