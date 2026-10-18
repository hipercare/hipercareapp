import { readFileSync, readdirSync } from "node:fs";
import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router";
import { afterEach, describe, expect, it, vi } from "vitest";
import { App } from "../App";
import { encounters, filterPatients, patients, resourceGroups } from "./data";
import { navigation, patientTabs, screenCatalog } from "./navigation";
import { initialPrototype, prototypeReducer } from "./state";

function renderRoute(path: string) {
  // Intentionally no QueryClientProvider: prototype routes must not mount an
  // API-backed React Query consumer. Server render is not browser acceptance.
  return renderToStaticMarkup(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>,
  );
}

afterEach(() => vi.unstubAllGlobals());

describe("PLAN frontend screen coverage", () => {
  it.each(screenCatalog)("renders $path without an API context", ({ path }) => {
    const fetch = vi.fn(() => {
      throw new Error("Prototype attempted a network call");
    });
    vi.stubGlobal("fetch", fetch);
    const html = renderRoute(path);
    expect(html).toContain("Synthetic data only");
    expect(html).toContain("No backend, model calls or chart changes.");
    expect(html).toContain('aria-label="Main navigation"');
    expect(html).not.toContain("not found</h1>");
    expect(html.match(/<main\b/g)).toHaveLength(1);
    expect(html.match(/<h1\b/g)).toHaveLength(1);
    expect(fetch).not.toHaveBeenCalled();
  });

  it("has unique entry points and covers each top-level navigation destination", () => {
    const paths = new Set(screenCatalog.map((page) => page.path));
    expect(paths.size).toBe(screenCatalog.length);
    for (const group of navigation)
      for (const item of group.items) expect(paths.has(item.to)).toBe(true);
    expect(resourceGroups.flatMap((group) => group.types)).toHaveLength(28);
  });

  it("renders every demo patient section without selecting another patient", () => {
    for (const patient of patients)
      for (const [section] of patientTabs) {
        const html = renderRoute(`/patients/${patient.id}${section ? `/${section}` : ""}`);
        expect(html).toContain(`<h1>${patient.label}</h1>`);
        expect(html).not.toContain("not found</h1>");
      }
    for (const visit of encounters)
      expect(renderRoute(`/encounters/${visit.id}`)).toContain("Visit workspace");
  });

  it("all rendered internal links resolve, including nested patient and run links", () => {
    const visited = new Set<string>();
    const queue = screenCatalog.map((page) => page.path);
    while (queue.length) {
      const path = queue.shift();
      if (!path || visited.has(path)) continue;
      visited.add(path);
      expect(visited.size).toBeLessThan(200);
      const html = renderRoute(path);
      expect(html, `Broken route: ${path}`).not.toContain("not found</h1>");
      for (const match of html.matchAll(/href="([^"]+)"/g)) {
        const href = match[1] ?? "";
        if (href.startsWith("#")) {
          expect(html).toContain(`id="${href.slice(1)}"`);
        } else {
          expect(href.startsWith("/"), `Unexpected remote link: ${href}`).toBe(true);
          expect(href).not.toMatch(/^\/(api|synthetic-runs)\//);
          if (!visited.has(href)) queue.push(href);
        }
      }
    }
    expect(visited.size).toBeGreaterThan(screenCatalog.length);
  });

  it.each([
    "/missing",
    "/patients/missing",
    "/patients/demo-a/missing",
    "/encounters/missing",
    "/pipelines/runs/missing",
    "/reviews/missing",
    "/pipelines/definitions/missing",
    "/patient-portal/missing",
  ])("fails safely on unknown address %s", (path) => {
    const html = renderRoute(path);
    expect(html).toContain("not found</h1>");
    expect(html).toContain("No record was fetched and no fallback patient was selected.");
  });

  it("marks the current route and provides a labeled mobile navigation control", () => {
    const html = renderRoute("/patients/demo-a");
    expect(html).toMatch(/aria-current="page"[^>]+href="\/patients"/);
    expect(html).toContain('aria-controls="workspace-sidebar"');
    expect(html).toContain('aria-expanded="false"');
    expect(html).toContain('href="#main-content"');
    expect(html).toContain('id="main-content"');
  });

  it("keeps emergency actions unavailable and clinical promotion blocked", () => {
    expect(renderRoute("/governance/emergency")).toMatch(
      /<button[^>]+disabled=""[^>]*>Emergency access unavailable<\/button>/,
    );
    expect(renderRoute("/reviews/run-a")).toContain("Clinical promotion: blocked");
    expect(renderRoute("/patients/demo-a/medications")).toContain("Deferred capability");
  });

  it("prototype source has no network, storage, telemetry or unsafe narrative rendering", () => {
    const directory = new URL(".", import.meta.url);
    const files = readdirSync(directory).filter(
      (name) => /\.tsx?$/.test(name) && !name.includes(".test."),
    );
    for (const file of files) {
      const source = readFileSync(new URL(file, directory), "utf8");
      expect(source, file).not.toMatch(
        /\b(fetch|XMLHttpRequest|WebSocket|EventSource|sendBeacon|localStorage|sessionStorage|indexedDB|dangerouslySetInnerHTML)\b/,
      );
      expect(source, file).not.toMatch(/type=["'](?:file|password)["']/);
    }
  });
});

describe("synthetic directory filtering", () => {
  it("searches only fixed records and composes team and text filters", () => {
    expect(filterPatients("  syn-001  ", "all").map((patient) => patient.id)).toEqual(["demo-a"]);
    expect(filterPatients("DEMO PATIENT", "Demo team South")).toHaveLength(3);
    expect(filterPatients("SYN-001", "Demo team South")).toHaveLength(0);
    expect(filterPatients("not a demo record", "all")).toEqual([]);
    expect(filterPatients("", "all")).toHaveLength(6);
  });
});

describe("in-memory walkthrough transitions", () => {
  it("starts a visit and completes it without mutating the initial state", () => {
    const original = initialPrototype();
    const started = prototypeReducer(original, {
      type: "visit",
      id: "visit-b",
      stage: "In progress",
    });
    const completed = prototypeReducer(started, {
      type: "visit",
      id: "visit-b",
      stage: "Completed",
    });
    expect(original.visits["visit-b"]).toBe("Scheduled");
    expect(completed.visits["visit-b"]).toBe("Completed");
    expect(completed.activity).toHaveLength(2);
    const replay = prototypeReducer(completed, {
      type: "visit",
      id: "visit-b",
      stage: "In progress",
    });
    expect(replay.visits).toEqual(completed.visits);
    const unknown = prototypeReducer(original, {
      type: "visit",
      id: "unknown",
      stage: "Completed",
    });
    expect(unknown.visits).toEqual(original.visits);
  });

  it("appends note revisions, refuses stale edits and preserves finalized history", () => {
    const original = initialPrototype();
    const checked = prototypeReducer(original, {
      type: "note",
      id: "visit-a",
      command: "check",
      expectedVersion: 1,
    });
    const final = prototypeReducer(checked, {
      type: "note",
      id: "visit-a",
      command: "finalize",
      expectedVersion: 2,
    });
    expect(final.notes["visit-a"]?.at(-1)?.state).toBe("Simulated final");
    const blocked = prototypeReducer(final, {
      type: "note",
      id: "visit-a",
      command: "check",
      expectedVersion: 3,
    });
    expect(blocked.notes).toEqual(final.notes);
    const amended = prototypeReducer(final, {
      type: "note",
      id: "visit-a",
      command: "amend",
      expectedVersion: 3,
    });
    expect(amended.notes["visit-a"]).toHaveLength(4);
    expect(amended.notes["visit-a"]?.at(-1)?.state).toBe("Draft");
    expect(amended.notes["visit-a"]?.[2]).toEqual(final.notes["visit-a"]?.[2]);
    expect(original.notes["visit-a"]).toHaveLength(1);
    expect(
      prototypeReducer(amended, {
        type: "note",
        id: "visit-a",
        command: "finalize",
        expectedVersion: 1,
      }).notes,
    ).toEqual(amended.notes);
    expect(
      prototypeReducer(original, {
        type: "note",
        id: "missing",
        command: "check",
        expectedVersion: 1,
      }).notes,
    ).toEqual(original.notes);
  });

  it.each(["accept", "edit", "reject"] as const)(
    "records %s once and never changes the record",
    (action) => {
      const original = initialPrototype();
      const reviewed = prototypeReducer(original, {
        type: "pipeline",
        id: "run-a",
        action,
        expectedRevision: 2,
      });
      expect(reviewed.runs["run-a"]?.decision).toBe(action);
      expect(reviewed.runs["run-a"]?.state).toBe("reviewed");
      expect(reviewed.notes).toEqual(original.notes);
      expect(reviewed.notice).toContain("Chart promotion stays blocked");
      expect(reviewed.activity).toHaveLength(1);
      const replay = prototypeReducer(reviewed, {
        type: "pipeline",
        id: "run-a",
        action,
        expectedRevision: 3,
      });
      expect(replay.activity).toEqual(reviewed.activity);
      expect(replay.runs).toEqual(reviewed.runs);
    },
  );

  it("generates only fixed output and refuses stale, revoked or unknown runs", () => {
    const original = initialPrototype();
    const stale = prototypeReducer(original, {
      type: "pipeline",
      id: "run-a",
      action: "accept",
      expectedRevision: 1,
    });
    expect(stale.runs).toEqual(original.runs);
    const generated = prototypeReducer(original, {
      type: "pipeline",
      id: "run-b",
      action: "run",
      expectedRevision: 1,
    });
    expect(generated.runs["run-b"]?.statement).toBe("Invented checklist: unchecked.");
    const revoked = prototypeReducer(generated, {
      type: "pipeline",
      id: "run-b",
      action: "revoke",
      expectedRevision: 2,
    });
    const denied = prototypeReducer(revoked, {
      type: "pipeline",
      id: "run-b",
      action: "accept",
      expectedRevision: 3,
    });
    expect(denied.runs).toEqual(revoked.runs);
    expect(denied.activity).toEqual(revoked.activity);
    expect(
      prototypeReducer(original, {
        type: "pipeline",
        id: "unknown",
        action: "run",
        expectedRevision: 1,
      }).runs,
    ).toEqual(original.runs);
  });

  it("request previews never overwrite notes, and duplicate requests are ignored", () => {
    const original = initialPrototype();
    for (const kind of ["contribution", "amendment"] as const) {
      const requested = prototypeReducer(original, { type: "request", kind });
      expect(requested.requests[kind]).toBe("Pending demo review");
      expect(requested.notes).toEqual(original.notes);
      expect(prototypeReducer(requested, { type: "request", kind })).toBe(requested);
    }
  });

  it("a fresh load and explicit reset clear state without clearing stored data", () => {
    const original = initialPrototype();
    const changed = prototypeReducer(
      prototypeReducer(original, { type: "request", kind: "amendment" }),
      { type: "density", value: "compact" },
    );
    expect(changed.density).toBe("compact");
    const reset = prototypeReducer(changed, { type: "reset" });
    expect({ ...reset, notice: "" }).toEqual(initialPrototype());
    expect(initialPrototype()).toEqual(original);
  });
});
