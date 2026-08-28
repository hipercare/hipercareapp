# HiPerCare Agent Guide and Decision Record

This file applies to the entire repository. Treat it as a living operational
record: update it when architecture, security boundaries, supported versions,
developer workflows, or important implementation decisions change.

## Project Status

HiPerCare is a clinical workflow and clinician decision-support platform. The
repository implements a secure architecture foundation and records the first
pilot direction; it does not yet enable a clinical workflow or model-backed
feature.

- `apps/web`: React 19, TypeScript, and Vite same-origin web foundation.
- `apps/mobile`: Expo/React Native foundation with offline PHI disabled.
- `services/core-api`: Django 6/DRF modular monolith, adaptive capability
  policy, Native/Connected clinical repository boundary, and authoritative
  Celery job lifecycle.
- `services/ai-service`: private FastAPI boundary around pinned HiperHealth.
  Stage execution, model calls, and use cases are disabled by default.
- `services/n8n`: private external-integration policy and inactive workflow
  exports.
- `packages`: API client, contracts, design tokens, terminology boundary, and
  synthetic fixtures.
- `infra`: Sugar-selected Compose environments and container builds.
- `docs`: decisions, threat models, data flows, safety records, and runbooks.

`PLAN.md` remains the source blueprint. ADR 0007 records the accepted first
pilot direction; the production, clinical, privacy, hosting, and third-party
gates that remain open are recorded in
`docs/clinical-safety/open-decisions.md`. Do not treat direction as activation
approval or silently invent missing reviewer decisions.

## Canonical Naming

Use the following forms consistently:

| Context | Value |
| --- | --- |
| Product and prose | `HiPerCare` |
| Repository, paths, images, databases, URLs, and Compose projects | `hipercare` |
| Environment-variable namespace | `HIPERCARE` |

Do not introduce names or namespaces from the predecessor project.

HiPerCare is the proprietary application/service. HiperHealth is the separate
open-source Python library used only within the private AI service. Never call
the product, web app, API, repository, or deployment "HiperHealth."

## Architecture

Until superseded by an accepted architecture decision, preserve these
implemented boundaries:

| Concern | Authoritative component |
| --- | --- |
| Professional web experience | React, TypeScript, and Vite |
| Mobile experience | React Native with Expo |
| Clinical record | Exactly one selected repository: native Django or external EHR |
| HiPerCare product state | Django/DRF and PostgreSQL |
| Deployment profile and capability policy | Django/DRF |
| HiperHealth execution and AI validation | Private Python/FastAPI service |
| Application asynchronous execution | PostgreSQL `AsyncJob`; Celery workers over private RabbitMQ delivery |
| External integrations | Durable core integration jobs/outbox; n8n executes approved workflows |
| Documents and images | Encrypted private object storage |
| Authentication | Standards-based OpenID Connect provider |
| Public API shape | Versioned OpenAPI contracts generated from the core API |
| Health interoperability | FHIR R4 and SMART profiles at external boundaries |

Start with a modular Django monolith. Do not split domains into services without
a demonstrated scaling, security, or release boundary. The private AI service
is the planned early exception because its dependencies, model lifecycle, and
isolation needs differ from the core API.

Keep ownership boundaries explicit:

- Web and mobile clients own presentation and safe local interaction state, not
  authorization decisions or clinical truth.
- Django owns tenant isolation, authorization, validation, consent, audit,
  transactions, deployment context, stable APIs, and native clinical data only
  when Native mode is selected.
- The selected clinical repository adapter owns mapping and version/conflict
  checks. Connected mode must not create a competing shadow chart.
- The AI service produces versioned, validated, reviewable drafts. It must not
  authenticate users or mutate the authoritative chart directly.
- Celery workers execute approved application-internal jobs. They load work by
  opaque job/tenant/correlation IDs and must not become an authorization
  authority or result store.
- n8n handles approved external integrations and operational workflows. It
  must not execute HiperHealth or internal document/AI pipelines and must not
  be the public API, authorization authority, or system of record.
- PostgreSQL owns transactional and authoritative job/outbox state; RabbitMQ
  provides private Celery delivery only; object storage owns large encrypted
  binaries.

## Non-Negotiable Safety and Security Rules

- Never commit credentials, secret-bearing environment files, identifiable
  patient fixtures, exported production data, or raw clinical documents.
- Use synthetic data for local development, CI, tests, screenshots, and
  examples. Never copy production data into a non-production environment.
- Keep protected health information out of URLs, analytics, crash reports,
  traces, metrics, support tools, and routine logs.
- Enforce authorization, tenant isolation, consent, and object-level access in
  the core API. Frontend visibility and UUIDs are not authorization boundaries.
- The browser and mobile application must not call n8n, model providers,
  PostgreSQL, or object storage directly.
- AI results must use versioned structured schemas and retain review and audit
  provenance. Only an explicit clinician action may accept a draft into an
  authoritative record or initiate a clinical action.
- Do not store or expose hidden model reasoning. Store useful provenance such
  as model and prompt versions, input hashes, evidence references, validators,
  outcomes, and clinician review decisions.
- Use minimum-necessary data for every client, service, workflow, and provider
  call. Identifiable health data may reach a provider only after the operator
  establishes the required privacy, security, retention, and contractual
  controls.
- Keep n8n private. Sign unavoidable webhooks, reject replay, require
  idempotency, restrict egress and nodes, and avoid clinical document payloads
  when a short-lived object reference is sufficient.
- Keep RabbitMQ, Celery workers, Beat, and Flower private. Celery messages may
  contain only opaque job, tenant, and correlation identifiers. Never use a
  Celery result backend as authoritative job state or place clinical content,
  object contents, prompts, results, tokens, or credentials in task messages.
- Active deployments must pin an exact registered country-pack version. The
  current `us/foundation-1` and `bo/foundation-1` packs are identity-only; do
  not invent clinical, consent, retention, terminology, or legal rules in them.
- Do not weaken CSRF, secure-cookie, OIDC/PKCE, workload identity, encryption,
  or audit controls to simplify local development.
- Avoid destructive volume or database operations. Never delete stored data as
  a workaround for an upgrade or migration failure without explicit approval.
- A container is not automatically a license boundary. Apply ADR 0005 before
  adding reciprocal, network-copyleft, source-available, or commercial services.
  Do not modify or link proprietary code into such a service without a new
  license and architecture decision.

## Implementation Expectations

- Inspect the local worktree and `git status` before editing. Preserve unrelated
  user changes and never overwrite them to obtain a clean diff.
- `PLAN.md` is a blueprint, not proof that every phase is implemented. Do not
  claim a component, control, integration, or deployment exists until the
  maintained source and validation demonstrate it.
- Follow the pilot decisions in ADR 0007 for jurisdiction, intended use,
  tenant model, client scope, EHR integration, and provider data. Do not choose
  a cloud region, identity provider, production terms, or clinical content on
  behalf of the accountable reviewers.
- Prefer focused changes in the component that owns the behavior.
- Keep API, event, prompt, interoperability, and structured-output contracts
  versioned, and update their validators and tests together.
- Keep Django views/controllers thin. Enforce data integrity and lifecycle
  invariants in domain services, models, transactions, database constraints,
  authorization policies, and audit records.
- Keep workflow exports canonical, inactive by default, credential-free,
  reviewable, and free of clinical content in logs or metadata.
- Use `pnpm` workspaces for TypeScript and `uv` for Python unless an accepted
  decision changes the toolchain. Generate clients from the versioned OpenAPI
  schema instead of hand-maintaining duplicate request and response types.
- Share contracts and design tokens between web and mobile, not the entire web
  component tree.
- Do not edit ignored planning or prototype artifacts as a substitute for
  changing maintained source.
- Update documentation and this decision record when operational behavior or a
  durable constraint changes.

## Local Development and Validation

Host-side development requires Node.js 24 LTS, pnpm 11.22, Python 3.14, uv,
Docker Engine 27+, Compose 2.32+, and `containers-sugar==1.19.2`.

```bash
scripts/bootstrap-dev.sh
scripts/bootstrap-dev.sh --start
scripts/check.sh
scripts/compose-config.sh
scripts/test-integration.sh
```

The bootstrap copies `env/development.env.example` to the ignored
`env/development.env`. Never commit the generated file. Use Sugar as the normal
operator interface and do not use `down -v` during ordinary development.

Run the smallest relevant checks while iterating and all applicable checks
before declaring work complete. Keep generated OpenAPI and any generated lock files current.
Clinical endpoint changes require explicit object-, property-, and cross-tenant
authorization tests. FHIR changes require conformance tests for the selected
profile.

When Docker or another required runtime is unavailable, state exactly which
runtime verification is blocked. Never report an image build or service health
check that did not run successfully.

## Decision Log

### 2026-08-17 — Repository identity is HiPerCare

- Product prose uses `HiPerCare`; machine-readable identifiers use
  `hipercare`, and project-specific environment variables use `HIPERCARE`.
- Predecessor-project names and operational decision history are not part of
  this repository's identity.
- Rationale: copied scaffolding must not leak the predecessor namespace into
  databases, images, webhooks, environments, documentation, or future APIs.

### 2026-08-17 — The architecture blueprint remains proposed

- `PLAN.md` is the basis for the next implementation phase, centered on a
  Django/DRF modular monolith, React web, Expo mobile, a private AI service,
  PostgreSQL, Redis, object storage, OIDC, and private n8n automation.
- Existing transitional files do not establish a supported architecture or
  local environment. Durable decisions made while scaffolding must be recorded
  here or in an architecture decision record.
- Rationale: separating the repository rebrand from implementation prevents
  inherited predecessor-specific assumptions from being presented as HiPerCare
  decisions and keeps proposed behavior distinct from verified behavior.

Superseded on 2026-08-18 by the foundation implementation below. Product,
jurisdiction, identity-provider, EHR, cloud, and model-data decisions remain
open.

### 2026-08-18 — The architecture foundation is implemented

- The monorepo now contains React/Vite web, Expo mobile, Django/DRF core API,
  private FastAPI AI validation, versioned contracts, private n8n policy,
  Compose/Sugar environments, CI, security documentation, and runbooks.
- The core foundation includes organization membership, a tenant-scoped patient
  key, append-only audit behavior, durable jobs/outbox, and reviewable AI draft
  provenance. Patient and clinical APIs remain absent until authorization,
  intended use, and jurisdictional requirements are approved.
- Runtime baselines are Node.js 24 LTS, Python 3.14, PostgreSQL 18, Redis 8,
  Django 6, React 19, Expo 57, and n8n 2.34.6. Commit package-manager lock files
  as soon as dependency resolution can run in an approved networked environment.
- Rationale: implementing security and lifecycle boundaries before clinical
  features creates a testable baseline without pretending that unresolved
  product and regulatory decisions are engineering defaults.

### 2026-08-18 — Environments use explicit isolated configuration

- Sugar selects development, test, CI, staging, and production Compose layers.
  Only redacted `*.env.example` templates are committed; actual environment
  files are ignored and secrets must be injected by the deployment platform.
- Only the AI service and n8n join the egress network. Core API, PostgreSQL,
  Redis, and object storage remain on internal networks, and browsers enter
  through the same-origin edge.
- PostgreSQL 18 data mounts at `/var/lib/postgresql`, matching the official
  image's version-aware data layout.
- Rationale: environments must not share data or trust, and components without
  an outbound requirement should not receive an external route.

### 2026-08-18 — Native and Connected modes share adaptive capability policy

- An organization has one active clinical repository. Native mode selects
  Django; Connected mode selects an explicitly implemented external adapter.
  Server-computed capabilities combine an active deployment configuration with
  role policy, and absent configuration grants nothing.
- The initial repository contract has a native adapter and a synthetic-FHIR
  test adapter. Unknown adapters and future hospital-native activation fail
  closed. OpenEMR 8.2.0 is the selected first production-adapter target, but no
  production adapter or clinical workflow is implemented.
- Rationale: one adaptive codebase can serve solo, clinic, and hospital contexts
  without either exposing irrelevant complexity or duplicating clinical truth.

### 2026-08-18 — HiperHealth is a pinned private-service dependency

- HiPerCare is proprietary; HiperHealth is the separate BSD-3-Clause library.
  Version 0.7.0 is pinned inside `ai-service`, never n8n. The current service
  validates opaque stage envelopes but exposes no stage-execution endpoint.
- HiperHealth execution and model calls require explicit use-case, stage, and
  pipeline-version allowlists and all clinical draft/review controls.
- Rationale: the boundary keeps Python/native/model risk isolated while
  preventing n8n or library sessions from becoming an EHR or authorization
  authority.

### 2026-08-18 — Third-party services require exact license-boundary review

- Unmodified third-party services may be evaluated over documented network
  protocols without changing HiPerCare's proprietary status, but a container is
  not legal proof of separation. Exact versions, terms, notices, distribution,
  modifications, plugins, customer exposure, and commercial/OEM requirements
  remain subject to the register and legal review in ADR 0005.
- Rationale: reciprocal or service-specific licenses can be operationally useful
  without casually linking them into the private product or assuming isolation
  eliminates their obligations.

### 2026-08-18 — The first pilot is Connected and documentation-only

- The first country packs are Bolivia and the United States, with one
  independently isolated clinic organization per country deployment. The
  clients are web and mobile together, with offline clinical-data storage
  disabled initially.
- The first target system of record is a separately deployed, unmodified
  OpenEMR 8.2.0 service reached through a versioned adapter. Odoo is reserved
  for possible later operational ERP use rather than selected as the pilot
  EHR.
- The bounded intended use assists a licensed clinician with structured history,
  a clinician-authored checklist, missing-information detection, and a
  source-linked draft note for an adult outpatient dyspepsia/suspected-gastritis
  encounter. It does not diagnose, triage, prescribe, determine treatment, or
  write the chart without explicit clinician review.
- Identifiable health data is denied to external model providers by default.
  Exact hosting regions, US BAA, production identity, country legal/privacy
  review, clinical safety approval, and any future provider-PHI approval remain
  release gates.
- Rationale: a narrow Connected workflow validates the adaptive product and AI
  review pipeline without attempting a new EHR or unsafe autonomous care.

### 2026-08-18 — n8n is the selected private orchestrator

- Self-hosted n8n runs only internal, versioned asynchronous workflows using
  HiPerCare-controlled credentials and opaque job envelopes. Django remains the
  job/authorization authority; the private AI service runs HiperHealth and
  retrieves minimum authorized inputs. n8n does not receive full charts or raw
  documents, write the EHR, or make autonomous health decisions.
- Workflows remain inactive and credential-free in source until their exact
  use is approved. Written confirmation of the applicable n8n commercial,
  license, and acceptable-use terms is a production-release gate.
- Rationale: n8n is useful for visible, retryable integration choreography, but
  selecting it does not transfer clinical truth or remove licensing and safety
  obligations.

### 2026-08-18 — Connected integration foundations remain synthetic-only

- Active deployment configuration pins an exact registered country pack. The
  first `us` and `bo` foundation packs contain identity metadata only and
  unknown or unversioned configuration yields no capabilities.
- The `openemr-8-2` adapter boundary stores non-secret HTTPS/service-identity
  metadata, requires exact approved conformance, binds FHIR resources to an
  external organization, and fails on reconciliation or source-version drift.
  Only a network-free synthetic transport exists; live FHIR/SMART connectivity
  remains disabled.
- Django can atomically create an opaque versioned n8n job/outbox event and
  apply already-authenticated lifecycle callbacks through replay-safe receipts
  and locked state transitions. The canonical workflow remains inactive and
  fail-closed, and no callback HTTP endpoint or dispatcher exists.
- Rationale: synthetic vertical slices make tenant, version, reconciliation,
  and lifecycle invariants testable without prematurely connecting an EHR,
  accepting callbacks, or processing clinical data.

### 2026-08-27 — Celery owns internal asynchronous application work

- Celery 5.6.3 and private RabbitMQ 4.3.5 now deliver application-internal
  jobs. PostgreSQL `AsyncJob` remains authoritative, centralized dispatch uses
  a post-commit callback, messages contain identifiers only, and the first
  document job is synthetic/review-gated. Flower and Beat are disabled by
  default; the production broker topology and transactional dispatch gap remain
  release gates recorded in ADR 0009.
- Celery control and event queues are temporary, non-durable, and exclusive.
  Do not enable RabbitMQ's deprecated `transient_nonexcl_queues` feature or
  revert these queues to Celery 5.6's non-exclusive defaults; the durable
  application task queue remains separate and quorum-backed.
- n8n is now restricted to external EHR/partner/import/export and operational
  coordination. This supersedes the application-orchestration part of the
  2026-08-18 n8n decision; n8n remains the selected private external
  integration orchestrator.
- AI draft provenance references `AsyncJob`, and the private HiperHealth
  envelope is Celery-originated v2. AI execution and clinical processing remain
  disabled.
- Rationale: internal computation needs code-reviewed, tenant-bound task
  semantics and authoritative application state, while low-code workflows are
  retained where visible external integration choreography is useful.

## Adding Future Decisions

Append durable decisions using this format:

```markdown
### YYYY-MM-DD — Short decision title

- Decision and operational consequence.
- Rationale: why this approach was chosen and what alternatives were rejected.
```

Record decisions, not transient debugging history. Update or supersede an old
entry explicitly rather than silently contradicting it elsewhere in this file.
