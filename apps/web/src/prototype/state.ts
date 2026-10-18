import {
  advancePipelineDemo,
  initialPipelineDemo,
  type PipelineDemo,
  type DemoReviewAction,
} from "../pipeline-demo";
import { encounters, runFixtures } from "./data";

export type EncounterStage = "Scheduled" | "In progress" | "Completed";
export type NoteVersion = {
  version: number;
  statement: "demo_unchecked" | "demo_checked";
  state: "Draft" | "Simulated final";
};
export interface PrototypeState {
  visits: Record<string, EncounterStage>;
  notes: Record<string, readonly NoteVersion[]>;
  runs: Record<string, PipelineDemo>;
  requests: {
    contribution: "Not submitted" | "Pending demo review";
    amendment: "Not submitted" | "Pending demo review";
  };
  activity: readonly string[];
  density: "comfortable" | "compact";
  notice: string;
}
export type PrototypeAction =
  | { type: "visit"; id: string; stage: EncounterStage }
  | { type: "note"; id: string; command: "check" | "finalize" | "amend"; expectedVersion: number }
  | {
      type: "pipeline";
      id: string;
      action: "run" | "revoke" | DemoReviewAction;
      expectedRevision: number;
    }
  | { type: "request"; kind: "contribution" | "amendment" }
  | { type: "density"; value: PrototypeState["density"] }
  | { type: "reset" };

export function initialPrototype(): PrototypeState {
  return {
    visits: Object.fromEntries(
      encounters.map((visit, index) => [visit.id, index === 0 ? "In progress" : "Scheduled"]),
    ),
    notes: Object.fromEntries(
      encounters.map((visit) => [
        visit.id,
        [{ version: 1, statement: "demo_unchecked", state: "Draft" }],
      ]),
    ),
    runs: Object.fromEntries(
      runFixtures.map((run) => [
        run.id,
        run.status === "needs_review"
          ? advancePipelineDemo(initialPipelineDemo(), "run", 1)
          : initialPipelineDemo(),
      ]),
    ),
    requests: { contribution: "Not submitted", amendment: "Not submitted" },
    activity: [],
    density: "comfortable",
    notice: "",
  };
}

function recorded(state: PrototypeState, event: string): PrototypeState {
  return {
    ...state,
    activity: [...state.activity, event],
    notice: `${event} Nothing was sent to a server.`,
  };
}

/** UI-only transitions. They confer no identity, permission, signature or clinical authority. */
export function prototypeReducer(state: PrototypeState, action: PrototypeAction): PrototypeState {
  if (action.type === "reset")
    return {
      ...initialPrototype(),
      notice: "All prototype interactions reset. No stored data was changed.",
    };
  if (action.type === "density")
    return {
      ...state,
      density: action.value,
      notice: "Display preference changed for this tab only.",
    };
  if (action.type === "request") {
    if (state.requests[action.kind] !== "Not submitted") return state;
    return recorded(
      { ...state, requests: { ...state.requests, [action.kind]: "Pending demo review" } },
      `Fixed synthetic ${action.kind} added to the local preview.`,
    );
  }
  if (action.type === "visit") {
    const previous = state.visits[action.id];
    if (
      !previous ||
      !(
        (previous === "Scheduled" && action.stage === "In progress") ||
        (previous === "In progress" && action.stage === "Completed")
      )
    )
      return { ...state, notice: "That demonstration visit transition is unavailable." };
    return recorded(
      { ...state, visits: { ...state.visits, [action.id]: action.stage } },
      `Demo visit ${action.id}: ${action.stage.toLowerCase()}.`,
    );
  }
  if (action.type === "note") {
    const versions = state.notes[action.id];
    const latest = versions?.at(-1);
    if (
      !versions ||
      !latest ||
      latest.version !== action.expectedVersion ||
      (action.command === "amend" ? latest.state !== "Simulated final" : latest.state !== "Draft")
    )
      return { ...state, notice: "Stale or unavailable note action. No version was changed." };
    const next: NoteVersion = {
      version: latest.version + 1,
      statement: action.command === "check" ? "demo_checked" : latest.statement,
      state: action.command === "finalize" ? "Simulated final" : "Draft",
    };
    return recorded(
      { ...state, notes: { ...state.notes, [action.id]: [...versions, next] } },
      `Demo note version ${next.version} created (${next.state.toLowerCase()}). This is not a clinical signature.`,
    );
  }
  const run = state.runs[action.id];
  if (!run) return { ...state, notice: "Unknown synthetic run. No action performed." };
  try {
    const next = advancePipelineDemo(run, action.action, action.expectedRevision);
    return recorded(
      { ...state, runs: { ...state.runs, [action.id]: next } },
      `Demo run ${action.id}: ${action.action}. Chart promotion stays blocked.`,
    );
  } catch {
    return { ...state, notice: "Stale, revoked or already reviewed draft. No action performed." };
  }
}
