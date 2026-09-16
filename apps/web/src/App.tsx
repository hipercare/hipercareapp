import { getHealth, type HealthResponse } from "@hipercare/api-client";
import { useQuery } from "@tanstack/react-query";
import { Navigate, Route, Routes } from "react-router";
import { GovernanceDemo } from "./GovernanceDemo";
import { PipelineDemoPage, SyntheticRunReviewPage } from "./PipelineReview";

export function formatServiceState(health: HealthResponse | undefined, failed: boolean): string {
  if (failed) return "Unavailable";
  if (!health) return "Checking";
  return health.status === "ok" ? "Ready" : "Degraded";
}

function FoundationPage() {
  const health = useQuery({ queryKey: ["health"], queryFn: getHealth });
  const serviceState = formatServiceState(health.data, health.isError);

  return (
    <main>
      <header className="site-header">
        <a className="brand" href="/" aria-label="HiPerCare home">
          <span className="brand-mark" aria-hidden="true">
            H+
          </span>
          <span>HiPerCare</span>
        </a>
        <span className="environment">Foundation</span>
      </header>

      <section className="hero" aria-labelledby="hero-title">
        <p className="eyebrow">Clinician decision support</p>
        <h1 id="hero-title">A secure foundation for reviewable clinical workflows.</h1>
        <p className="lede">
          This environment contains platform scaffolding only. Clinical and AI workflows remain
          disabled until intended use, authorization, and safety evidence are approved.
        </p>
      </section>

      <section className="status-card" aria-labelledby="platform-status">
        <div>
          <p className="eyebrow">Core API</p>
          <h2 id="platform-status">Platform status</h2>
        </div>
        <output className={`status status-${serviceState.toLowerCase()}`}>{serviceState}</output>
      </section>

      <section className="principles" aria-label="Safety principles">
        <article>
          <h2>Minimum necessary</h2>
          <p>Clients and workers receive only task-scoped data.</p>
        </article>
        <article>
          <h2>Human reviewed</h2>
          <p>AI output is always a draft until a clinician acts.</p>
        </article>
        <article>
          <h2>Auditable</h2>
          <p>Access and decisions retain useful, non-sensitive provenance.</p>
        </article>
      </section>
      <p>
        <a href="/demo/pipeline">Explore the synthetic no-model review simulation</a>
      </p>
      <p>
        <a href="/demo/governance">Explore the synthetic access-governance simulation</a> — no
        clinical features are activated.
      </p>
    </main>
  );
}

export function App() {
  return (
    <Routes>
      <Route path="/" element={<FoundationPage />} />
      <Route path="/demo/pipeline" element={<PipelineDemoPage />} />
      <Route path="/synthetic-runs/:runId/review" element={<SyntheticRunReviewPage />} />
      <Route path="/demo/governance" element={<GovernanceDemo />} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
