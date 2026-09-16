// In-memory simulation only. Not an authentication or authorization component.
import type { GrantIntentDraft } from "@ehrfire/client";

export type DemoActor = "patient" | "practitioner" | "outsider";
export type DemoCommand = "request" | "accept" | "revoke";
export interface DemoState {
  version: number;
  status: "none" | "pending" | "active" | "revoked";
  expiresAt: number | null;
  history: ReadonlyArray<string>;
}
export const initialDemo: DemoState = { version: 0, status: "none", expiresAt: null, history: [] };

export function demoIntent(): GrantIntentDraft {
  return {
    schema_version: "1.0.0",
    patient_id: "synthetic-patient-a",
    recipient_principal_id: "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa",
    purpose: "synthetic-demo",
    resource_types: ["Patient"],
    expires_at: new Date(Date.now() + 3600000).toISOString(),
  };
}

export function canViewDemo(actor: DemoActor, state: DemoState, now = Date.now()): boolean {
  return (
    actor === "patient" ||
    (actor === "practitioner" &&
      state.status === "active" &&
      state.expiresAt !== null &&
      now < state.expiresAt)
  );
}

export function applyDemo(
  state: DemoState,
  actor: DemoActor,
  command: DemoCommand,
  expected: number,
  now = Date.now(),
): DemoState {
  if (state.version !== expected) throw new Error("Simulation conflict. Refresh before retrying.");
  if (command !== "revoke" && state.expiresAt !== null && now >= state.expiresAt)
    throw new Error("Simulated grant expired.");
  let status: DemoState["status"];
  if (actor === "patient" && command === "request" && state.status === "none") status = "pending";
  else if (actor === "practitioner" && command === "accept" && state.status === "pending")
    status = "active";
  else if (
    actor === "patient" &&
    command === "revoke" &&
    (state.status === "active" || state.status === "pending")
  )
    status = "revoked";
  else throw new Error("This simulated action is unavailable.");
  return {
    version: state.version + 1,
    status,
    expiresAt: state.expiresAt ?? now + 3600000,
    history: [...state.history, `Simulated ${command}: version ${state.version + 1}`],
  };
}
