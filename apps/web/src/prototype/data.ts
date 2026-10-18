// Invented presentation fixtures. These are deliberately not API/FHIR DTOs.
export const patients = [
  {
    id: "demo-a",
    label: "Demo Patient A",
    initials: "DA",
    age: "42",
    reference: "SYN-001",
    team: "Demo team North",
    lastVisit: "17 Oct 2026",
    status: "In progress",
  },
  {
    id: "demo-b",
    label: "Demo Patient B",
    initials: "DB",
    age: "35",
    reference: "SYN-002",
    team: "Demo team South",
    lastVisit: "17 Oct 2026",
    status: "Scheduled",
  },
  {
    id: "demo-c",
    label: "Demo Patient C",
    initials: "DC",
    age: "58",
    reference: "SYN-003",
    team: "Demo team North",
    lastVisit: "16 Oct 2026",
    status: "Review needed",
  },
  {
    id: "demo-d",
    label: "Demo Patient D",
    initials: "DD",
    age: "29",
    reference: "SYN-004",
    team: "Demo team South",
    lastVisit: "15 Oct 2026",
    status: "Scheduled",
  },
  {
    id: "demo-e",
    label: "Demo Patient E",
    initials: "DE",
    age: "64",
    reference: "SYN-005",
    team: "Demo team North",
    lastVisit: "14 Oct 2026",
    status: "Completed",
  },
  {
    id: "demo-f",
    label: "Demo Patient F",
    initials: "DF",
    age: "47",
    reference: "SYN-006",
    team: "Demo team South",
    lastVisit: "13 Oct 2026",
    status: "Completed",
  },
] as const;
export type Patient = (typeof patients)[number];
export const encounters = [
  {
    id: "visit-a",
    patientId: "demo-a",
    time: "09:00",
    date: "17 Oct 2026",
    title: "Demonstration visit",
    room: "Room 01",
    practitioner: "Demo practitioner North",
  },
  {
    id: "visit-b",
    patientId: "demo-b",
    time: "10:00",
    date: "17 Oct 2026",
    title: "Record review",
    room: "Room 02",
    practitioner: "Demo practitioner South",
  },
  {
    id: "visit-c",
    patientId: "demo-c",
    time: "11:30",
    date: "17 Oct 2026",
    title: "Follow-up preview",
    room: "Room 01",
    practitioner: "Demo practitioner North",
  },
  {
    id: "visit-d",
    patientId: "demo-d",
    time: "14:00",
    date: "17 Oct 2026",
    title: "Demonstration visit",
    room: "Room 02",
    practitioner: "Demo practitioner South",
  },
] as const;

export const runFixtures = [
  {
    id: "run-a",
    patientId: "demo-a",
    title: "Record completeness checklist",
    created: "09:12",
    status: "needs_review",
  },
  {
    id: "run-b",
    patientId: "demo-c",
    title: "Record completeness checklist",
    created: "08:45",
    status: "queued",
  },
] as const;

export const resourceGroups = [
  {
    label: "Foundation",
    scope: "Synthetic source only; no live chart connection",
    types: [
      "Patient",
      "RelatedPerson",
      "Practitioner",
      "PractitionerRole",
      "Organization",
      "Location",
    ],
  },
  {
    label: "Clinical record",
    scope: "Presentation fixtures; clinical workflows disabled",
    types: [
      "Appointment",
      "Encounter",
      "EpisodeOfCare",
      "Observation",
      "Condition",
      "AllergyIntolerance",
      "Procedure",
      "DocumentReference",
    ],
  },
  {
    label: "Diagnostics",
    scope: "Deferred — use case and profiles not selected",
    types: ["ServiceRequest", "DiagnosticReport", "Specimen", "ImagingStudy"],
  },
  {
    label: "Medication & care",
    scope: "Deferred — no prescribing, ordering or treatment",
    types: ["Medication", "MedicationRequest", "MedicationStatement", "CarePlan"],
  },
  {
    label: "Governance & exchange",
    scope: "Preview only; not a FHIR conformance statement",
    types: [
      "Consent",
      "Provenance",
      "AuditEvent",
      "CapabilityStatement",
      "OperationOutcome",
      "Bundle",
    ],
  },
] as const;

export function findPatient(id: string | undefined) {
  return patients.find((patient) => patient.id === id);
}

export function filterPatients(query: string, team: string) {
  const term = query.trim().toLowerCase();
  return patients.filter(
    (patient) =>
      (team === "all" || patient.team === team) &&
      `${patient.label} ${patient.reference} ${patient.team}`.toLowerCase().includes(term),
  );
}
