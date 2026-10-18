import { Link, useParams } from "react-router";
import { encounters, findPatient, type Patient } from "./data";
import { patientTabs } from "./navigation";
import { usePrototype } from "./PrototypeContext";
import { DocumentsPage } from "./WorkspacePages";
import {
  Badge,
  ButtonLink,
  EmptyState,
  Facts,
  Notice,
  NotFound,
  PageHeader,
  Panel,
  Tabs,
} from "./ui";

const recordSections = {
  observations: {
    title: "Observations",
    resource: "Observation",
    description:
      "Two invented entries to demonstrate observation presentation. Values are not clinical findings.",
    rows: [
      ["Demo observation A", "Sample measurement withheld", "Fixture version 1"],
      ["Demo observation B", "Sample measurement withheld", "Fixture version 1"],
    ],
  },
  conditions: {
    title: "Conditions",
    resource: "Condition",
    description: "An illustrative list layout, not a diagnosis or clinical problem list.",
    rows: [["Demonstration condition entry", "No clinical assertion", "Fixture version 1"]],
  },
  allergies: {
    title: "Allergies & intolerances",
    resource: "AllergyIntolerance",
    description:
      "Allergy status is unknown in this prototype. An empty or invented list must never imply no known allergies.",
    rows: [["Allergy status", "Not assessed — synthetic preview", "No clinical assertion"]],
  },
  procedures: {
    title: "Procedures",
    resource: "Procedure",
    description:
      "Procedure documentation layout only. No procedure is ordered or asserted as performed.",
    rows: [["Demonstration procedure entry", "Not a clinical procedure", "Fixture version 1"]],
  },
} as const;

const expansionSections = {
  diagnostics: {
    title: "Diagnostics",
    resources: ["ServiceRequest", "DiagnosticReport", "Specimen", "ImagingStudy"],
    summary: "A place for requests, results and their evidence.",
    restriction:
      "Ordering, diagnostic interpretation, specimens and image retrieval are not enabled. No diagnostic use case or profile has been selected.",
    steps: ["Request reference", "Specimen reference", "Result provenance", "Clinician review"],
  },
  medications: {
    title: "Medications",
    resources: ["Medication", "MedicationRequest", "MedicationStatement"],
    summary: "A coordinated view of medication records.",
    restriction:
      "Prescribing, medication reconciliation and clinical recommendations are not enabled. This screen does not imply the patient takes no medications.",
    steps: ["Source statement", "Medication reference", "Author and version", "Review history"],
  },
  "care-plans": {
    title: "Care plans",
    resources: ["CarePlan"],
    summary: "Goals, activities and the people involved.",
    restriction:
      "Care plans and treatment recommendations are not enabled. Clinical goals and action rules require an explicitly approved use case.",
    steps: ["Patient goals", "Care team", "Planned activities", "Review checkpoints"],
  },
} as const;

function PatientOverview({ patient }: { patient: Patient }) {
  const visit = encounters.find((item) => item.patientId === patient.id);
  return (
    <>
      <div className="two-columns">
        <Panel title="Record at a glance" subtitle="Invented record · No clinical assessment">
          <div className="panel-body">
            <div className="mini-metrics">
              <Link to={`/patients/${patient.id}/observations`}>
                <strong>02</strong>
                <span>Observation placeholders</span>
              </Link>
              <Link to={`/patients/${patient.id}/documents`}>
                <strong>01</strong>
                <span>Document reference</span>
              </Link>
              <Link to={`/patients/${patient.id}/encounters`}>
                <strong>{visit ? "01" : "00"}</strong>
                <span>Demo encounters</span>
              </Link>
            </div>
            <Facts
              items={[
                ["Age", `${patient.age} years · fictional`],
                ["Care team", patient.team],
                ["Record reference", patient.reference],
                ["Allergy status", "Not assessed in this prototype"],
              ]}
            />
          </div>
        </Panel>
        <Panel
          title="Continue the journey"
          subtitle="Connected screens, not connected clinical services."
        >
          <div className="panel-body">
            <h3>{visit ? visit.title : "Explore this demonstration record"}</h3>
            <p className="muted">
              {visit
                ? `${visit.date} · ${visit.time} · ${visit.room}`
                : "There is no scheduled encounter for this fixed fixture."}
            </p>
            <div className="stacked-links">
              {visit && (
                <ButtonLink to={`/encounters/${visit.id}`}>Open encounter workspace</ButtonLink>
              )}
              <ButtonLink to={`/patients/${patient.id}/history`} secondary>
                View history & provenance
              </ButtonLink>
              {patient.id === "demo-a" && (
                <ButtonLink to="/patient-portal" secondary>
                  See patient perspective
                </ButtonLink>
              )}
            </div>
          </div>
        </Panel>
      </div>
      <Panel
        title="Stewardship & provenance"
        subtitle="The subject, author and custodian have distinct responsibilities."
      >
        <div className="panel-body">
          <Facts
            items={[
              ["Subject", patient.label],
              ["Author / asserting agent", "Demo practitioner · invented identity"],
              ["Custodian", "Demo care organization"],
              ["Steward", "HiPerCare demonstration tenant"],
              ["Source system", "Fixed frontend fixture — not imported"],
              ["Authority", "None. This preview grants no access."],
              ["Record engine target", "EHRFire · backend-only FHIR R5"],
              ["Version", "Synthetic fixture v1"],
            ]}
          />
        </div>
      </Panel>
    </>
  );
}

function PatientHistory({ patient }: { patient: Patient }) {
  const { state } = usePrototype();
  const visit = encounters.find((item) => item.patientId === patient.id);
  const versions = visit ? (state.notes[visit.id] ?? []) : [];
  return (
    <Panel
      title="Version history & provenance"
      subtitle="Illustrative source history, not an authoritative audit trail."
    >
      <ol className="timeline">
        <li>
          <span className="timeline-dot" />
          <div>
            <strong>Synthetic record v1</strong>
            <p>
              Subject: {patient.label} · Source: frontend fixture · Custodian: Demo care
              organization.
            </p>
            <Badge tone="neutral">Immutable fixture</Badge>
          </div>
        </li>
        {versions.map((version) => (
          <li key={version.version}>
            <span className="timeline-dot" />
            <div>
              <strong>
                Demo note v{version.version} · {version.state}
              </strong>
              <p>
                {version.statement} · Author: Demo practitioner · Prior versions are not
                overwritten.
              </p>
            </div>
          </li>
        ))}
      </ol>
      <div className="panel-footnote">
        Legal authority, signatures, backend version hashes and protected audit evidence are not
        provided by this prototype.
      </div>
    </Panel>
  );
}

export function PatientPage() {
  const { patientId, section = "" } = useParams();
  const { state } = usePrototype();
  const patient = findPatient(patientId);
  if (!patient) return <NotFound kind="Patient" />;
  if (!patientTabs.some(([path]) => path === section)) return <NotFound kind="Record section" />;
  const record = recordSections[section as keyof typeof recordSections];
  const expansion = expansionSections[section as keyof typeof expansionSections];
  const visits = encounters.filter((visit) => visit.patientId === patient.id);
  return (
    <>
      <Link className="back-link" to="/patients">
        ← Patient directory
      </Link>
      <PageHeader
        eyebrow={`${patient.reference} / Synthetic patient record`}
        title={patient.label}
        description={`${patient.age} years (fictional) · ${patient.team} · No verified patient identity`}
        action={<Badge tone="teal">Invented record</Badge>}
      />
      <Tabs
        label="Patient record sections"
        items={patientTabs.map(([path, title]) => [
          `/patients/${patient.id}${path ? `/${path}` : ""}`,
          title,
        ])}
      />
      {section === "" && <PatientOverview patient={patient} />}
      {section === "encounters" && (
        <Panel
          title="Encounters & episodes"
          subtitle="Each demonstration visit belongs to an illustrative episode of care."
        >
          {visits.length ? (
            <div className="record-list">
              {visits.map((visit) => (
                <Link key={visit.id} to={`/encounters/${visit.id}`}>
                  <div>
                    <h3>{visit.title}</h3>
                    <p>
                      {visit.date} · {visit.practitioner}
                    </p>
                  </div>
                  <Badge tone="blue">{state.visits[visit.id]}</Badge>
                  <span aria-hidden="true">→</span>
                </Link>
              ))}
            </div>
          ) : (
            <EmptyState title="No demonstration encounter">
              This fixed patient fixture does not have an encounter.
            </EmptyState>
          )}
        </Panel>
      )}
      {record && (
        <Panel title={record.title} subtitle={record.description}>
          <div className="table-wrap">
            <table>
              <caption className="sr-only">{record.resource} presentation fixtures</caption>
              <thead>
                <tr>
                  <th>Entry</th>
                  <th>Value / status</th>
                  <th>Version</th>
                </tr>
              </thead>
              <tbody>
                {record.rows.map(([label, value, version]) => (
                  <tr key={label}>
                    <td>{label}</td>
                    <td>{value}</td>
                    <td>{version}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="panel-footnote">
            {record.resource} · Subject: {patient.label} · Author: Demo practitioner · No clinical
            coding is asserted.
          </div>
        </Panel>
      )}
      {section === "documents" && <DocumentsPage patientId={patient.id} />}
      {section === "history" && <PatientHistory patient={patient} />}
      {expansion && (
        <>
          <Panel title={expansion.title} subtitle={expansion.summary}>
            <div className="panel-body">
              <Badge tone="amber">Deferred capability · layout preview</Badge>
              <div className="flow-steps">
                {expansion.steps.map((step, index) => (
                  <div key={step}>
                    <span>{index + 1}</span>
                    <h3>{step}</h3>
                    <p>Future approved workflow</p>
                  </div>
                ))}
              </div>
              <div className="tag-list">
                {expansion.resources.map((type) => (
                  <code key={type}>{type}</code>
                ))}
              </div>
            </div>
          </Panel>
          <Notice title="Not implemented">{expansion.restriction}</Notice>
        </>
      )}
      {!expansion && (
        <Notice title="A record preview, not a chart">
          All entries are invented. EHRFire would independently enforce identity, access, validation
          and record integrity. This frontend does not read or write a clinical record.
        </Notice>
      )}
    </>
  );
}
