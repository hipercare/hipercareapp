import type { components } from "./schema";

export type SyntheticRun = components["schemas"]["SyntheticRunResponse"];
export type SyntheticReview = components["schemas"]["SyntheticReviewRequest"];
export type SyntheticRunRequest = components["schemas"]["SyntheticRunRequest"];

function runPath(runId: string): string {
  if (!/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(runId)) {
    throw new Error("Invalid run identifier");
  }
  return `/api/v1/synthetic-pipeline-runs/${runId}/`;
}

async function call(path: string, init: RequestInit): Promise<SyntheticRun> {
  const response = await fetch(path, {
    ...init,
    credentials: "same-origin",
    mode: "same-origin",
    redirect: "error",
    cache: "no-store",
    headers: { Accept: "application/json", ...init.headers },
  });
  if (!response.ok) throw new Error(`Synthetic API request failed (${response.status})`);
  if (!response.headers.get("cache-control")?.includes("no-store")) {
    throw new Error("Synthetic API response must not be cached");
  }
  return (await response.json()) as SyntheticRun;
}

function jsonRequest(body: SyntheticReview | SyntheticRunRequest, csrfToken: string): RequestInit {
  if (!/^[a-zA-Z0-9]{32,64}$/.test(csrfToken)) throw new Error("A session CSRF token is required");
  return {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-CSRFToken": csrfToken },
    body: JSON.stringify(body),
  };
}

export function getSyntheticRun(runId: string): Promise<SyntheticRun> {
  return call(runPath(runId), { method: "GET" });
}

export function createSyntheticRun(
  body: SyntheticRunRequest,
  csrfToken: string,
): Promise<SyntheticRun> {
  return call("/api/v1/synthetic-pipeline-runs/", jsonRequest(body, csrfToken));
}

export function reviewSyntheticRun(
  runId: string,
  body: SyntheticReview,
  csrfToken: string,
): Promise<SyntheticRun> {
  return call(`${runPath(runId)}review/`, jsonRequest(body, csrfToken));
}
// No chart promotion, worker access or model-execution client method.
