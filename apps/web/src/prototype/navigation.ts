/** Presentation routes, not a capability or authorization registry. */
export const navigation = [
  {
    label: "Workspace",
    items: [
      { label: "Overview", to: "/", icon: "grid" },
      { label: "Patients", to: "/patients", icon: "users" },
      { label: "Appointments", to: "/appointments", icon: "calendar" },
      { label: "Encounters", to: "/encounters", icon: "clipboard" },
      { label: "Documents", to: "/documents", icon: "file" },
    ],
  },
  {
    label: "Review & automation",
    items: [
      { label: "Review queue", to: "/reviews", icon: "check" },
      { label: "Pipelines", to: "/pipelines", icon: "workflow" },
    ],
  },
  {
    label: "People & access",
    items: [
      { label: "Patient perspective", to: "/patient-portal", icon: "heart" },
      { label: "Organization", to: "/organization", icon: "building" },
      { label: "Access governance", to: "/governance", icon: "shield" },
      { label: "Activity", to: "/activity", icon: "clock" },
    ],
  },
  {
    label: "Platform",
    items: [
      { label: "Interoperability", to: "/interoperability", icon: "layers" },
      { label: "Operations", to: "/operations", icon: "pulse" },
      { label: "Settings", to: "/settings", icon: "settings" },
    ],
  },
] as const;

export const patientTabs = [
  ["", "Overview"],
  ["encounters", "Encounters"],
  ["observations", "Observations"],
  ["conditions", "Conditions"],
  ["allergies", "Allergies"],
  ["procedures", "Procedures"],
  ["documents", "Documents"],
  ["diagnostics", "Diagnostics"],
  ["medications", "Medications"],
  ["care-plans", "Care plans"],
  ["history", "History"],
] as const;

export const portalTabs = [
  ["/patient-portal", "My record"],
  ["/patient-portal/sharing", "Sharing & grants"],
  ["/patient-portal/representatives", "Representatives"],
  ["/patient-portal/contributions", "My contributions"],
  ["/patient-portal/amendments", "Amendments"],
  ["/patient-portal/access-history", "Access history"],
] as const;

/** Concrete URLs double as a maintained PLAN-to-screen coverage checklist. */
export const screenCatalog = [
  { path: "/", title: "Overview", plan: "§19 — connected demonstration journey" },
  { path: "/welcome", title: "Welcome", plan: "§11 — identity boundary preview" },
  { path: "/patients", title: "Patients", plan: "M07-T15 — synthetic patient lookup" },
  ...patientTabs.map(([path, title]) => ({
    path: `/patients/demo-a${path ? `/${path}` : ""}`,
    title: `Patient · ${title}`,
    plan:
      path === "diagnostics" || path === "medications" || path === "care-plans"
        ? "§9 / M09-T01–T02 — deferred expansion preview"
        : "§4 / §9 / M07-T15 — synthetic record",
  })),
  { path: "/appointments", title: "Appointments", plan: "§4 / §9 — Appointment" },
  { path: "/encounters", title: "Encounters", plan: "§9 / §19.1 — encounter journey" },
  {
    path: "/encounters/visit-a",
    title: "Encounter workspace",
    plan: "M07-T15 / VS-19 — draft, signing and amendment preview",
  },
  { path: "/documents", title: "Documents", plan: "§9 — DocumentReference, no uploads" },
  ...portalTabs.map(([path, title]) => ({
    path,
    title: `Patient perspective · ${title}`,
    plan: "§11.3–11.11 / M07-T16 — patient governance",
  })),
  { path: "/pipelines", title: "Pipeline runs", plan: "M08-T02 / T05 — run lifecycle" },
  {
    path: "/pipelines/definitions",
    title: "Pipeline definitions",
    plan: "M08-T02 — version and safety profile",
  },
  {
    path: "/pipelines/definitions/synthetic-checklist",
    title: "Definition detail",
    plan: "M08-T06 — fixed no-model plugin",
  },
  {
    path: "/pipelines/runs/run-a",
    title: "Run detail",
    plan: "M08-T03 / T04 / T09 — steps and provenance",
  },
  { path: "/reviews", title: "Review queue", plan: "M08-T07 — review journey" },
  {
    path: "/reviews/run-a",
    title: "Review draft",
    plan: "M08-T07 / T08 — review with blocked promotion",
  },
  {
    path: "/organization",
    title: "Organization",
    plan: "§9 / §11.5 — Organization and care relationships",
  },
  {
    path: "/organization/team",
    title: "Team & roles",
    plan: "§9 / §11.5 — Practitioner and PractitionerRole",
  },
  { path: "/organization/locations", title: "Locations", plan: "§9 — Location" },
  { path: "/governance", title: "Access governance", plan: "§11.4–11.8 — policy and authority" },
  {
    path: "/governance/emergency",
    title: "Emergency access",
    plan: "§11.10 / M07-T11 — unavailable, no override",
  },
  {
    path: "/activity",
    title: "Activity & provenance",
    plan: "§11.11 — illustrative history, not audit",
  },
  {
    path: "/interoperability",
    title: "Interoperability",
    plan: "§8–10 — resource/profile and API preview",
  },
  { path: "/operations", title: "Operations", plan: "M09-T06–T09 — synthetic jobs and readiness" },
  { path: "/settings", title: "Workspace settings", plan: "§13 — local presentation preferences" },
  { path: "/help", title: "Prototype guide", plan: "§19 — screen coverage and boundaries" },
  {
    path: "/demo/governance",
    title: "Access simulation",
    plan: "M07-T15 — retained standalone simulation",
  },
  {
    path: "/demo/pipeline",
    title: "Pipeline simulation",
    plan: "M08-T06–T08 — retained standalone simulation",
  },
];
