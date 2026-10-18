import type { HealthResponse } from "@hipercare/api-client";
import { Route, Routes } from "react-router";
import { GovernanceDemo } from "./GovernanceDemo";
import { PipelineDemoPage, SyntheticRunReviewPage } from "./PipelineReview";
import { PrototypeProvider } from "./prototype/PrototypeContext";
import { PrototypeShell } from "./prototype/Shell";
import {
  AppointmentsPage,
  DashboardPage,
  DocumentsPage,
  EncounterPage,
  EncountersPage,
  PatientsPage,
} from "./prototype/WorkspacePages";
import { PatientPage } from "./prototype/PatientPages";
import { PortalPage } from "./prototype/PortalPages";
import {
  DefinitionPage,
  DefinitionsPage,
  PipelinesPage,
  ReviewsPage,
  RunPage,
} from "./prototype/PipelinePages";
import {
  ActivityPage,
  GovernancePage,
  HelpPage,
  InteroperabilityPage,
  OperationsPage,
  OrganizationPage,
  SettingsPage,
  WelcomePage,
} from "./prototype/PlatformPages";
import { NotFound, PageHeader } from "./prototype/ui";

// Retained formatter for the existing API contract consumers. The prototype does
// not request service health or treat fixtures as live service evidence.
export function formatServiceState(health: HealthResponse | undefined, failed: boolean): string {
  if (failed) return "Unavailable";
  if (!health) return "Checking";
  return health.status === "ok" ? "Ready" : "Degraded";
}

export function App() {
  return (
    <PrototypeProvider>
      <Routes>
        {/* Retained, explicitly backend-dependent route; never linked by the prototype. */}
        <Route path="/synthetic-runs/:runId/review" element={<SyntheticRunReviewPage />} />
        <Route element={<PrototypeShell />}>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/welcome" element={<WelcomePage />} />
          <Route path="/patients" element={<PatientsPage />} />
          <Route path="/patients/:patientId" element={<PatientPage />} />
          <Route path="/patients/:patientId/:section" element={<PatientPage />} />
          <Route path="/appointments" element={<AppointmentsPage />} />
          <Route path="/encounters" element={<EncountersPage />} />
          <Route path="/encounters/:encounterId" element={<EncounterPage />} />
          <Route path="/documents" element={<DocumentsPage />} />
          {[
            "/patient-portal",
            "/patient-portal/sharing",
            "/patient-portal/representatives",
            "/patient-portal/contributions",
            "/patient-portal/amendments",
            "/patient-portal/access-history",
          ].map((path) => (
            <Route key={path} path={path} element={<PortalPage />} />
          ))}
          <Route path="/pipelines" element={<PipelinesPage />} />
          <Route path="/pipelines/definitions" element={<DefinitionsPage />} />
          <Route path="/pipelines/definitions/:definitionId" element={<DefinitionPage />} />
          <Route path="/pipelines/runs/:runId" element={<RunPage />} />
          <Route path="/reviews" element={<ReviewsPage />} />
          <Route path="/reviews/:runId" element={<RunPage />} />
          {["/organization", "/organization/team", "/organization/locations"].map((path) => (
            <Route key={path} path={path} element={<OrganizationPage />} />
          ))}
          <Route path="/governance" element={<GovernancePage />} />
          <Route path="/governance/emergency" element={<GovernancePage />} />
          <Route path="/activity" element={<ActivityPage />} />
          <Route path="/interoperability" element={<InteroperabilityPage />} />
          <Route path="/operations" element={<OperationsPage />} />
          <Route path="/settings" element={<SettingsPage />} />
          <Route path="/help" element={<HelpPage />} />
          <Route
            path="/demo/governance"
            element={
              <>
                <PageHeader
                  eyebrow="Disconnected simulation"
                  title="Explore access, step by step."
                  description="The original grant lifecycle demonstration, preserved without a backend connection."
                />
                <GovernanceDemo embedded />
              </>
            }
          />
          <Route
            path="/demo/pipeline"
            element={
              <>
                <PageHeader
                  eyebrow="Disconnected simulation"
                  title="Explore the review lifecycle."
                  description="The original no-model draft demonstration, without a backend connection."
                />
                <PipelineDemoPage embedded />
              </>
            }
          />
          <Route path="*" element={<NotFound />} />
        </Route>
      </Routes>
    </PrototypeProvider>
  );
}
