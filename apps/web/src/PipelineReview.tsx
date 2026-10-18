import { getSyntheticRun, reviewSyntheticRun, type SyntheticReview } from "@hipercare/api-client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "react-router";
import { advancePipelineDemo, initialPipelineDemo, type DemoReviewAction } from "./pipeline-demo";

const actions: DemoReviewAction[] = ["accept", "edit", "reject"];
const labels = {
  accept: "Accept synthetic draft",
  edit: "Edit to checked and accept",
  reject: "Reject synthetic draft",
};

export function PipelineDemoPage({ embedded = false }: { embedded?: boolean }) {
  const Container = embedded ? "section" : "main";
  const Heading = embedded ? "h2" : "h1";
  const [state, setState] = useState(initialPipelineDemo);
  const [notice, setNotice] = useState("No model, patient data or server connection is used.");
  function act(action: "run" | "revoke" | DemoReviewAction, stale = false) {
    try {
      setState(advancePipelineDemo(state, action, stale ? state.revision - 1 : state.revision));
      setNotice("Local simulation updated. Clinical promotion remains blocked.");
    } catch {
      setNotice("Simulation conflict or revoked access. Reset to try again.");
    }
  }
  return (
    <Container className="governance-demo">
      {!embedded && (
        <header className="site-header">
          <a href="/">HiPerCare home</a>
          <span className="environment">No-model simulation</span>
        </header>
      )}
      <Heading>Review a synthetic draft</Heading>
      <p role="note">
        Fixed invented checklist only. This is a disconnected, in-memory simulation—not AI
        execution, clinician authentication or a chart update. Closing the page discards it.
      </p>
      <h2>Draft and provenance</h2>
      <p>{state.statement}</p>
      <p>
        State: {state.state} · Revision: {state.revision} · Decision: {state.decision ?? "none"}
      </p>
      <p>
        Simulated plugin: synthetic-checklist/1.0.0. No model or prompt. A real API reviewer must
        have fresh server-side authorization.
      </p>
      <div className="demo-actions">
        <button type="button" disabled={state.state !== "queued"} onClick={() => act("run")}>
          Generate fixed demo draft (no AI)
        </button>
        {actions.map((action) => (
          <button
            key={action}
            type="button"
            disabled={state.state !== "needs_review"}
            onClick={() => act(action)}
          >
            {labels[action]}
          </button>
        ))}
        <button type="button" onClick={() => act("accept", true)}>
          Simulate stale review
        </button>
        <button
          type="button"
          disabled={state.state === "invalidated"}
          onClick={() => act("revoke")}
        >
          Simulate revocation
        </button>
        <button
          type="button"
          onClick={() => {
            setState(initialPipelineDemo());
            setNotice("Simulation reset.");
          }}
        >
          Reset simulation
        </button>
      </div>
      <p role="status" aria-live="polite">
        {notice}
      </p>
      <h2>Clinical promotion: blocked</h2>
      <p>
        Accepting or editing does not update a chart. Approved identity, clinical mapping, current
        EHR authority and interoperability validation are still required.
      </p>
    </Container>
  );
}

export function SyntheticRunReviewPage() {
  const { runId = "" } = useParams();
  return <AuthorizedRunReview key={runId} runId={runId} />;
}

function AuthorizedRunReview({ runId }: { runId: string }) {
  const validId = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(runId);
  const query = useQuery({
    queryKey: ["synthetic-run", runId],
    queryFn: () => getSyntheticRun(runId),
    enabled: validId,
    retry: false,
    gcTime: 0,
  });
  const [pending, setPending] = useState<SyntheticReview | null>(null);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const run = query.data;
  async function review(action: DemoReviewAction) {
    if (!run || busy) return;
    const body: SyntheticReview = pending ?? {
      action,
      expected_revision: run.revision,
      idempotency_key: crypto.randomUUID(),
      statement:
        action === "edit"
          ? "demo_checked"
          : action === "reject"
            ? "demo_rejected"
            : "demo_unchecked",
    };
    setPending(body); // Preserve the exact request/key if the response is lost.
    setBusy(true);
    try {
      const csrf =
        document.cookie
          .split("; ")
          .find((item) => item.startsWith("hipercare_pipeline_csrftoken="))
          ?.split("=")[1] ?? "";
      await reviewSyntheticRun(runId, body, csrf);
      setPending(null);
      setNotice("Synthetic review recorded. No chart was changed.");
      await query.refetch();
    } catch {
      setNotice(
        "Review unavailable or conflicting. Refresh to check its status; a retry reuses the same decision key.",
      );
    } finally {
      setBusy(false);
    }
  }
  return (
    <main className="governance-demo">
      <a href="/">HiPerCare home</a>
      <h1>Authorized synthetic run review</h1>
      <p role="note">
        Requires an authorized local session and explicitly enabled synthetic backend. No production
        clinician identity, model execution, patient content or chart promotion.
      </p>
      {!validId || query.isError ? (
        <p>Run unavailable or access denied.</p>
      ) : !run ? (
        <p>Loading synthetic run…</p>
      ) : (
        <>
          <p>
            State: {run.state} · Revision: {run.revision} · Review: {run.review_state}
          </p>
          <p>
            Draft: {run.draft?.statement ?? "No draft available"} · Reviewed statement:{" "}
            {run.reviewed_statement ?? "none"}
          </p>
          <p>
            Plugin: {run.draft?.plugin_version ?? "not run"}. Model: none. Chart promotion: blocked.
          </p>
          <div className="demo-actions">
            {actions.map((action) => (
              <button
                key={action}
                type="button"
                disabled={
                  busy ||
                  run.state !== "needs_review" ||
                  (pending !== null && pending.action !== action)
                }
                onClick={() => void review(action)}
              >
                {labels[action]}
              </button>
            ))}
          </div>
        </>
      )}
      <button
        type="button"
        disabled={busy || !validId}
        onClick={() => {
          void query.refetch();
        }}
      >
        Refresh status
      </button>
      <p role="status" aria-live="polite">
        {notice}
      </p>
    </main>
  );
}
