# Confirmed pilot decisions and remaining gates

## Confirmed product direction

The product owner accepted the following direction on 2026-08-18. ADR 0007 is
authoritative where this summary is ambiguous.

1. Build a country-neutral core with explicit first implementations for Bolivia
   and the United States.
2. Start with the bounded adult outpatient dyspepsia/suspected-gastritis
   documentation workflow in `intended-use-dyspepsia-pilot.md`.
3. Use HiPerCare Connected for the first pilot.
4. Target a separately deployed, unmodified OpenEMR 8.2.0 service as the first
   clinical repository. Integrate only through an approved versioned adapter;
   Odoo is not the pilot EHR.
5. Deliver web and mobile together, with offline clinical-data storage disabled
   initially.
6. Start with one clinic organization per country deployment and independent
   data/security boundaries.
7. Do not send identifiable health data to external model providers by default.
   De-identification occurs locally through an approved deterministic process.
8. Use private Celery/RabbitMQ for application-internal execution and
   self-hosted n8n for external integrations, both with HiPerCare-owned
   credentials and opaque job envelopes. Neither is the system of record,
   clinical decision-maker, public API, or HiperHealth runtime.
9. Preserve service isolation and exact third-party license review. Selecting a
   service does not itself approve its production terms.

These decisions approve planning and implementation toward the pilot. They do
not approve production health data, a clinical pilot, an external model call,
or an active n8n clinical workflow.

## Actions still required before clinical activation

The product/deployment owner must:

1. Identify the operating legal entity and participating clinic in each
   country, plus the accountable privacy, security, clinical safety, and
   licensing reviewers.
2. Select the exact infrastructure region for each country. Obtain an
   applicable written BAA before placing US ePHI on a cloud provider; if
   Hetzner will not execute the required terms, choose a provider that will.
3. Select the production identity provider and approve workforce provisioning,
   strong authentication, recovery, termination, and emergency-access policy.
4. Obtain written confirmation from n8n for HiPerCare's self-hosted commercial
   delivery model and document the applicable license and acceptable-use terms.
5. Approve exact OpenEMR image/version, deployment ownership, security
   maintenance, license/notices, supported API profiles, and vendor/support
   responsibility.
6. Complete US and Bolivian legal/privacy review, including data map, purpose
   and consent, retention/deletion, residency/transfers, patient rights,
   incident notification, and vendor agreements.
7. Name a qualified clinical safety owner to approve the intended-use document,
   country-specific checklist, exclusions, hazard analysis, evaluation
   protocol, human factors, rollback criteria, and residual risk.
8. Decide whether any future external model provider may receive identifiable
   health data. If yes, separately obtain the applicable contract/BAA and
   eligible service/retention configuration before changing the default deny.
9. Approve the production asynchronous topology: RabbitMQ support/version,
   three-node failure domains or an accepted alternative, TLS/workload
   credentials, queue/dead-letter/retention limits, monitoring ownership,
   transactional dispatch reconciliation, and worker capacity/isolation.

Before Phase 2 clinical activation, complete the intended-use approval, data
map, privacy impact assessment, threat model, hazard analysis,
terminology/licensing record, retention schedule, and authorization policy.
Before any model-backed Phase 3 pilot, also complete offline evaluation, a
model card, safety case, provider controls, injection/exfiltration tests,
human-factors review, rollout/kill-switch criteria, and monitoring ownership.
