import { useState } from "react";
import { Link, useLocation, useParams } from "react-router";
import { runFixtures } from "./data";
import { usePrototype } from "./PrototypeContext";
import { PatientIdentity } from "./WorkspacePages";
import {
  Badge,
  ButtonLink,
  EmptyState,
  Facts,
  NotFound,
  Notice,
  PageHeader,
  Panel,
  Tabs,
} from "./ui";

const runLabels = {
  queued: "Queued",
  needs_review: "Needs review",
  reviewed: "Reviewed",
  invalidated: "Access revoked",
} as const;
const pipelineTabs = [
  ["/pipelines", "Runs"],
  ["/pipelines/definitions", "Definitions & safety profiles"],
] as const;

export function PipelinesPage() {
  const { state } = usePrototype();
  return (
    <>
      <PageHeader
        eyebrow="Review & automation"
        title="Pipelines"
        description="Understand the process, inspect each step, and keep people in control."
        action={<Badge tone="teal">No-model demonstrations</Badge>}
      />
      <Tabs items={pipelineTabs} label="Pipeline sections" />
      <Panel
        title="Synthetic runs"
        subtitle="Fixed local states; no worker, broker or backend is contacted."
      >
        <div className="table-wrap">
          <table>
            <caption className="sr-only">In-memory synthetic pipeline runs</caption>
            <thead>
              <tr>
                <th>Pipeline</th>
                <th>Subject</th>
                <th>Created (demo)</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {runFixtures.map((fixture) => (
                <tr key={fixture.id}>
                  <td>
                    <strong>{fixture.title}</strong>
                    <small>{fixture.id} · v1.0.0</small>
                  </td>
                  <td>
                    <PatientIdentity id={fixture.patientId} />
                  </td>
                  <td>{fixture.created}</td>
                  <td>
                    <Badge
                      tone={state.runs[fixture.id]?.state === "needs_review" ? "amber" : "neutral"}
                    >
                      {runLabels[state.runs[fixture.id]?.state ?? "queued"]}
                    </Badge>
                  </td>
                  <td>
                    <Link className="text-link" to={`/pipelines/runs/${fixture.id}`}>
                      Inspect run →
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>
      <Notice>
        A model-backed pipeline has not been enabled. These state changes only illustrate the
        lifecycle of a fixed synthetic checklist.
      </Notice>
    </>
  );
}

export function DefinitionsPage() {
  return (
    <>
      <PageHeader
        eyebrow="Review & automation"
        title="Pipeline definitions"
        description="Versioned processes with explicit boundaries, inputs and review requirements."
      />
      <Tabs items={pipelineTabs} label="Pipeline sections" />
      <div className="two-columns">
        <Panel title="Synthetic checklist" subtitle="synthetic-checklist / 1.0.0">
          <div className="panel-body">
            <Badge tone="teal">Available as a local simulation</Badge>
            <h3>A simple way to explore review.</h3>
            <p className="muted">
              A fixed, invented checklist illustrates draft generation, explicit human review and
              blocked chart promotion.
            </p>
            <Facts
              items={[
                ["Execution", "In-memory frontend transition"],
                ["Model / prompt", "None / none"],
                ["Input", "Fixed invented fixture"],
                ["Output", "Unchecked synthetic checklist"],
              ]}
            />
            <ButtonLink to="/pipelines/definitions/synthetic-checklist">View definition</ButtonLink>
          </div>
        </Panel>
        <Panel title="Model-backed workflows" subtitle="Not selected or enabled">
          <div className="panel-body">
            <Badge tone="amber">Requires separate approval</Badge>
            <h3>Clinical and model scope is intentionally open.</h3>
            <p className="muted">
              Use case, resource mapping, provider terms, privacy controls and clinical evaluation
              are future release gates. HiperHealth belongs only in the restricted worker, never the
              browser.
            </p>
            <ButtonLink to="/governance" secondary>
              Explore safety boundaries
            </ButtonLink>
          </div>
        </Panel>
      </div>
    </>
  );
}

export function DefinitionPage() {
  const { definitionId } = useParams();
  if (definitionId !== "synthetic-checklist") return <NotFound kind="Pipeline definition" />;
  return (
    <>
      <Link className="back-link" to="/pipelines/definitions">
        ← Pipeline definitions
      </Link>
      <PageHeader
        eyebrow="Definition / 1.0.0"
        title="Synthetic checklist"
        description="An inspectable, no-I/O demonstration. No clinical input or model execution."
        action={<ButtonLink to="/pipelines/runs/run-b">Open queued demo run</ButtonLink>}
      />
      <Panel
        title="The review path"
        subtitle="The browser illustrates these stages; it does not execute a backend pipeline."
      >
        <div className="flow-steps">
          {["Fixed fixture", "Synthetic checklist", "Human review", "Blocked proposal"].map(
            (step, index) => (
              <div key={step}>
                <span>{index + 1}</span>
                <h3>{step}</h3>
                <p>{index === 3 ? "No chart mutation" : "In-memory demonstration"}</p>
              </div>
            ),
          )}
        </div>
      </Panel>
      <div className="two-columns">
        <Panel title="Definition contract preview">
          <div className="panel-body">
            <Facts
              items={[
                ["Plugin", "synthetic-checklist/1.0.0"],
                ["Input", "Fixed demo reference, not a clinical snapshot"],
                ["Draft state", "needs_review"],
                ["Allowed decisions", "Accept / fixed edit / reject"],
                ["Model version", "None"],
                ["Prompt version", "None"],
              ]}
            />
          </div>
        </Panel>
        <Panel title="Safety profile preview">
          <div className="panel-body">
            <Facts
              items={[
                ["Network access", "None"],
                ["Worker calls", "None"],
                ["Patient data", "None"],
                ["Chart writes", "Blocked"],
                ["Authority", "No authenticated identity"],
                ["Promotion", "No transport or resource mapping"],
              ]}
            />
          </div>
        </Panel>
      </div>
    </>
  );
}

export function ReviewsPage() {
  const { state } = usePrototype();
  const [filter, setFilter] = useState("needs_review");
  const fixtures = runFixtures.filter(
    (run) => filter === "all" || state.runs[run.id]?.state === filter,
  );
  return (
    <>
      <PageHeader
        eyebrow="Review & automation"
        title="Review queue"
        description="A dedicated space to understand a draft before making a decision."
      />
      <Panel
        title="Synthetic draft reviews"
        subtitle="Review is explicit. Chart promotion remains blocked."
      >
        <div className="filter-bar">
          <label className="select-field">
            Show
            <select value={filter} onChange={(event) => setFilter(event.target.value)}>
              <option value="needs_review">Needs review</option>
              <option value="reviewed">Reviewed</option>
              <option value="invalidated">Access revoked</option>
              <option value="all">All demo runs</option>
            </select>
          </label>
          <span className="filter-count" role="status">
            {fixtures.length} runs
          </span>
        </div>
        {fixtures.length ? (
          <div className="record-list">
            {fixtures.map((fixture) => (
              <Link key={fixture.id} to={`/reviews/${fixture.id}`}>
                <div>
                  <h3>{fixture.title}</h3>
                  <p>{fixture.id} · Fixed fixture · No model or prompt</p>
                </div>
                <Badge
                  tone={state.runs[fixture.id]?.state === "needs_review" ? "amber" : "neutral"}
                >
                  {runLabels[state.runs[fixture.id]?.state ?? "queued"]}
                </Badge>
                <span aria-hidden="true">→</span>
              </Link>
            ))}
          </div>
        ) : (
          <EmptyState
            title="No reviews in this view"
            to="/pipelines/runs/run-b"
            label="Explore the queued demo"
          >
            Change the filter, or generate the fixed checklist in the second demo run.
          </EmptyState>
        )}
      </Panel>
    </>
  );
}

export function RunPage() {
  const { runId } = useParams();
  const { pathname } = useLocation();
  const { state, dispatch } = usePrototype();
  const [confirmed, setConfirmed] = useState(false);
  const fixture = runFixtures.find((item) => item.id === runId);
  const run = fixture ? state.runs[fixture.id] : undefined;
  if (!fixture || !run) return <NotFound kind="Run" />;
  const isReview = pathname.startsWith("/reviews/");
  const canReview = run.state === "needs_review" && confirmed;
  function act(action: "run" | "revoke" | "accept" | "edit" | "reject", stale = false) {
    if (!fixture || !run) return;
    dispatch({
      type: "pipeline",
      id: fixture.id,
      action,
      expectedRevision: stale ? run.revision - 1 : run.revision,
    });
  }
  return (
    <>
      <Link className="back-link" to={isReview ? "/reviews" : "/pipelines"}>
        ← {isReview ? "Review queue" : "Pipeline runs"}
      </Link>
      <PageHeader
        eyebrow={`Synthetic run / ${fixture.id}`}
        title={isReview ? "Review the draft" : "A transparent path to review."}
        description="Inspect the fixture, its provenance and the boundaries around your decision."
        action={
          <Badge tone={run.state === "needs_review" ? "amber" : "neutral"}>
            {runLabels[run.state]}
          </Badge>
        }
      />
      <div className="two-columns">
        <Panel title="Draft workspace" subtitle="A fixed checklist, not a recommendation.">
          <div className="panel-body">
            <PatientIdentity id={fixture.patientId} />
            <div className="draft-preview">
              <p className="eyebrow">Synthetic output · Revision {run.revision}</p>
              <h3>{run.statement}</h3>
              <p>No diagnosis, treatment advice or hidden model reasoning.</p>
            </div>
            {run.state === "queued" && (
              <button type="button" className="button button-primary" onClick={() => act("run")}>
                Generate fixed demo draft (no AI)
              </button>
            )}
            {run.state === "needs_review" && (
              <>
                <label className="checkbox-label">
                  <input
                    type="checkbox"
                    checked={confirmed}
                    onChange={(event) => setConfirmed(event.target.checked)}
                  />
                  I understand this records only a simulated review and never updates a chart.
                </label>
                <div className="action-row">
                  <button
                    className="button button-primary"
                    type="button"
                    disabled={!canReview}
                    onClick={() => act("accept")}
                  >
                    Accept demo draft
                  </button>
                  <button
                    className="button button-secondary"
                    type="button"
                    disabled={!canReview}
                    onClick={() => act("edit")}
                  >
                    Mark checked & accept
                  </button>
                  <button
                    className="button button-danger"
                    type="button"
                    disabled={!canReview}
                    onClick={() => act("reject")}
                  >
                    Reject demo draft
                  </button>
                </div>
              </>
            )}
            {run.state === "reviewed" && (
              <div className="decision-summary">
                <Badge tone="teal">Local decision: {run.decision}</Badge>
                <p>
                  This decision is terminal in the demonstration. Reset the prototype in Settings to
                  start again.
                </p>
              </div>
            )}
            {run.state === "invalidated" && (
              <Notice title="Review unavailable">
                The simulated authority was revoked. No further review or generation is allowed for
                this run.
              </Notice>
            )}
          </div>
        </Panel>
        <Panel
          title="Provenance & evidence"
          subtitle="Minimum useful context, without a copied chart."
        >
          <div className="panel-body">
            <Facts
              items={[
                [
                  "Definition",
                  <Link to="/pipelines/definitions/synthetic-checklist">
                    synthetic-checklist / 1.0.0
                  </Link>,
                ],
                ["Source", "Fixed invented reference · version 1"],
                ["Input hash", "Not computed — frontend fixture"],
                ["Purpose", "Synthetic demonstration"],
                ["Model / prompt", "None / none"],
                ["Validator", "Local state-transition checks only"],
                ["Requesting identity", "Demo practitioner — not authenticated"],
                ["Clinical update", "Blocked; no chart transport"],
              ]}
            />
          </div>
        </Panel>
      </div>
      <Panel title="Run steps" subtitle="No background processes execute these illustrative steps.">
        <div className="flow-steps">
          {["Reference fixture", "Generate checklist", "Review decision", "Chart promotion"].map(
            (step, index) => (
              <div key={step}>
                <span>{index + 1}</span>
                <h3>{step}</h3>
                <p>
                  {index === 3
                    ? "Always blocked"
                    : run.state === "invalidated"
                      ? "Access revoked"
                      : index === 0
                        ? "Fixed input"
                        : index === 1
                          ? run.state === "queued"
                            ? "Queued"
                            : "Fixed output ready"
                          : run.state === "reviewed"
                            ? "Decision recorded locally"
                            : "Awaiting demo action"}
                </p>
              </div>
            ),
          )}
        </div>
      </Panel>
      <details className="simulation-tools">
        <summary>Explore stale review and revocation scenarios</summary>
        <p>These controls demonstrate local conflicts only, not server-side authorization.</p>
        <div className="action-row">
          <button
            type="button"
            className="button button-secondary"
            onClick={() => act("accept", true)}
          >
            Simulate stale review
          </button>
          <button
            type="button"
            className="button button-secondary"
            disabled={run.state === "invalidated"}
            onClick={() => act("revoke")}
          >
            Simulate access revocation
          </button>
        </div>
      </details>
      <Notice title="Clinical promotion: blocked">
        An accepted or edited demo is never sent to EHRFire. Verified clinician action, current
        authority, input versions, resource mapping and validation remain required for a real
        proposal.
      </Notice>
    </>
  );
}
