import type { SyntheticReview } from "@hipercare/api-client";

export type DemoReviewAction = SyntheticReview["action"];
export type PipelineDemo = {
  state: "queued" | "needs_review" | "reviewed" | "invalidated";
  revision: number;
  decision: DemoReviewAction | null;
  statement: string;
};

export function initialPipelineDemo(): PipelineDemo {
  return { state: "queued", revision: 1, decision: null, statement: "No draft yet." };
}

export function advancePipelineDemo(
  state: PipelineDemo,
  action: "run" | "revoke" | DemoReviewAction,
  expectedRevision: number,
): PipelineDemo {
  if (state.revision !== expectedRevision || state.state === "invalidated") {
    throw new Error("Simulation conflict");
  }
  if (action === "revoke") return { ...state, state: "invalidated", revision: state.revision + 1 };
  if (action === "run" && state.state === "queued") {
    return {
      ...state,
      state: "needs_review",
      revision: state.revision + 1,
      statement: "Invented checklist: unchecked.",
    };
  }
  if (state.state !== "needs_review" || action === "run")
    throw new Error("Simulation not reviewable");
  return {
    state: "reviewed",
    revision: state.revision + 1,
    decision: action,
    statement:
      action === "edit"
        ? "Invented checklist: checked."
        : action === "reject"
          ? "Invented draft rejected."
          : state.statement,
  };
}
