import { useState } from "react";
import { Link, useParams } from "react-router";
import { encounters, filterPatients, findPatient, patients, runFixtures } from "./data";
import { usePrototype } from "./PrototypeContext";
import {
  Badge,
  ButtonLink,
  EmptyState,
  Facts,
  Icon,
  NotFound,
  Notice,
  PageHeader,
  Panel,
} from "./ui";

export function PatientIdentity({ id }: { id: string }) {
  const patient = findPatient(id);
  if (!patient) return null;
  return (
    <Link className="patient-identity" to={`/patients/${patient.id}`}>
      <span className={`avatar avatar-${patient.id.at(-1)}`}>{patient.initials}</span>
      <span>
        <strong>{patient.label}</strong>
        <small>{patient.reference} · Synthetic record</small>
      </span>
    </Link>
  );
}

function Schedule({ compact = false }: { compact?: boolean }) {
  const { state } = usePrototype();
  return (
    <div className="table-wrap">
      <table>
        <caption className="sr-only">Synthetic appointments for 17 October 2026</caption>
        <thead>
          <tr>
            <th>Time</th>
            <th>Patient</th>
            {!compact && <th>Visit details</th>}
            <th>Status</th>
            <th>
              <span className="sr-only">Open encounter</span>
            </th>
          </tr>
        </thead>
        <tbody>
          {encounters.map((visit) => (
            <tr key={visit.id}>
              <td className="time-cell">
                {visit.time}
                <small>30 min</small>
              </td>
              <td>
                <PatientIdentity id={visit.patientId} />
              </td>
              {!compact && (
                <td>
                  {visit.title}
                  <small>
                    {visit.room} · {visit.practitioner}
                  </small>
                </td>
              )}
              <td>
                <Badge
                  tone={
                    state.visits[visit.id] === "In progress"
                      ? "teal"
                      : state.visits[visit.id] === "Completed"
                        ? "neutral"
                        : "blue"
                  }
                >
                  {state.visits[visit.id]}
                </Badge>
              </td>
              <td>
                <Link
                  className="table-action"
                  to={`/encounters/${visit.id}`}
                  aria-label={`Open ${findPatient(visit.patientId)?.label ?? "demo"} encounter`}
                >
                  <Icon name="arrow" size={18} />
                </Link>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export function DashboardPage() {
  const { state } = usePrototype();
  const pending = runFixtures.filter((run) => state.runs[run.id]?.state === "needs_review");
  const completed = Object.values(state.visits).filter((status) => status === "Completed").length;
  return (
    <>
      <PageHeader
        eyebrow="Your workspace, at a glance"
        title="A clearer view of care."
        description="Explore a connected care journey, one thoughtful step at a time."
        action={
          <span className="date-label">
            <Icon name="calendar" size={17} />
            Demo day · 17 Oct 2026
          </span>
        }
      />
      <section className="overview-hero">
        <div>
          <Badge tone="teal">A safe space to explore</Badge>
          <h2>
            Less friction.
            <br />
            More room for care.
          </h2>
          <p>
            From the first encounter to a considered review.
            <br className="desktop-break" /> Take a walk through your connected workspace.
          </p>
          <ButtonLink to="/encounters/visit-a">Explore a demo encounter</ButtonLink>
        </div>
        <div className="journey-art" aria-hidden="true">
          <div className="orbit orbit-one" />
          <div className="orbit orbit-two" />
          <span className="journey-node node-record">
            <Icon name="file" size={24} />
            Record
          </span>
          <span className="journey-node node-review">
            <Icon name="check" size={24} />
            Review
          </span>
          <div className="journey-center">
            <Icon name="heart" size={42} />
            <span>Care, connected.</span>
          </div>
          <span className="journey-node node-access">
            <Icon name="shield" size={24} />
            Access
          </span>
          <span className="journey-caption">ILLUSTRATIVE WORKFLOW · NO LIVE CONNECTIONS</span>
        </div>
      </section>
      <section className="metric-grid" aria-label="Synthetic workspace counts">
        {[
          {
            label: "Demo patients",
            value: patients.length,
            detail: "Invented records to explore",
            icon: "users",
            to: "/patients",
          },
          {
            label: "Today’s appointments",
            value: encounters.length,
            detail: `${completed} completed in this session`,
            icon: "calendar",
            to: "/appointments",
          },
          {
            label: "Awaiting review",
            value: pending.length,
            detail: "Fixed drafts · no AI generated",
            icon: "check",
            to: "/reviews",
          },
          {
            label: "Local interactions",
            value: state.activity.length,
            detail: "In-memory demo activity",
            icon: "pulse",
            to: "/activity",
          },
        ].map((metric) => (
          <Link key={metric.label} className="metric-card" to={metric.to}>
            <div>
              <span>{metric.label}</span>
              <Icon name={metric.icon} />
            </div>
            <strong>{metric.value.toString().padStart(2, "0")}</strong>
            <p>
              {metric.detail}
              <Icon name="arrow" size={15} />
            </p>
          </Link>
        ))}
      </section>
      <div className="dashboard-columns">
        <Panel
          title="Today’s appointments"
          subtitle="Saturday, 17 October · Fixed demonstration day"
          action={
            <Link className="text-link" to="/appointments">
              View schedule <span aria-hidden="true">↗</span>
            </Link>
          }
        >
          <Schedule compact />
        </Panel>
        <Panel
          title="Ready for your review"
          subtitle="A human decision, every time."
          action={<span className="count-chip">{pending.length}</span>}
        >
          {pending.map((run) => (
            <div className="review-card" key={run.id}>
              <div className="review-card-top">
                <span className="soft-icon">
                  <Icon name="workflow" />
                </span>
                <Badge tone="amber">Needs review</Badge>
              </div>
              <h3>{run.title}</h3>
              <p>
                {findPatient(run.patientId)?.label} · {run.created}
              </p>
              <div className="review-provenance">
                <Icon name="shield" size={15} />
                Fixed checklist · no model
              </div>
              <ButtonLink to={`/reviews/${run.id}`} secondary>
                Review synthetic draft
              </ButtonLink>
            </div>
          ))}
          {pending.length === 0 && (
            <EmptyState title="You’re all caught up">
              No synthetic drafts are waiting for review.
            </EmptyState>
          )}
          <div className="panel-footnote">
            <Icon name="lock" size={16} />
            Accepting a demo never changes a chart.
          </div>
        </Panel>
      </div>
      <div className="quick-paths">
        <Link to="/patient-portal">
          <span className="soft-icon">
            <Icon name="heart" />
          </span>
          <div>
            <h3>See the patient perspective</h3>
            <p>Records, sharing and transparency.</p>
          </div>
          <Icon name="arrow" />
        </Link>
        <Link to="/help">
          <span className="soft-icon">
            <Icon name="layers" />
          </span>
          <div>
            <h3>The whole picture</h3>
            <p>Explore every screen mapped to the plan.</p>
          </div>
          <Icon name="arrow" />
        </Link>
      </div>
    </>
  );
}

export function PatientsPage() {
  const [query, setQuery] = useState("");
  const [team, setTeam] = useState("all");
  const filtered = filterPatients(query, team);
  return (
    <>
      <PageHeader
        eyebrow="Clinical workspace"
        title="Patients"
        description="A small, entirely invented population for exploring the record journey."
        action={<Badge tone="teal">6 synthetic records</Badge>}
      />
      <Panel
        title="Patient directory"
        subtitle="Search operates locally; no patient API is called."
      >
        <div className="filter-bar">
          <label className="search-field">
            <Icon name="search" size={18} />
            <span className="sr-only">Search demo patients</span>
            <input
              type="search"
              placeholder="Search demo name or reference…"
              value={query}
              maxLength={80}
              onChange={(event) => setQuery(event.target.value)}
              autoComplete="off"
            />
          </label>
          <label className="select-field">
            Care team
            <select value={team} onChange={(event) => setTeam(event.target.value)}>
              <option value="all">All demo teams</option>
              <option>Demo team North</option>
              <option>Demo team South</option>
            </select>
          </label>
          <span className="filter-count" role="status">
            {filtered.length} records
          </span>
        </div>
        {filtered.length ? (
          <div className="table-wrap">
            <table>
              <caption className="sr-only">Filtered synthetic patient directory</caption>
              <thead>
                <tr>
                  <th>Patient</th>
                  <th>Age (fictional)</th>
                  <th>Care team</th>
                  <th>Last demo visit</th>
                  <th>Fixture status</th>
                  <th>
                    <span className="sr-only">Open</span>
                  </th>
                </tr>
              </thead>
              <tbody>
                {filtered.map((patient) => (
                  <tr key={patient.id}>
                    <td>
                      <PatientIdentity id={patient.id} />
                    </td>
                    <td>{patient.age} years</td>
                    <td>{patient.team}</td>
                    <td>{patient.lastVisit}</td>
                    <td>
                      <Badge
                        tone={
                          patient.status === "In progress"
                            ? "teal"
                            : patient.status === "Review needed"
                              ? "amber"
                              : "neutral"
                        }
                      >
                        {patient.status}
                      </Badge>
                    </td>
                    <td>
                      <Link to={`/patients/${patient.id}`} className="text-link">
                        Open <span aria-hidden="true">→</span>
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <EmptyState title="No matching demo patients">
            Try a demo name, SYN reference, or a different care team.
            <button
              className="button button-secondary"
              type="button"
              onClick={() => {
                setQuery("");
                setTeam("all");
              }}
            >
              Clear filters
            </button>
          </EmptyState>
        )}
      </Panel>
      <Notice>
        Do not enter real patient details. Patient creation, identity proofing and live record
        access are not available.
      </Notice>
    </>
  );
}

export function AppointmentsPage() {
  return (
    <>
      <PageHeader
        eyebrow="Clinical workspace"
        title="Appointments"
        description="A demonstration day, with a clear path into each encounter."
        action={<Badge tone="blue">Fixed schedule</Badge>}
      />
      <div className="schedule-strip">
        <div>
          <p className="eyebrow">October 2026</p>
          <h2>Saturday, 17 October</h2>
        </div>
        <div className="week-strip" aria-label="Illustrative week, not an interactive calendar">
          {["Mon 12", "Tue 13", "Wed 14", "Thu 15", "Fri 16", "Sat 17", "Sun 18"].map((day) => (
            <span key={day} className={day === "Sat 17" ? "selected" : ""}>
              {day.split(" ")[0]}
              <strong>{day.split(" ")[1]}</strong>
            </span>
          ))}
        </div>
      </div>
      <Panel
        title="Demo schedule"
        subtitle="4 appointments · No booking, reminders or notifications are sent."
      >
        <Schedule />
      </Panel>
      <Notice title="Scheduling preview">
        The dates and times are fixed fixtures, not current availability. Open an encounter to
        simulate check-in and completion without contacting a backend.
      </Notice>
    </>
  );
}

export function EncountersPage() {
  return (
    <>
      <PageHeader
        eyebrow="Clinical workspace"
        title="Encounters"
        description="Explore the path from a draft record to a reviewable, versioned history."
      />
      <Panel
        title="Demonstration encounters"
        subtitle="Local status changes are reflected in the dashboard and schedule."
      >
        <Schedule />
      </Panel>
      <Notice>
        Clinical signing and authoritative record changes are not enabled. The encounter workspace
        only creates local demonstration versions.
      </Notice>
    </>
  );
}

export function EncounterPage() {
  const { encounterId } = useParams();
  const { state, dispatch } = usePrototype();
  const visit = encounters.find((item) => item.id === encounterId);
  if (!visit) return <NotFound kind="Encounter" />;
  const versions = state.notes[visit.id] ?? [];
  const note = versions.at(-1);
  const stage = state.visits[visit.id];
  const patient = findPatient(visit.patientId);
  return (
    <>
      <PageHeader
        eyebrow="Encounter workspace"
        title={visit.title}
        description={`${patient?.label} · ${visit.date} · ${visit.time} · ${visit.room}`}
        action={
          <ButtonLink to={`/patients/${visit.patientId}`} secondary>
            Open patient record
          </ButtonLink>
        }
      />
      <div className="encounter-progress">
        {["Scheduled", "In progress", "Completed"].map((step, index) => (
          <div key={step} className={stage === step ? "current" : ""}>
            <span>{index + 1}</span>
            <strong>{step}</strong>
            {stage === step && <Badge tone="teal">Current demo state</Badge>}
          </div>
        ))}
      </div>
      <div className="two-columns">
        <Panel title="Visit workspace" subtitle="Fixed, non-clinical checklist only.">
          <div className="panel-body">
            <PatientIdentity id={visit.patientId} />
            <Facts
              items={[
                ["Practitioner", visit.practitioner],
                ["Episode of care", "Demonstration episode · no clinical scope"],
                ["Purpose", "Prototype walkthrough"],
                ["Status", stage],
              ]}
            />
            <div className="action-row">
              <button
                className="button button-primary"
                type="button"
                disabled={stage !== "Scheduled"}
                onClick={() => dispatch({ type: "visit", id: visit.id, stage: "In progress" })}
              >
                Simulate check-in
              </button>
              <button
                className="button button-secondary"
                type="button"
                disabled={stage !== "In progress"}
                onClick={() => dispatch({ type: "visit", id: visit.id, stage: "Completed" })}
              >
                Complete demo visit
              </button>
            </div>
          </div>
        </Panel>
        <Panel
          title="Documentation preview"
          subtitle="New versions are appended; previous versions remain visible."
        >
          <div className="panel-body">
            <Badge tone={note?.state === "Draft" ? "amber" : "teal"}>
              {note?.state} · v{note?.version}
            </Badge>
            <h3>Demonstration checklist</h3>
            <p className="note-text">
              {note?.statement === "demo_checked"
                ? "The invented checklist has been checked."
                : "The invented checklist has not been checked."}
            </p>
            <p className="muted">No medical narrative, diagnosis or recommendation is generated.</p>
            <div className="action-row">
              <button
                className="button button-secondary"
                type="button"
                disabled={note?.state !== "Draft" || note.statement === "demo_checked"}
                onClick={() =>
                  dispatch({
                    type: "note",
                    id: visit.id,
                    command: "check",
                    expectedVersion: note?.version ?? 0,
                  })
                }
              >
                Check fixed item
              </button>
              <button
                className="button button-primary"
                type="button"
                disabled={note?.state !== "Draft"}
                onClick={() =>
                  dispatch({
                    type: "note",
                    id: visit.id,
                    command: "finalize",
                    expectedVersion: note?.version ?? 0,
                  })
                }
              >
                Simulate finalization
              </button>
              <button
                className="button button-secondary"
                type="button"
                disabled={note?.state !== "Simulated final"}
                onClick={() =>
                  dispatch({
                    type: "note",
                    id: visit.id,
                    command: "amend",
                    expectedVersion: note?.version ?? 0,
                  })
                }
              >
                Create amendment preview
              </button>
            </div>
          </div>
        </Panel>
      </div>
      <Panel
        title="Local version history"
        subtitle="This is neither a signature record nor a protected audit log."
      >
        <ol className="timeline">
          {versions.map((version) => (
            <li key={version.version}>
              <span className="timeline-dot" />
              <div>
                <strong>
                  Version {version.version} · {version.state}
                </strong>
                <p>{version.statement} · Demo practitioner · Synthetic source</p>
              </div>
            </li>
          ))}
        </ol>
      </Panel>
      <Notice>
        Simulated finalization has no legal or clinical effect. Approved signing, profile
        validation, server authorization and immutable backend history remain separate release
        gates.
      </Notice>
    </>
  );
}

export function DocumentsPage({ patientId }: { patientId?: string }) {
  const [preview, setPreview] = useState<string | null>(null);
  const records = patientId
    ? patients.filter((patient) => patient.id === patientId)
    : patients.slice(0, 3);
  return (
    <>
      {!patientId && (
        <PageHeader
          eyebrow="Clinical workspace"
          title="Documents"
          description="Reference-only document previews. No files are uploaded, downloaded or opened remotely."
        />
      )}
      <Panel
        title="Synthetic document references"
        subtitle="DocumentReference presentation only; attachments remain disabled."
      >
        <div className="table-wrap">
          <table>
            <caption className="sr-only">Invented document references</caption>
            <thead>
              <tr>
                <th>Document</th>
                <th>Subject</th>
                <th>Source</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {records.map((patient) => (
                <tr key={patient.id}>
                  <td>
                    <span className="inline-icon">
                      <Icon name="file" />
                      Demo summary · {patient.reference}
                    </span>
                    <small>Invented metadata · no binary attachment</small>
                  </td>
                  <td>
                    <Link to={`/patients/${patient.id}`}>{patient.label}</Link>
                  </td>
                  <td>Fixed frontend fixture</td>
                  <td>
                    <button
                      className="text-link"
                      type="button"
                      onClick={() => setPreview(patient.id)}
                    >
                      Preview metadata
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {preview && (
          <section
            className="document-preview"
            aria-label="Selected document metadata"
            aria-live="polite"
          >
            <div className="section-title">
              <h3>Demo summary · {findPatient(preview)?.reference}</h3>
              <button
                type="button"
                className="icon-button"
                aria-label="Close metadata preview"
                onClick={() => setPreview(null)}
              >
                <Icon name="close" />
              </button>
            </div>
            <Facts
              items={[
                ["Subject", findPatient(preview)?.label],
                ["Author", "Demo practitioner"],
                ["Custodian", "Demo care organization"],
                ["Version", "Fixture version 1"],
                ["File contents", "Unavailable — no attachment exists"],
              ]}
            />
          </section>
        )}
      </Panel>
    </>
  );
}
