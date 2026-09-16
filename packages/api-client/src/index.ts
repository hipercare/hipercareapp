import type { components } from "./schema";

export type HealthResponse = components["schemas"]["HealthResponse"];
export type CurrentUserResponse = components["schemas"]["CurrentUserResponse"];
export type MembershipContext = components["schemas"]["MembershipContext"];
export type Capability = components["schemas"]["CapabilitiesEnum"];
export type AsyncJob = components["schemas"]["AsyncJobResponse"];
export type DocumentProcessingJobRequest = components["schemas"]["DocumentProcessingJobRequest"];

export class ApiError extends Error {
  constructor(
    public readonly status: number,
    message: string,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

export async function requestJson<T>(path: string, init: RequestInit = {}): Promise<T> {
  if (!path.startsWith("/api/")) throw new Error("API paths must remain same-origin");

  const response = await fetch(path, {
    ...init,
    credentials: "include",
    headers: { Accept: "application/json", ...init.headers },
  });

  if (!response.ok) throw new ApiError(response.status, `API request failed (${response.status})`);
  return (await response.json()) as T;
}

export function getHealth(): Promise<HealthResponse> {
  return requestJson<HealthResponse>("/api/v1/health/");
}

export function getCurrentUser(): Promise<CurrentUserResponse> {
  return requestJson<CurrentUserResponse>("/api/v1/me/");
}

export function createDocumentProcessingJob(
  request: DocumentProcessingJobRequest,
): Promise<AsyncJob> {
  return requestJson<AsyncJob>("/api/v1/document-processing-jobs/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(request),
  });
}

export function getAsyncJob(jobId: string): Promise<AsyncJob> {
  return requestJson<AsyncJob>(`/api/v1/jobs/${encodeURIComponent(jobId)}/`);
}

export function cancelAsyncJob(jobId: string): Promise<AsyncJob> {
  return requestJson<AsyncJob>(`/api/v1/jobs/${encodeURIComponent(jobId)}/cancel/`, {
    method: "POST",
  });
}

export function retryAsyncJob(jobId: string): Promise<AsyncJob> {
  return requestJson<AsyncJob>(`/api/v1/jobs/${encodeURIComponent(jobId)}/retry/`, {
    method: "POST",
  });
}

/** Presentation helper only. The server must authorize every operation independently. */
export function hasCapability(context: MembershipContext, capability: Capability): boolean {
  return context.capabilities.includes(capability);
}

export { createSyntheticRun, getSyntheticRun, reviewSyntheticRun } from "./pipelines";
export type { SyntheticRun, SyntheticRunRequest, SyntheticReview } from "./pipelines";
