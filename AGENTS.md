# HiPerCare Agent Guide and Decision Record

This file applies to the entire repository. Treat it as a living operational
record: update it when architecture, security boundaries, supported versions,
developer workflows, or important implementation decisions change.

## Agent Skills

Task-specific how-to procedures live in `.agents/skills/`. Load the relevant
skill before starting work on that task type:

| Task                               | Skill                                                                      |
| ---------------------------------- | -------------------------------------------------------------------------- |
| Any code change                    | [minimal-change](.agents/skills/minimal-change/SKILL.md)                   |
| Planning a feature                 | [implementation-planning](.agents/skills/implementation-planning/SKILL.md) |
| Reviewing a PR or diff             | [pr-review](.agents/skills/pr-review/SKILL.md)                             |
| Writing or reviewing tests         | [testing-standards](.agents/skills/testing-standards/SKILL.md)             |
| Fixing a bug                       | [fix-issue](.agents/skills/fix-issue/SKILL.md)                             |
| Deciding where code belongs        | [architecture](.agents/skills/architecture/SKILL.md)                       |
| Adding or changing a Django model  | [schema-migration](.agents/skills/schema-migration/SKILL.md)               |
| Adding or changing an API endpoint | [api-contract](.agents/skills/api-contract/SKILL.md)                       |
| Preparing a commit or PR           | [open-pr](.agents/skills/open-pr/SKILL.md)                                 |
| Creating or updating skills        | [agent-authoring](.agents/skills/agent-authoring/SKILL.md)                 |

Agent working files: `.agents/PLAN.md` (planning scratchpad) and `.agents/REVIEW.md` (review scratchpad).

## Project Status

HiPerCare is a clinical workflow and clinician decision-support platform. The
accepted target is the extraction-ready, backend-only FHIR R5 platform EHRFire
and a separate private Pipeline backend, both Django/DRF compositions of isolated
packages. Frontends are separate deployments. M01 source paths and Compose
configuration are migrated; exact dependency/container acceptance is still open.
No clinical workflow or model-backed feature is enabled.

M06 adds bounded synthetic API contracts and isolated clients. Bundles are
disabled by default; workload snapshots have no selected authenticator. See
`docs/validation/m06-api-contracts.md` for source versus acceptance limits.

M07 adds opt-in synthetic read governance and a disconnected React simulation.
Normal compositions still deny chart access; no real identity/Consent workflow
is selected. See `docs/validation/m07-access-governance.md`.

M08 adds default-disabled no-model runs/reviews, durable job delivery/recovery,
reference-only snapshot adapters and separate synthetic review UI. Accepted demo
reviews create blocked intents, never chart changes. See
`docs/validation/m08-synthetic-pipelines.md`; no clinical/model activation follows.

M09 adds generic request/session controls, tenant job admission, private aggregate
operations and offline synthetic evidence tools. No production identity/TLS,
encrypted restore, approved SLO or clinical expansion is claimed. See
`docs/validation/m09-mvp-hardening.md`; production acceptance remains open.

M10 adds explicit private local extraction profiles, source/wheel inspection and
component release/cutover documentation. M10 did not authorize remote
repository, history export, license change or publication. The monorepo
remains canonical; see `docs/validation/m10-local-extraction.md` for diagnostic
limits.

- `apps/web`: React 19, TypeScript, and Vite same-origin web foundation with a
  disconnected, navigable synthetic prototype at `/`. Its 42 catalog entry points
  cover the plan's record, patient-governance, review and platform journeys;
  presentation fixtures and in-memory transitions are not clinical activation.
  See `docs/validation/frontend-navigation-prototype.md`. The existing authorized
  `/synthetic-runs/:runId/review` API consumer remains separate and unlinked.
  Local Vite development/preview proxying is off by default; only the explicit
  shell setting `HIPERCARE_DEV_API_PROXY=1` forwards API requests to the existing
  localhost backend. Standalone API requests receive a local uncached 404.
- `apps/mobile`: Expo/React Native foundation with offline PHI disabled.
- `projects/ehrfire`: Apache-2.0 backend-only core/R5/REST/reference packages.
  The M03 Patient/Observation hybrid projections are diagnostic, uninstalled
  artifacts, not an active chart or conformance claim. M04 adds policy-bound
  evidence/reference/index and leased outbox infrastructure; no transport or
  accepted projection app is enabled. M05 adds five synthetic repository types,
  bounded profile/terminology hooks and native relationship assertions; their
  REST routes and all clinical identity/authority workflows remain disabled.
- The standalone frontend lives in [OpenCareStack EHRFire](https://github.com/opencarestack/ehrfire).
- `projects/ehrfire/packages/client`: Apache-2.0 Django-free snapshot contracts/client.
- `projects/ehrfire/packages/security`: Apache-2.0 generic Django HTTP/session
  controls, independently consumed by both backends; no chart/private imports.
- `packages/ehrfire-client`: independently retained Apache-2.0 browser read/search client.
- `services/ehrfire`: private EHRFire composition, separate chart database.
- `extensions/ehrfire_access`: intended-public, default-denied synthetic access
  facts/read engine and grant lifecycle; release license pending.
- `extensions/hipercare_access_policies`: empty runtime registry plus a separately
  selectable synthetic evaluation pack, never clinical/jurisdiction rules.
- `publication`: validated component inventory and explicit local file allowlists;
  no publishing/mirroring enabled. EHRFire documentation is inventoried separately
  from its nested Python packages; more-specific component ownership takes priority.
- `services/pipeline/api`: proprietary Django 6/DRF composition root, adaptive
  capability policy, audit, authoritative Celery job lifecycle, durable delivery
  intents and synthetic definition/run/step/draft/review records.
- `services/pipeline/worker`: restricted non-HTTP Celery/HiperHealth runtime. No
  clinical task, model call, or use case is enabled.
- `services/n8n`: private external-integration policy and inactive workflow
  exports; it is optional rather than an EMR dependency.
- `packages/pydantic-djmodel`: MIT generic build-time Django model generator,
  initialized from the OSL Incubator project for temporary monorepo development.
  M02 adds graph compilation, static related models, explicit preservation policies,
  create/reconstruct helpers and a CLI; exact-matrix/build acceptance remains open.
- `packages/pipeline-sdk`: private no-I/O versioned synthetic contracts/plugin,
  independently testable with no Django/chart/model dependencies; publication disabled.
- `packages/operations-kit`: private stdlib-only offline source-readiness and
  synthetic recovery-inventory diagnostics, local source rehearsal/copy verification
  and wheel inspection; no deployment/backup/restore/publication execution.
- Other `packages`: API client, contracts, design tokens, terminology boundary,
  and synthetic fixtures.
- `infra`: Sugar-selected Compose environments and container builds.
- `docs`: decisions, threat models, data flows, safety records, and runbooks.

`PLAN.md` remains the source blueprint. ADRs 0012/0013 record the accepted
EHRFire identity, reusable-package/private-composition and two-backend direction,
and latest-compatible dependency policy. They supersede the conflicting parts
of ADRs 0010/0011; clinical, privacy and license safeguards remain in force.
M00 engineering artifacts exist, but clinical/policy/reviewer approvals remain
deferred. Source/service configuration changed in M01, but retained databases
have not been migrated and reproducible installs remain blocked. The
production, clinical, privacy, hosting and third-party gates remain recorded in
`docs/clinical-safety/open-decisions.md`. Do not treat direction as activation
approval or silently invent missing reviewer decisions.

## Current delivery scope

Build a non-production demonstration MVP to recruit physicians/medical
collaborators and investors and discover a concrete client/use case. Use
synthetic data only and label simulated or unimplemented features honestly.
Keep the reusable infrastructure jurisdiction-neutral. The US is the first
intended market; California/New York are future candidates, not selected states,
and nationwide clinical readiness is not established.

Do not require named production reviewers, a clinical workflow or state-specific
policy before generic MVP infrastructure work. Those remain explicit deferred
client/clinical-release gates. Package/API/frontend isolation, database/history,
audit, fail-closed contracts and synthetic tests may proceed now. Do not use MVP
status to weaken tenant/access controls, introduce real patient data, approve
model calls, claim conformance, publish private source or discard retained data.

## Canonical Naming

Use the following forms consistently for the proprietary product:

| Context                                                          | Value       |
| ---------------------------------------------------------------- | ----------- |
| Product and prose                                                | `HiPerCare` |
| Repository, paths, images, databases, URLs, and Compose projects | `hipercare` |
| Environment-variable namespace                                   | `HIPERCARE` |

Do not introduce names or namespaces from the predecessor project.

HiPerCare is the source-available application/service (BUSL-1.1, changing per
version to BSD-3-Clause after two years). HiperHealth is the separate
open-source Python library used only within the restricted AI worker. EHRFire
is the independent open-source-ready clinical-record platform that HiPerCare may
consume. Never call the HiPerCare product, web app, API, repository,
deployment, or EHRFire "HiperHealth."

Use these forms for the independently releasable project:

| Context                                 | Value                                                              |
| --------------------------------------- | ------------------------------------------------------------------ |
| Project and prose                       | `EHRFire`                                                          |
| Repository root and machine identifiers | `ehrfire`                                                          |
| Python imports                          | `ehrfire_api`, `ehrfire_core`, `ehrfire_fhir_r5`, `ehrfire_access` |
| Environment-variable namespace          | `EHRFIRE_`                                                         |

Source imports and configuration now use `ehrfire_*` / `EHRFIRE_` and the tenant
header `X-EHRFIRE-Tenant-ID`. Preserve legacy Django labels `emrfire_tenancy` and
`emrfire_fhir_store`, SQL names, content types and migration keys. Pipeline keeps
its `hipercare` / `hipercare_core` package and migration identities. These are
intentional retained-data identities, not unfinished cosmetic renames.

Separate frontend components may present a configurable tenant/operator name,
logo, theme and domain. EHRFire remains backend-only and must retain engine
identity and administrative security/version provenance. White-label presentation
must not rename code namespaces, obscure administrative version/security
provenance, remove required license and notice
files, imitate the HL7 FHIR flame, or imply HL7 endorsement.

## Architecture

Until superseded by an accepted architecture decision, preserve these target
boundaries. `PLAN.md` and `docs/implementation-status.md` identify which parts
are implemented or still gated:

| Concern                                  | Authoritative component                                                |
| ---------------------------------------- | ---------------------------------------------------------------------- |
| Professional web experience              | React, TypeScript, and Vite                                            |
| Mobile experience                        | React Native with Expo                                                 |
| Clinical record                          | EHRFire backend using versioned FHIR R5 JSONB storage                  |
| HiPerCare product state                  | Private Pipeline Django/DRF backend and its PostgreSQL database        |
| Deployment profile and capability policy | Private composition; EHRFire independently enforces clinical access    |
| FHIR structure                           | Pinned official R5 packages; replaceable Pydantic v2 implementation    |
| HiperHealth execution and AI validation  | Restricted non-HTTP Celery worker                                      |
| Application asynchronous execution       | PostgreSQL `AsyncJob`; Celery workers over private RabbitMQ delivery   |
| External integrations                    | Django/Celery adapters by default; optional approved n8n workflows     |
| Documents and images                     | Encrypted private object storage                                       |
| Authentication                           | Standards-based OpenID Connect provider                                |
| Public API shape                         | Versioned OpenAPI contracts generated from the core API                |
| Health interoperability                  | FHIR R5 5.0.0 first; later versions/adapters only by explicit decision |

The accepted target has two Django backends: EHRFire and Pipeline, each an
internally modular composition with its own database and credentials. Reusable
EHRFire models/domain/REST packages and the minimal public Django project live
under target `projects/ehrfire`; a private `services/ehrfire` project installs
them with approved private business/policy extensions. The standalone public
project is not a third required production service. Pipeline never imports chart
ORM apps or accesses the EHRFire database; use authenticated versioned APIs.

Keep every meaningful reusable piece independently packaged/testable inside the
private monorepo, with dependencies pointing from private consumers to public
contracts. Core authorization/event contracts cannot depend on private packages.
Isolation does not require a new network service per module. Keep the frontend
outside the reusable backend distribution; Django still owns domain invariants,
authorization, validation, audit and REST. No Django import/build/migration may
require frontend assets or a frontend build. Isolate AI through its non-HTTP
worker image, queue, credentials and network policy, not another web framework.

Keep ownership boundaries explicit:

- Web and mobile clients own presentation and safe local interaction state, not
  authorization decisions or clinical truth.
- The open-source-ready EHRFire Django backend owns tenant-bound FHIR R5
  clinical identity, validation, versioning, history, search extraction and
  clinical transactions.
- The private Pipeline Django composition owns HiPerCare product capabilities,
  workflows, AI review state and product contracts without creating a competing
  chart. Private EHRFire extensions may configure approved EHR behavior, but must
  use public repository/transaction interfaces and never bypass clinical policy.
- A future external repository adapter owns explicit version conversion,
  mapping, conflict, and reconciliation behavior. No adapter is selected now.
- The AI worker produces versioned, validated, reviewable drafts. It must not
  authenticate users or mutate the authoritative chart directly.
- Celery workers execute approved application-internal jobs. They load work by
  opaque job/tenant/correlation IDs and must not become an authorization
  authority or result store.
- Optional n8n handles specifically approved external integrations and operational workflows. It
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
- Follow ADRs 0012/0013 and `PLAN.md` for EHRFire, package/composition boundaries
  and two-backend direction; retain non-superseded controls in ADRs 0010/0011. Do not choose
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
- Use `pnpm` workspaces for TypeScript and Poetry inside the activated Conda
  `hipercare` environment for Python dependency management. Do not use `uv`.
  Generate clients from the versioned OpenAPI
  schema instead of hand-maintaining duplicate request and response types.
- Generate Django source and manifests from Pydantic models only during
  development/CI. Runtime model generation and automatic production migration
  execution are prohibited.
- Keep `pydantic-djmodel` generic and free of FHIR, EMR, jurisdiction, and
  proprietary HiPerCare policy. Keep current `projects/ehrfire` and target
  `projects/ehrfire` free of proprietary imports; the dependency flow is from
  private HiPerCare compositions to EHRFire, never back.
- Share contracts and design tokens between web and mobile, not the entire web
  component tree.
- Do not edit ignored planning or prototype artifacts as a substitute for
  changing maintained source.
- Update documentation and this decision record when operational behavior or a
  durable constraint changes.

## Local Development and Validation

**Activate the Conda environment `hipercare` before every local command**
(`conda activate hipercare`; initialize the Conda shell hook first when needed).
Use the Conda environment itself for the interpreter and project dependencies;
never create/select a local project `.venv` or use Conda `base`. ADR 0016 supersedes
ADR 0015's old local target. The 2026-09-19 decision below additionally removes
uv from the local workflow: **do not run or recommend `uv` for dependency
resolution, installation, execution or validation**, including through wrappers.
Use **Poetry inside Conda**, not pip-only project dependency management. The root
`pyproject.toml` is a non-package Poetry composition with editable local packages
in the `workspace` group; `dev` retains Click and `test` adds component test tools.
`poetry.toml` disables virtualenv creation and project `.venv` selection. Before
an install, verify `poetry env info --path` equals the active `CONDA_PREFIX`;
configuration alone is not a fail-closed environment guard. Use explicit
`poetry lock`, review the lock, then `poetry check --lock --strict` before
`poetry install`. Never use `poetry sync` or `poetry install --sync` in the shared
Conda environment: they can remove unrelated packages. Required dependency
conflicts still need review even with ordinary installs. Run Python tools/tests
directly with the active interpreter. Existing `.venv` contents, lockfiles and
historical validation evidence remain untouched. CI,
containers and opt-in standalone/build isolation are separate runtime contexts;
public packages must not depend on the private Conda guard.

Remaining uv-based bootstrap/check scripts, component metadata and older documentation are
legacy artifacts pending migration, not permission to use uv. In particular, do
not run the Python resolution/install paths of `scripts/bootstrap-dev.sh` or the
uv-based checks in `scripts/check.sh` / `scripts/check-local.sh` until migrated.
The root manifest/inventory and Poetry configuration have been migrated; this
does not establish a successful full lock/install or migrate bootstrap scripts,
CI, containers or standalone extraction workflows. See the current Poetry
section in `docs/runbooks/local-development.md` for commands and validation limits.

Do not assume the environment contains resolved project dependencies. Report
missing packages and any diagnostic library-path injection separately from an
installed, accepted environment; do not fall back to uv or another environment.

The user has explicitly deferred Docker execution for the current MVP work
(2026-09-15). Skip container/runtime checks for now and retain their open status;
this is not a waiver of eventual database, isolation, health and restore acceptance.

The current source baseline requires Django 6/Python 3.14, Node.js 24 LTS,
pnpm 11.22, Conda with Poetry 2.4.1, Docker Engine 27+, Compose 2.32+, and
`containers-sugar==1.19.2`. These are current requirements, not a claim that
these are the newest available versions.

Under ADR 0013, evaluate newest compatible releases first using official
release metadata and local compatibility tests. Record actual incompatibility
before choosing the nearest earlier maintained compatible version; unavailable
network/runtime is not an incompatibility finding. Pin exact resolved locks and
image digests; never deploy floating `latest` or weaken tests/security to upgrade.
Prereleases need isolated evaluation and explicit adoption review. Django/Python
major-baseline changes need a later ADR; FHIR/profile/policy/model version gates
remain separate semantic contracts, not automatic dependency upgrades.

```bash
conda activate hipercare
python --version
poetry --version
poetry env info --path
# Resolution and installation are separate explicit actions; review poetry.lock.
poetry lock
# Only after reviewing the lock; failed checks must prevent installation.
test "$CONDA_DEFAULT_ENV" = hipercare &&
  test -z "${VIRTUAL_ENV:-}" &&
  test "$(poetry env info --path)" = "$CONDA_PREFIX" &&
  poetry check --lock --strict &&
  poetry install
# Run focused Python tools/tests directly with this interpreter, without uv.
scripts/bootstrap-dev.sh --prepare-env
# Docker operations remain deferred; these require a later explicit opt-in.
scripts/compose-config.sh
scripts/test-integration.sh --disposable
```

Bootstrap's current default diagnosis still checks legacy uv prerequisites; it
is not the accepted no-uv setup workflow. Dependency setup does not require
Docker. Keep dependency resolution, installation, new-only mode-0600 environment
preparation and service startup separate explicit actions. Only `--prepare-env` copies
`env/development.env.example` to ignored `env/development.env`; existing files are
never overwritten. Never commit the generated file. Startup runs no migrations:
review targets/backups and follow the explicit runbook commands. Use Sugar as the
normal container operator interface; do not use `down -v` during ordinary development.

Run the smallest relevant checks while iterating and all applicable checks
before declaring work complete. Keep generated OpenAPI and any generated lock files current.
Clinical endpoint changes require explicit object-, property-, and cross-tenant
authorization tests. FHIR changes require conformance tests for the selected
profile.

Publication inventory checks exclude installed `node_modules` contents, including
pnpm dependency links, not maintained-source/component-root symlinks or a linked
`node_modules` entry. Extraction remains explicitly allowlisted; installing
dependencies does not authorize including them in public source or publishing.

Prettier owns hand-maintained frontend, JSON and documentation formatting.
Exact-byte generator outputs have individually listed exclusions in
`.prettierignore`; their owning generator checks remain required in
`scripts/check.sh`. Do not broadly ignore JSON/generated directories, reformat
canonical output by hand or add a Node/Prettier dependency to backend generators.
Semantically checked JSON schemas and ordinary synthetic fixtures remain in scope.
The explicitly excluded Observation wire-fidelity fixture retains its intentional
decimal trailing zeros; its lossless projection test remains required.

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

Superseded in part on 2026-09-04 by the R5 open-source EMR and non-HTTP AI
worker decision. The listed source remains historical/reuse material unless
the current architecture section includes it.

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

Superseded as the initial clinical-repository direction on 2026-09-04. The
authorization ideas remain reusable; the new native R5 EMR is first.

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

Superseded on 2026-09-04: the exact library pin remains, but a restricted
Celery worker replaces the private HTTP service.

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

Superseded before clinical activation on 2026-09-04. The clinical scope is a
candidate only and OpenEMR is no longer the selected repository.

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

Superseded in selection scope on 2026-09-04. n8n is now optional and deferred
to a concrete approved external workflow.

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

Superseded as a target architecture on 2026-09-04. The source remains
synthetic transitional material with no compatibility promise.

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

### 2026-09-04 — OpenEMR remains an isolated pilot clinical backend

Superseded later on 2026-09-04 by the R5 open-source EMR decision below.

- OpenEMR remains the selected common open-source EHR and practice-management
  backend for the first physician/ambulatory-clinic Connected pilot. It does
  not replace HiPerCare's Django product core or an institution's approved
  hospital EHR.
- The accepted adapter target remains exact OpenEMR 8.2.0, whose tagged project
  metadata declares GPL-3.0-or-later. It must run as an independently deployed,
  unmodified and replaceable service reached only through documented
  FHIR/SMART/OAuth or OpenEMR HTTP APIs. Do not use direct database access,
  copy or link OpenEMR code into HiPerCare, or add proprietary in-process
  OpenEMR modules.
- OpenEMR 8.3.0 was released after the pilot decision. Production must approve
  a supported digest-pinned 8.2.0 build or accept a new version/adapter ADR and
  repeat conformance, security, dependency, notice, distribution, support, and
  license review.
- This isolation is designed to preserve the proprietary HiPerCare boundary,
  but engineering must not promise zero license impact. Container separation
  is not a legal conclusion, and image conveyance, modifications, plugins,
  packaging, customer access, and material integration changes require renewed
  qualified legal review.
- Rationale: a mature open-source ambulatory EHR avoids rebuilding a clinical
  system of record for the pilot, while an arm's-length interoperability
  boundary avoids making that EHR code part of the proprietary product core.

### 2026-09-04 — Build an R5 open-source EMR with one Django HTTP backend

Superseded in HTTP-deployment and identity scope on 2026-09-14 by ADR 0012.
The R5 source-of-truth, build-time generator and non-HTTP AI controls remain.

- ADR 0010 supersedes the OpenEMR Connected pilot and selects a new
  extraction-ready, Apache-2.0 EMR under `projects/emrfire` as the first native
  clinical repository. FHIR R5 5.0.0 is canonical; no R4 or unreleased-v1
  compatibility is promised.
- The official, integrity-pinned FHIR package is the conformance authority.
  The repository stores lossless immutable resource versions in JSONB and
  generates only selected search and workflow projections.
- `pydantic-djmodel` was initialized from OSL Incubator commit
  `cec272907a07baf66d1341fa91fa9dd8acb9043a` and is developed as a generic,
  MIT, deterministic build-time generator before returning to its original
  repository.
- Django/DRF is the only HTTP backend. The FastAPI service is removed and its
  reusable schemas, validation, and pinned HiperHealth wrapper move to a
  restricted Celery worker with no inbound port.
- Existing tenant, audit, Celery, security, privacy, provenance, and clinician
  review controls remain reusable only after their v2 tests pass. External EHR,
  SMART, mobile clinical, prescribing, and AI-assisted features are deferred or
  gated rather than implied.
- Rationale: a single transactional backend and one generated R5 source of
  truth reduce schema drift and distributed-system complexity while keeping
  both open-source projects independently releasable and permissively consumable.

### 2026-09-04 — The first R5 kernel is experimental, not conformant

- The first maintained slice supports only synthetic `Patient`, `Encounter`,
  and `Observation` validation, selected search indexes, immutable JSON
  versions, append-only access/mutation audit, ETags, and tenant-bound
  reference endpoints. Generated classes do not activate endpoints.
- The official `hl7.fhir.r5.core#5.0.0` metadata is pinned, but its archive
  checksum could not be resolved in the implementation environment. Profiles,
  terminology, official-validator evidence, reference integrity, idempotency,
  outbox, concurrency evidence, and production policy remain open gates.
- The restricted AI worker has no inbound listener and no registered clinical
  task. Removing FastAPI does not authorize HiperHealth or model execution.
- Rationale: checked-in experimental boundaries make the storage and generator
  direction testable without overstating clinical readiness or FHIR
  conformance.

Superseded in part on 2026-09-05 by the replay-aware mutation decision below:
reference checks, create idempotency, deletion tombstones, and transactional
outbox rows now have maintained source, while their runtime/concurrency evidence
and reliable outbox delivery remain open.

### 2026-09-05 — EMRFire is an independent, white-label open-source project

Superseded in identity/backend-only scope on 2026-09-14 by ADR 0012. Required
attribution, independent reuse and non-endorsement safeguards remain.

- The R5 clinical-record project is named `EMRFire` in prose, uses `emrfire`
  for repository/package identifiers, and uses `EMRFIRE_` for environment
  variables. Its temporary monorepo root is `projects/emrfire`.
- EMRFire is independently buildable and releasable under Apache-2.0. HiPerCare
  may consume its published Python interfaces or versioned APIs, but EMRFire
  must never depend on proprietary HiPerCare code, credentials, or services.
- Tenant and operator presentation may replace the visible name, logo, theme,
  and domain. White-labeling does not remove required attribution or
  administrative engine/version/security provenance and does not rename stable
  code and database identifiers.
- The name must not be stylized as though it contains the registered `FHIR`
  mark, use or imitate the HL7 FHIR flame, or imply HL7 endorsement. Formal
  name, package, domain, and trademark clearance remains a public-release gate.
- Rationale: a neutral upstream project can serve HiPerCare and unrelated
  products, can later move to its own repository without architecture surgery,
  and lets adopters present their own clinical-product identity.

### 2026-09-05 — The R5 kernel makes mutations durable and replay-aware

- EMRFire create requests require a tenant-scoped idempotency key. Only key and
  canonical-request hashes are stored, and an exact replay returns the original
  immutable first version; reuse for a different request fails closed.
- Updates and logical deletes require the current ETag. Delete appends a
  content-free tombstone and retains prior versions; recursive populated FHIR
  references are limited to present contained resources or supported,
  non-deleted same-tenant resources.
- Each accepted create, update, or delete commits its immutable version,
  current pointer, content-free audit, and payload-free outbox event in the same
  transaction. No publisher exists yet, so reconciliation, concurrency,
  official conformance, and production policy remain release gates.
- Rationale: mutation atomicity, explicit replay behavior, and retained history
  must exist before workflow breadth, while delivery and standards claims must
  not be inferred from a durable outbox row or model-level validation.

### 2026-09-14 — EHRFire is backend-only, reusable and privately composable

- ADR 0012 supersedes the EMRFire naming decision and the single-HTTP-deployment
  portion of ADR 0010. EHRFire is the broader canonical name; target namespaces
  use `ehrfire`/`EHRFIRE_`. Source migration was implemented later in M01 below;
  persisted Django identities remain intentionally stable.
- The latest explicit topology confirmation selects EHRFire and Pipeline as two
  Django backends with separate databases/credentials. Each consists of isolated
  reusable packages; private EHR/business policies live outside public-ready
  packages and use non-bypassable public extension points. Frontends deploy
  separately and are not part of the reusable Django backend.
- All components stay subprojects of the private monorepo until reviewed
  extraction. Existing Apache-2.0/MIT notices remain; no public push is approved.
- ADR 0013 keeps Django 6/Python 3.14 as the baseline while evaluating newest
  compatible dependencies first, recording evidence for fallback pins, and
  requiring reproducible tested versions rather than floating upgrades.
- M00 engineering artifacts and a machine-checkable readiness register exist.
  Clinical scope, jurisdiction/access policy, conformance inputs and named
  reviewer approvals remain open. No clinical/model execution or runtime
  migration is approved by an engineering milestone status.
- Rationale: separate reusable source and private composition boundaries without
  conflating package reuse, network deployment, frontend delivery or publication.

### 2026-09-14 — Deliver a generic non-production MVP before client-specific scope

- The immediate objective is a clearly labeled synthetic-data demonstration for
  physicians/medical collaborators and investors, not production or clinical use.
- Keep the core reusable and jurisdiction-neutral. US-first market intent is
  selected, but no state, nationwide clinical rollout or first-client workflow
  is selected. California/New York remain possible future candidates only.
- Defer named production reviewers and client-specific clinical, jurisdiction,
  conformance-policy and launch approvals. This supersedes treating those open
  M00 approval tasks as prerequisites for generic M01 infrastructure. It does
  not mark the deferred tasks approved or the original full scope complete.
- Existing data, tenant/security, license, clinical/model and publication gates
  remain in force. Generic synthetic engineering and honest simulated product
  flows may proceed without inventing legal rules or clinical functionality.
- Rationale: the MVP should support collaboration and client/use-case discovery
  before committing to production policies that require actual deployment scope.

### 2026-09-14 — M01 isolates source, denies chart access and guards disposable tests

- Backend packages now live under `projects/ehrfire`; the UI is outside Django at
  `apps/ehrfire-web`. Private EHRFire and Pipeline compositions use separate
  PostgreSQL services, non-superuser application owners, credentials and session
  namespaces. The restricted worker has only a private dedicated broker vhost.
- Public core owns versioned authorization DTOs/protocol and repository checks.
  Missing selection denies; invalid selection fails startup; no shipped policy
  grants clinical access. Permits exist only in tests, outside built wheels.
  Unsupported obligations deny. Direct chart imports outside core are CI errors;
  trusted in-process code is not a hostile-plugin or raw-SQL security sandbox.
- Existing Django labels/migrations/SQL names are preserved; an additive optional
  JSON-field validation migration fixes empty-profile/deletion handling. No
  retained-data migration or volume deletion was executed.
- `publication/components.toml` forbids all publication; image workflows only
  build validation artifacts. The new access extension remains private pending
  an exact license decision; existing Apache/MIT attribution is unchanged.
- Integration/restore tests require `--disposable`, generate their own new project,
  reject retained/external storage and never inherit application secrets from the
  operator shell. Ordinary Sugar projects must never be cleaned with volume deletion.
- Pipeline API and restricted-worker suites run in separate processes: Celery
  shared-task registration in the product test app must not contaminate the worker
  registry. The Pipeline OpenAPI session-cookie scheme tracks its new cookie name.
- Exact-matrix locks, independent wheels, frontend suites and Docker/PostgreSQL/
  broker/restore verification remain open; local alternate-version diagnostics
  are not acceptance evidence. See `docs/validation/m01-foundation.md`.
- Rationale: make generic MVP isolation testable without inventing policy approval,
  weakening the default-deny boundary or confusing source delivery with deployment.

### 2026-09-15 — M02 adds a generic build-time graph compiler, not clinical activation

- Use the `hipercare` Conda environment for local commands. Docker verification
  is skipped for now at the user's request; M01 acceptance remains open.
- The generic MIT converter now emits checked-in static models for scalar,
  protected component and ordered child-table mappings. Recursive schemas use
  named relations; recursive value cycles are rejected. Explicit registered
  profiles select tagged JSON preservation rather than silently guessing storage.
- Manifest v3 records versions/policy/provenance and normalized schema/binding
  hashes. The CLI checks stale source/manifests and emits review-only schema-change
  proposals. Unknown provenance is explicit; no retained schema/artifact is
  automatically migrated and no model class is generated at application startup.
- The optional adapter creates/reconstructs new owned graphs transactionally,
  validates source invariants and preserved scalar projections, and rejects stale
  bindings/lossy conversions. It is not an authorization/audit/retention engine or
  update/concurrent-snapshot API. Consumers own graph updates and cleanup; direct
  ORM writes bypass some Pydantic rules and root deletion can orphan components.
- Existing FHIR tables/history and deny-by-default clinical access are unchanged.
  Generated FHIR projections and policy belong to M03 and later milestones, never
  the generic converter. There is no clinical, provider-call or publication approval.
- `docs/validation/m02-generator.md` records diagnostic tests, disposable SQLite
  migration/round-trip evidence and unresolved Hypothesis, declared-matrix and
  independent build acceptance. Alternate local libraries do not change pins.
- Rationale: advance reusable synthetic infrastructure without equating source
  delivery, cached-library diagnostics or skipped Docker work with release readiness.

### 2026-09-15 — M03 preserves bounded R5 content without activating projections

- R5 hybrid policy stays outside the generic converter. Static selected DTOs/models
  and lossless residual JSON preserve validated Patient/Observation input, including
  primitive metadata, order, partial dates and Decimal lexemes. Decimal projection
  text deliberately avoids a guessed precision cap. Existing chart JSON/hash and
  retained Django/table/migration identities are unchanged.
- Reference inventories preserve original values/paths and classification only;
  all targets remain unresolved. No reference becomes a chart FK, network request
  or implied cross-tenant lookup. Choice discriminators have database checks.
- Narrative acceptance is a narrow passive XHTML subset; previews are escaped
  text only. Reject declarations/entities, active elements/attributes and network
  content instead of rendering them or silently rewriting accepted narratives.
- `ProjectionSnapshot` is an uninstalled test envelope. Its tenant/version-bound
  create/read helper is not a clinical authorization or authoritative chart API.
  Neither backend installs the generated app. M04 must integrate projections into
  existing policy, resource-version, audit/outbox and retention transactions.
- Generated artifacts explicitly record unaccepted diagnostic inputs. Strict
  generation requires the reviewed official archive and exact Python FHIR pin;
  strict archive verification requires real bytes. A separately reviewed digest
  is required to update the lock, and content-addressed cache entries are never
  overwritten. Metadata alone cannot establish publisher authenticity.
- The real lock remains unresolved; no official validator or accepted artifact
  run occurred. `docs/validation/m03-r5-hybrid.md` distinguishes synthetic SQLite
  evidence from the outstanding pinned, PostgreSQL, upgrade and conformance work.
- Rationale: test reversible R5 mapping and safe boundaries now without inventing
  official artifacts, weakening clinical access or creating a second chart.

### 2026-09-15 — M04 binds evidence and delivery to the EHR transaction

- The existing default-deny repository now keeps source and target read/vread
  decisions in a transaction-local scope, rechecks freshness and guards common
  direct ORM writes. Consumer imports of storage/scope internals are prohibited.
  This is not isolation from hostile Python/SQL or full Consent-race protection.
- New versions retain versioned stewardship placeholders, internal R5 Provenance,
  resolved-at-write reference evidence and chained hashes; audits have internal
  R5 AuditEvent snapshots and tenant sequences. Unassessed clinical authorship,
  custodian/steward, jurisdiction, authority/Consent, retention/hold and attestation
  are not grants. Native performers/final status do not establish authors/signatures.
- Active same-tenant references prevent target deletion, including legacy sources
  without indexes. Historical resolutions are immutable evidence, never ongoing
  access grants. Search reindexing requires UPDATE policy and an ETag, and is atomic.
- Additive migrations preserve retained labels/data and leave historical evidence
  explicitly unattested. PostgreSQL-only append/pointer/commit-evidence guards and
  a read-only runtime-role checker are maintained, not locally verified. Owners,
  superusers and TRUNCATE remain outside ORM/hash protection; separated runtime
  roles and independently retained checkpoints are still required.
- EHRFire owns a bounded polling outbox command and strict resource-event v1 schema,
  with token-fenced leases, retry/dead letters and local transactional receipts.
  No network transport is selected or Pipeline Celery imported. Delivery is
  at-least-once when integrated; lost acknowledgements cause redelivery and receipts
  are not chart authorization. Operator supervision/identity/alerts remain gates.
- Static-projection integration rejects unavailable/unaccepted artifacts and never
  selects diagnostic mode. Neither backend installs the generated app. Clinical
  policy/Consent, terminology/profile and accepted projection/recovery evidence
  remain open. No clinical/model/production/publication approval follows.
- See `docs/validation/m04-kernel.md` and EHRFire's extraction-local operations
  guide. Use Conda `hipercare`; skip Docker per user request without marking it
  accepted. No retained database migration or data deletion was executed.
- Rationale: deliver testable synthetic transaction/replay infrastructure while
  separating actual source delivery from missing clinical, runtime and policy proof.

### 2026-09-15 — M05 separates structural candidates, repository support and clinical authority

- The synthetic JSON repository now handles RelatedPerson, Practitioner,
  PractitionerRole, Organization and Location alongside the original three types.
  Every repository call retains mandatory authorization, tenant/target checks,
  immutable history and atomic audit/outbox. The new types have no REST exposure;
  six further clinical candidates have offline structural validation only.
- Public versioned profile/terminology contracts stay in the R5 package, with no
  private terminology dependency. Composition settings select exact required
  profiles and an optional provider, never client input. Contained resources must
  satisfy the same per-type requirements. Required terminology is fail-closed;
  transaction-local evidence expires before commit and is never a reusable permit.
  No actual provider, licensed code package or official IG/FHIRPath engine is added.
- Native source/version/path relationships are immutable assertions, not verified
  principals, compartments, consent or grants. No Patient/RelatedPerson/Practitioner
  payload can link itself to a login or confer authority. M07 owns those decisions.
  Read-only operational inspection uses the existing audited read/history boundary.
- The packaged support matrix distinguishes 28 resource/base-profile stages, with
  clinical readiness always false. Resource-change v1 remains unchanged; a separate
  v2 schema covers only the five foundation types, not clinical/Consent events.
  All network delivery remains unselected. Static-projection activation stays gated.
- Migrations 0006–0008 extend type constraints and add relationship evidence plus
  PostgreSQL guards without rewriting legacy payloads, hashes or evidence. No
  retained DB migration or data deletion ran; unsafe downgrade against foundation
  rows/evidence requires a reviewed migration plan, never deletion as a workaround.
- `docs/validation/m05-resource-profiles.md` records alternate-library/SQLite
  diagnostics and open exact-matrix/PostgreSQL/official/conformance gates. Use
  Conda `hipercare` and continue skipping Docker per user request. Clinical signing,
  amendments, identity grants and attachment workflows remain unimplemented/gated.
- Rationale: advance reusable synthetic infrastructure without equating a Python
  FHIR model, native relationship, provider receipt or matrix row with clinical
  correctness, identity proofing or permission to expose a new endpoint.

### 2026-09-16 — M06 isolates bounded API contracts and current-authority snapshots

- Keep canonical `/fhir/R5` and non-redirecting slash aliases. Response-only server
  metadata never rewrites retained source/hash; stale ETags use 412. Clinical
  search values go in POST form bodies, never query URLs. Bounded context-bound
  cursors reauthorize every page; they are not standard full FHIR paging or
  snapshot isolation. Sanitize HTTP errors/logs and disable response caching.
- The bounded batch/transaction experiment is disabled by default. Every entry
  uses the ordinary repository; atomic groups recheck all decisions before
  commit and roll back on failure. Create URNs/receipts do not provide overall
  Bundle idempotency, conditional/cyclic transaction support or conformance.
- Private snapshots select explicit versions/categories under verified workload
  and delegated-user context, patient/encounter anchors and fresh repository
  policy. No authenticator/provider is shipped or selected, cookies/header-only
  identities cannot grant access, and the browser edge denies `/internal/*`.
  Responses are non-persistent, bounded, hashed and explicitly synthetic-only.
- API-owned OpenAPI v1 generates Python/browser DTOs. The Python client has no
  Django/chart ORM or HTTP dependency; a reviewed injected transport owns TLS,
  credentials, origin, timeout/byte/redirect limits. The separate browser package
  never calls workload snapshots. Both retain Apache notices and disabled
  publication. Backend extraction never requires a frontend/Node build.
- Grant/transparency-query, amendment and proposed-update schemas remain
  design-only. Clinical field/category policy, Consent/identity, official R5,
  declared-matrix/standalone and PostgreSQL/runtime acceptance remain open.
  No migration, retained-data change, Docker verification or clinical activation
  follows. Use Conda `hipercare`; continue skipping Docker as requested.
- Rationale: exercise reusable synthetic read/transaction/consumer boundaries
  without confusing generated shapes, historical evidence or authenticated
  transport with patient permission or an implemented clinical workflow.

### 2026-09-16 — M07 binds synthetic access to immutable authority and exact versions

- Core authorization v1.1 adds SQL-enforced exact version UUID predicates for
  read/vread/history/search and reference targets. Empty scope denies; new chart
  versions inherit no permission. Version-bound scope cannot authorize mutations.
  Core exposes minimal authorized version evidence, not chart ORM, to extensions.
- The access extension now owns immutable identity/link/role/relationship/grant,
  policy, revocation and decision facts with hash-linked grant/event histories.
  Synthetic grants support acceptance, narrowing, expiry and terminal revocation;
  direct and organization permissions intersect explicit roles and assignments.
  Same-tenant synthetic self-read is independent of delegated grants, not a real
  cross-custodian entitlement or identity-proofing implementation.
- Defaults stay disabled/empty. Evaluation requires explicit development/test
  selection of an exact synthetic pack; production/staging, unknown authority,
  labeled/unmarked admission, clinical writes and unsupported actions deny.
  No raw Consent compiler, credential verifier or public provisioning/grant API
  is shipped. Representative/legal/emergency records never grant permission.
- Tenant-first locking, authority epochs, fresh graph evaluation and ten-second
  decision expiry replace permit caches. A selected policy pointer prevents
  timestamp ordering or revocation from falling back to an older policy.
  Migrations 0002–0004 add extension tables, PostgreSQL append-only guards and the
  pointer without rewriting chart data or retained app/migration identities.
- Successful decision evidence is transactional; denied decisions in an aborted
  transaction roll back. Durable denial sinks, independent checkpoints, database
  role separation, official AuditEvent/Consent mapping and privacy-safe patient
  transparency remain open. Hashes/ORM guards do not resist database owners.
- React `/demo/governance` is a fixed-data, non-network, in-memory simulation
  using design-only generated contracts. Its perspectives/buttons/history are
  not authentication, actual grants, clinical workflows or audit evidence.
  No real patient input, storage, model call or clinical feature is enabled.
- Conda `hipercare` diagnostics and explicit gaps are in the M07 validation
  record. Docker is skipped; no retained database was migrated/deleted and no
  PostgreSQL, declared-toolchain browser or clinical acceptance is claimed.
- Rationale: exercise reusable governance and pre-query enforcement now without
  inventing clinical identity, jurisdictional authority or production approval.

### 2026-09-16 — M08 adds durable delivery and explicit no-model review

- Pipeline owns default-disabled synthetic definitions/safety profiles, runs,
  restartable steps, strict fixed drafts and immutable review/proposal/event
  evidence. The isolated private `pipeline-sdk` supports one exact no-I/O plugin,
  not dynamic/untrusted Python, HiperHealth or a clinical resource mapper.
- New `JobDelivery` intents commit with jobs/retries; post-commit publishing is
  only a fast path. Bounded reconciliation, publish/execution leases, duplicate
  claim rejection and dispatch-ID rotation fence stale workers. Broker messages
  remain only job/tenant/correlation IDs. The old immediate publish-failure
  behavior is superseded by queued durable retry and bounded exhaustion.
- `reconcile_async_jobs` needs an operator-scheduled bounded pass. Pre-M08 queued
  rows need explicit reviewed `--adopt-legacy`; mixed old/new workers are unsafe.
  Migration/source mechanisms do not prove broker durability or recovery. No
  retained data was migrated, adopted or deleted in this implementation.
- Local synthetic account/organization/physician membership and run ownership
  are freshly checked at execution/review boundaries. This is not clinician
  identity or chart authority. HTTP commands are small, strict, body-only and
  CSRF protected; status/errors are no-store. Exact replay retains a single
  immutable decision; accepts/edits create only blocked proposal intents.
- `/demo/pipeline` is a disconnected illustration; the separate authorized
  `/synthetic-runs/{uuid}/review` React route uses generated Pipeline DTOs.
  Pipeline's schemas-only OpenAPI emitter now owns deterministic client DTO
  generation/freshness; pnpm/uv and declared dependency baselines are unchanged.
  Actual browser/typecheck/clinical usability acceptance remains open.
- The reference-only snapshot helper freshly resolves delegated context and
  discards Bundle content, but has no live resolver/transport or run integration.
  Invalidation receipts are a trusted local adapter, not an authenticated EHR
  subscriber or Consent parser. Cross-service Provenance/clinical promotion is
  still gated. No model/provider call, reasoning retention or clinical task is
  enabled in the restricted HiperHealth worker.
- Rationale: demonstrate review and recovery without claiming AI execution,
  verified clinician authority, real chart promotion or production readiness.

### 2026-09-16 — M09 adds reusable service safety and non-authorizing operations evidence

- Apache-2.0 `ehrfire-security` is a generic Django package, not a chart or
  clinical authorization dependency. Both backends install it with their own
  database, key, cookie and service identity. Session login binds an absolute
  lifetime and DB generation; trusted termination rotates the generation and
  appends evidence. Pre-M09 sessions must reauthenticate after coordinated
  additive migrations. No retained migration was executed here.
- The default 15-minute absolute session lifetime retains browser-session
  cookies. Termination affects later requests, not already authorized in-flight
  work or bearer/workload tokens. Account/workforce incident changes require an
  explicit reviewed termination workflow; this is not OIDC/identity proofing.
- Generic body/target/rate limits, no-store responses and sanitized framework
  HTTP records add application defenses without relaxing tenant/CSRF controls.
  Rate keys derive from service/account or actual peer, never asserted tenant or
  forwarding headers. LocMem is process-local; verified shared-cache TLS,
  upstream streaming/concurrency limits and production topology remain open.
- Deployment checks reject unsafe configuration and absent composition-owned
  identity/workload checks. These trusted extension checks do not grant clinical
  permission or release approval. No IdP, hosting region, secret/KMS service or
  production credential policy is selected.
- Pipeline bounds pending jobs under its tenant lock, including manual retry,
  without rejecting exact idempotent replay. A private read-only command exposes
  only fixed-label aggregate lifecycle/delivery counts. Reconciliation still
  needs an operator schedule; broker health and SLOs are not inferred.
- Private `operations-kit` inventories source metadata and validates bounded
  synthetic recovery inventories/artifact hashes. It never executes backup,
  restore, decryption, migration or deployment. Readiness always exits unapproved;
  inventory equality cannot prove encryption, quiescence, database restoration,
  scans/SBOMs, RPO/RTO or reviewer acceptance. Capacity evidence is a bounded
  in-memory SQLite/eager diagnostic, not live clinical or multi-worker load.
- Rationale: exercise generic MVP safeguards without inventing client policies
  or production evidence. Conda `hipercare` diagnostics remain distinct from the
  unresolved declared dependency/runtime matrix; Docker is still skipped.

### 2026-09-16 — M10 prepares local extraction without granting publication

- Local evaluation profiles explicitly list source files for the backend, access
  evaluation, generic converter and browser client. They are not release choices
  or license approvals. The undecided frontend shell, private product/Pipeline,
  policy, infrastructure and operations tooling are excluded from copies.
- The private operations kit preflights bytes, most-specific component ownership,
  dependency closure and notices, then creates only a new owned mode-0700 directory
  under ignored `.cache/publication-rehearsals`. No arbitrary overwrite, recursive
  tree copy, Git history/object/message export, repository initialization, tagging,
  remote operation or upload is implemented. All reports deny publication.
- Source manifests/copy verification and bounded heuristic wheel inspection
  detect selected path/link/content/dependency/notice/RECORD drift. They do not
  certify secret/PHI absence, sanitize history, sandbox hostile build code, verify
  signatures or replace independent scans and complete manual release review.
- Standalone backend/converter/browser runners reject inherited service/index
  coordinates and use explicit public registries without ambient user package
  configuration. Only newly created test copies may be cleaned up; retained
  databases/history and operator targets are never migration/reset workarounds.
  The browser client owns its TypeScript config and the already-declared tooling
  baseline; backend import/build still needs no frontend or Node assets.
- Component release/security/support/contribution/changelog docs preserve current
  MIT/Apache notices and converter provenance. The access license remains private
  pending review. Named maintainers, contacts, destinations, name clearance and
  public commitments are not invented. Current remote ownership/archive state
  was not queried or changed.
- The private monorepo stays canonical. External ownership, pinned consumer
  artifacts or synchronization require a later reviewed parity/upgrade/rollback
  cutover. Local copies are disposable evidence, never competing source truth.
- Rationale: demonstrate extraction-ready isolation now without leaking source
  history or implying release/clinical approval. Cached-library source diagnostics
  remain separate from unavailable declared dependency/build/runtime acceptance;
  Conda `hipercare` is used, Docker is skipped and retained data is untouched.

### 2026-09-16 — Operator retry is tenant-bound, opt-in and audited

- ADR 0014 records a delegated engineering default and future alternatives,
  not clinical/identity/hosting/publication approval. Reversible engineering
  choices may proceed under the user's instruction; record their scope and
  alternatives instead of inventing accountable reviewer decisions.
- Reusable EHRFire owns dead-letter retry and protected immutable operator
  receipts. `EHRFIRE_OUTBOX_RETRY_POLICY` defaults empty; only explicit
  `tenant-administrator/1.0.0` permits the active user/tenant/administrator
  intersection. Global staff/superuser status does not bypass tenant membership.
  No supplied composition opts in; the clinical authorization backend is unchanged.
- Retry requires explicit tenant/event/request UUIDs, original local actor,
  reason code and exact observed failure timestamp. Receipt plus reset commit
  atomically. Identical freshly authorized replay cannot reset a later episode;
  conflicting intent/stale/live/published targets fail closed. Event identity,
  consumer receipts, clinical versions and clinical audit are preserved.
- The CLI's actor is asserted by a trusted administrative caller, not verified
  terminal/OIDC identity. Never expose the command through HTTP or forward
  untrusted actor fields. Production privileged-access binding remains open.
- Additive retained-label migrations add receipt and PostgreSQL guards without
  inventing historical audit. Checksums/ORM/trigger protection are not independent
  signatures/WORM retention or a sandbox for privileged SQL. Do not delete
  receipts or reverse their migration on retained data as a rollback shortcut.
- Rationale: close an unfinished generic operator control without choosing a
  transport, changing dependencies/licenses or enabling clinical access. Conda
  `hipercare` SQLite diagnostics remain distinct from PostgreSQL/exact-matrix
  acceptance; Docker is skipped and retained databases are untouched.

### 2026-09-17 — Developer bootstrap separates checks, installs and startup

Local `.venv` selection below is superseded by ADR 0016 on 2026-09-18; local uv
usage is superseded by the 2026-09-19 decision below. The remaining
explicit-operation and safety boundaries continue to apply.

- ADR 0015 records the delegated default and alternatives. The private stdlib
  helper defaults to read-only version/lock checks without Docker or env-file
  reads. Component-scoped dependency operations use declared runtime metadata;
  no missing tool is silently replaced by a different Conda environment/version.
- Lock resolution is explicit. Installation requires existing locks and uses uv
  freshness enforcement (`--locked`) and pnpm `--frozen-lockfile`. uv targets only
  workspace `.venv`, not active Conda or an inherited environment override. No
  actual lock resolution/clean-install evidence follows merely from these flags.
- Environment preparation creates only a new owned mode-0600 ignored file;
  existing values and permissions are left untouched. Startup is separately
  opt-in, limited to the inactive synthetic development profile/local Unix
  Docker context, and never installs host dependencies or runs migrations.
- Fixed subprocess environments omit ambient application/provider credentials
  and source/runtime overrides; raw command/config output is suppressed. Tools,
  project/user configuration and build code remain trusted, not sandboxed.
  Dependency and startup actions reject inherited registry/config and Docker
  target overrides, respectively, rather than silently switching destinations.
- Public EHRFire/converter/client standalone workflows and licenses remain
  unchanged; private bootstrap orchestration is not an extraction candidate.
  Exact locks/toolchain, frozen CI/images, Docker/PostgreSQL/broker and retained
  migration acceptance remain open. Docker is still skipped for this work.
- Rationale: make generic infrastructure work possible without Docker while
  separating dependency changes and retained-data operations from convenience
  commands. Explicit operator choices must not be disguised as automatic setup.

### 2026-09-18 — Local development uses Conda directly

The uv-based installation/validation details below are superseded by the
2026-09-19 decision. The Conda environment selection and safety boundaries remain.

- The user explicitly selected Conda `hipercare` as the interpreter/dependency
  environment, not just the base for `.venv`. ADR 0016 records assumptions,
  guard limitations and alternatives; no dependency or clinical activation follows.
- Bootstrap binds explicit installs to the verified owned Conda prefix and uses
  locked, inexact sync. Local validation pins the same target with no implicit
  sync/downloads. Missing packages fail rather than borrowing a different runtime.
- Required dependencies can still replace conflicting Conda-installed versions;
  preserving extraneous packages is not a guarantee of Conda/uv consistency.
  Independent CI/build/standalone contexts and public package isolation remain.
- Existing `.venv`, user manifests, locks, databases and secret configuration are
  not deleted or silently migrated. Docker stays deferred.
- Rationale: honor the developer's selected environment while retaining explicit
  dependency mutation and preventing project-venv fallback or destructive pruning.

### 2026-09-19 — Local Python tooling no longer uses uv

Dependency management is further clarified by the Poetry selection below;
the no-uv and no-project-venv decisions remain in force.

- The user explicitly confirmed that uv is no longer used. Use the activated
  Conda `hipercare` environment directly for local Python commands and project
  dependencies, with `python -m pip` when pip is needed. Do not run or recommend
  uv, including via bootstrap/check wrappers, or create/select a project `.venv`.
- This supersedes earlier local uv instructions, including the uv-specific parts
  of ADRs 0015/0016. Existing scripts, locks, CI/container configuration and older
  documentation may still reference uv; their migration remains pending and is
  not implemented by this documentation change. Preserve existing artifacts and
  unrelated packages rather than deleting them to enforce the new policy.
- Rationale: make the user's current toolchain choice explicit so historical
  instructions do not reintroduce uv. Dependency validation, retained-data safety
  and the deferred Docker checks remain required boundaries.

### 2026-09-19 — Poetry manages dependencies inside Conda

- The user selected Poetry inside Conda `hipercare`. The private root is a
  non-package Poetry composition, with editable path dependencies for all
  inventoried Python components. Public package build backends and portable
  dependency declarations remain unchanged. Inventory validation checks the
  Poetry name/path mappings rather than the former uv workspace list.
- Preserve standard `dev` dependency groups, including Click. The root `test`
  group declares Hypothesis because component development groups are not
  installed transitively. The Conda tool manifest selects the already-used
  Poetry 2.4.1 instead of uv; it does not establish a resolved Conda lock.
- Project Poetry configuration disables virtualenv creation and project `.venv`
  selection. Verify the selected environment before installation and use
  `poetry install`, never pruning sync commands. Required dependency replacements
  still need review; Poetry configuration does not enforce Conda activation.
- A full Poetry lock/install and migration of uv-based bootstrap/check scripts,
  CI, container and extraction workflows remain separate work. Do not use their
  legacy uv paths or claim acceptance while those checks are unavailable.
- Rationale: honor the chosen dependency manager without losing local package
  membership, independently reusable metadata or retained-environment safeguards.

### 2026-10-17 — Web navigation is a disconnected synthetic prototype

- The product owner requested frontend pages and navigation only. `apps/web`
  defaults to an in-memory prototype; backend, DevOps, mobile and independently
  retained EHRFire frontend source are unchanged. No new dependencies are added.
- Prototype records use fixed invented identities and non-clinical content.
  Search, encounter stages, note versions, draft review and request previews are
  local UI interactions, not authentication, signatures, Consent, authorization,
  audit evidence or chart writes. Reload resets state; no browser persistence,
  analytics, uploads, exports, model execution or clinical API calls are added.
- Existing disconnected simulations remain reachable. The pre-existing
  authorized synthetic review route is not a prototype navigation destination;
  its backend session and CSRF requirements are unchanged. The homepage no
  longer requests backend health just to display the navigation prototype.
- Deferred resources and workflows have explicitly labeled preview screens,
  not activation toggles. The screen directory maps the presentation coverage
  to `PLAN.md`; no clinical or production milestone is marked complete.
- Focused typecheck, build, render/link coverage and reducer tests pass locally.
  Browser, accessibility and human-factors acceptance remain open; sandbox
  socket restrictions blocked the development-server preview. Docker remains
  deferred. See `docs/validation/frontend-navigation-prototype.md` for evidence.
- Rationale: let collaborators explore the proposed journeys before selecting
  backend integration or clinical scope, without pretending UI state is authority.

### 2026-10-19 — Local frontend API proxying is explicitly opt-in

- Vite development and preview default to no backend proxy. Requests under
  `/api` receive an uncached local JSON 404 instead of being forwarded or
  falling through to a successful HTML page. This is an unavailable transport
  response, not a mock session, configuration endpoint or API implementation.
- Only `HIPERCARE_DEV_API_PROXY=1` in the launching shell restores the existing
  `http://localhost:8000` target with `changeOrigin: false`. The flag is not
  exposed through `VITE_*`, loaded from env files or baked into the browser build.
  Restart Vite when changing it. Backend startup, session/CSRF and authorization
  remain separate; the retained synthetic review route is unchanged.
- No backend, DevOps, dependency or system-watcher settings change. Polling
  remains an optional process-local workaround for native watcher exhaustion.
- Rationale: standalone prototype navigation must not depend on a backend or
  forward stray requests from unrelated clients. Explicit opt-in preserves
  later authenticated development without inventing successful API responses.

### 2026-11-02 — Roadmap work is sliced into small, evidence-bound PRs

- `ROADMAP.md` translates `PLAN.md` parent tasks into stable `Mxx-Tyy.nn`
  issue-sized leaves, each estimated at one to four focused engineering hours
  including tests, documentation and PR preparation. Completed source remains
  distinct from unexecuted acceptance; estimates exclude external approval waits.
- Check prerequisites before queueing an issue. Split uncertain work instead of
  weakening checks or presenting an entire integration as a four-hour task.
  Optional scope requires selection and further decomposition; preparing a
  decision packet does not close its parent approval or activate a capability.
- `scripts/github-labels.json` records area, inventoried component, milestone,
  type, size, scope and status labels. `scripts/create-github-labels.py` defaults
  to offline preview and requires an explicit github.com repository plus
  `--apply` for exact-name label creation/metadata updates. It never deletes
  labels, creates issues or publishes source; matching managed metadata is
  updated, unrelated labels and existing assignments are retained.
- The roadmap and label tests are offline structural/safety checks, not evidence
  of runtime, clinical, production or publication acceptance. Docker remains
  deferred and GitHub mutation remains a separate explicit operator action.
- Rationale: make progress visible through small reviewable PRs without
  rescheduling delivered source, hiding missing evidence or inventing approvals.

### 2026-12-07 — HiPerCare adopts source-available licensing

- The product owner made the monorepo public and requested BUSL-1.1 with a
  per-version two-year BSD-3-Clause transition. The root license and
  LICENSE-README.md define the scope, production-use grant and transition.
- Preserve existing EHRFire Apache-2.0 and pydantic-djmodel MIT terms,
  attribution and the pending license for the intended-public access
  scaffold. The HiPerCare composition and policy extension use BUSL too.
- Public source does not enable package publication, model/clinical use,
  real patient data, production deployment or independent component release.
  Existing release and legal/provenance reviews remain required.
  Historical entries describing the formerly private repository refer to
  the prior delivery state; private deployment and dependency boundaries
  remain unchanged.
- Rationale: enable inspection, development and collaboration while reserving
  commercial production use and competing production services until the
  applicable Change Date.

## Adding Future Decisions

Append durable decisions using this format:

```markdown
### YYYY-MM-DD — Short decision title

- Decision and operational consequence.
- Rationale: why this approach was chosen and what alternatives were rejected.
```

Record decisions, not transient debugging history. Update or supersede an old
entry explicitly rather than silently contradicting it elsewhere in this file.
