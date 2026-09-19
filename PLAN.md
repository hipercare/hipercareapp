# EHRFire Implementation Plan for HiPerCare

This file is Git-tracked. It records the proposed target, the local implementation baseline, and the delivery backlog; it is not evidence of clinical activation or an approved architecture change.

**Status:** Non-production demonstration MVP; generic synthetic infrastructure first, client-specific clinical/release decisions deferred

**Date:** 2026-09-16

**Scope:** Reusable EHRFire/backend and frontend foundations for a synthetic-data MVP shown to physicians and investors; US-first market intent, no selected state, production deployment or clinical use case

**Compatibility policy:** Backward compatibility is not required. Persisted production data must still receive explicit migration plans once production data exists.

## 0. Delivery tracking and local review

**Reviewed:** 2026-09-14, against the current local worktree, including existing modified and untracked source. No remote repository tree or CI run was used as implementation evidence. Existing user changes were retained. The subsequent M00 work records user-confirmed direction in ADRs 0012/0013 and adds engineering specifications/readiness checks. M01 subsequently migrated source/package names and two-backend deployment configuration; retained-data cutover, locked installs and container acceptance are not complete. No clinical policy, model execution or release is approved. See `docs/validation/m01-foundation.md`.

### 0.1 Status labels and completion rules

| Label | Meaning |
| --- | --- |
| `[DONE]` | The narrowly stated task is complete and its cited evidence was inspected or its stated check passed. It does not imply its parent milestone is complete. |
| `[IN_PROGRESS]` | Partial implementation exists; the row states the missing work. This is implementation maturity, not a claim that someone is currently assigned. |
| `[VERIFY]` | Source/tests exist for the bounded task, but required execution evidence is missing. Keep the checkbox open. |
| `[TODO]` | Required work has no complete implementation in the current tree. |
| `[BLOCKED]` | An explicit prerequisite currently prevents verification or activation; identify the dependency. Unblocked preparatory work may continue. |
| `[DECISION]` | An accountable reviewer must resolve scope, architecture, policy, or approval before dependent implementation/activation. |
| `[DEFERRED]` | Optional or deliberately outside the initial delivery; requires a separate selection/approval to start. |
| `[SUPERSEDED]` | Historical direction only; not a deliverable of this target. |

Only `[DONE]` tasks use `- [x]`; all other task checkboxes remain open. Milestones close only when their exit evidence passes, their dependencies are satisfied, and relevant approvals are recorded. A schema, test file, CI definition, generated class, or successful static check is not evidence of a running service, complete authorization, FHIR conformance, or clinical readiness. **No end-to-end implementation milestone is complete in this review.**

Use stable `Mxx-Tyy` task IDs in changes and validation records. Update the status, evidence, and remaining work together. Delivery owners and dates remain unassigned; do not invent commitments. The reviewer roles below describe the required accountability, not named approvals.

### 0.2 Architecture reconciliation and questions

**Current delivery scope (confirmed):** build a non-production MVP to recruit physicians/medical collaborators and investors and discover a concrete client/use case. Keep the core jurisdiction-neutral and use only synthetic data. The US is the first intended market, not an approved nationwide clinical launch; California and New York were possible future candidates, not selected jurisdictions. No named production reviewers, first-client workflow or state-specific clinical policy is required to start generic foundation work. Existing license obligations and basic security controls still apply.


The product owner confirmed **EHRFire**, reusable backend-only Django packages and private compositions, separate frontends, and (in the latest explicit topology answer) **EHRFire and Pipeline as two backends**. Django 6/Python 3.14 remains the current baseline; newer compatible dependency candidates are evaluated under ADR 0013. ADR 0012 supersedes the conflicting identity/deployment parts of ADRs 0010/0011. Private composition occurs within each backend, not as a shared clinical/Pipeline database. Architecture approval is not clinical-policy approval or proof of migration.

| ID / status | Question or decision required | Current evidence / consequence | Required reviewer |
| --- | --- | --- | --- |
| D01 `[DONE]` | EHRFire is the confirmed canonical project name; EHRFire and Pipeline are separate backends with separate frontend deployments. | ADR 0012 and `docs/architecture/ehrfire-migration.md` record composition and migration design. M01 source now uses `projects/ehrfire`/`ehrfire_*`/`EHRFIRE_`; legacy Django app/SQL/migration identities are intentionally retained. | Product confirmation; engineering migration design |
| D02 `[DONE]` | Retain Django 6/Python 3.14; evaluate newest compatible releases first and pin the nearest earlier maintained compatible release only with evidence. | ADR 0013 replaces the proposed Django 5.2 baseline. No dependency upgrade/downgrade or claim that current pins are latest was made; implementation requires official release checks and a tested matrix. | Product confirmation; compatibility evidence pending |
| D03 `[DEFERRED]` | Select the first real clinical workflow, resource profiles and clinical acceptance journeys when a concrete use case/client is identified. | Current scope is a non-production synthetic-data demonstration MVP for physicians/investors, not the historical dyspepsia pilot or a clinical launch. This decision does not block generic MVP infrastructure. | Future product and clinical reviewers |
| D04 `[DEFERRED]` | Approve client/deployment-specific jurisdiction, patient identity and access rules before clinical use. | US-first market intent is confirmed; no state or nationwide clinical coverage is selected. Keep policy hooks generic; CA/NY remain possible future candidates. Identity-only country packs do not supply clinical rules. | Future client/privacy/legal/clinical/security reviewers |
| D05 `[DEFERRED]` | Select exact clinical profiles/terminology, jurisdiction overlays and conformance claims for the first use case. | Accepted R5/immutable-JSON/generator boundaries still govern synthetic engineering. Official artifact integrity and structural test work may proceed now; no clinical or FHIR conformance claim is inferred. | Future interoperability and clinical reviewers |
| D06 `[DEFERRED]` | Approve public publication, ownership and release licensing when publication is selected. | Internal MVP work preserves current Apache-2.0/MIT notices and dependency-license controls now. Existing obligations are not deferred; public extraction remains optional and unapproved. | Future component/release/license reviewers |
| D07 `[DONE]` | Reusable EHRFire core/REST packages feed a private EHR composition; the separate private Pipeline composition owns product capabilities, organizations, jobs, drafts and review. | ADR 0012/migration specification map current source and isolate private extensions. Product identity is not a second clinical chart; no cross-service ORM/database access. Keep the existing edge; custom BFF deferred; upstream UI moves outside the backend. | Product-confirmed boundaries; technical ownership map |
| D08 `[DEFERRED]` | Select production hosting/identity, operational controls, providers and accountable launch reviewers for an actual deployment. | These are future clinical/release gates, not blockers to isolated synthetic MVP development. No production health data, model/provider call or blanket US clinical readiness is approved. | Future deployment/privacy/security/clinical/release reviewers |

External links and upstream archive assertions in this proposal are reference inputs, not independently verified findings of this local review. Revalidate them at the relevant dependency/publication decision, without replacing local branch evidence with a remote tree.

### 0.3 Current-to-target structure and evidence map

These evidence keys are referenced by the milestone tasks. Existing source is reusable only after adaptation and target-specific validation; a proposed destination is not a completed move.

| Evidence | Current local source / observation | Proposed destination or missing work |
| --- | --- | --- |
| E01 | `packages/pydantic-djmodel/{pyproject.toml,LICENSE,UPSTREAM.md,src/pydantic_djmodel,tests}`: MIT provenance, recursive IR/graph compiler, static scalar/owned/ordered models, explicit preservation profiles, create/reconstruct adapters, CLI, manifest v3 and review-only diffs. | Exact-matrix/property/standalone acceptance remains open; E13 records M02 source and diagnostic evidence. FHIR policy remains outside the generic package. |
| E02 | `projects/ehrfire/packages/fhir-r5`: exact `fhir.resources==8.3.0` metadata, staged resource registry/search, bounded profile/terminology contracts, external hybrid policy and static `src/ehrfire_fhir_r5/generated` models/manifest. Generated input provenance is explicitly diagnostic; official lock integrity is still `null`. | E14 records the Patient/Observation hybrid experiment; E16 records M05's synthetic foundation and offline candidates. Exact 8.3.0/official archive regeneration, official validation, PostgreSQL and active projections remain open. |
| E03 | `projects/ehrfire/packages/ehrfire-core/src/ehrfire_core/{tenancy,fhir_store}`: tenant/membership models; resource identity, immutable JSON versions, tombstones, hashed create replay, audit/outbox rows and selected search indexes. | M04 adds policy-bound evidence/reference/index/delivery infrastructure (E15); accepted generated projections, full stewardship/clinical policy and live delivery remain open. |
| E04 | `projects/ehrfire/apps/api`: independent reference settings and retained `/fhir/R5` metadata/CRUD/history/vread/body-search routes. M06 adds bounded default-disabled Bundles, default-denied workload snapshots and generated contracts (E17). | Full profile/conformance, authenticated workload integration and M07 patient-directed policy remain open; the mandatory repository denies access without a valid backend decision. |
| E05 | `services/pipeline/api/src/hipercare/{jobs,ai_assistance,organizations,capabilities,jurisdictions,audit,clinical_repositories}` and `services/pipeline/api/tests`: proprietary foundation, `AsyncJob`, post-commit Celery dispatch, review-state models and synthetic transitional adapters. | Explicit ownership/migration into the private Pipeline/product boundary; no production pipeline definition/run/step engine or FHIR promotion flow yet. |
| E06 | `services/pipeline/worker`, `infra/docker/pipeline-worker.Dockerfile`: non-HTTP worker, pinned HiperHealth wrapper, identifier envelopes, allowlists and draft validators. `tasks.py` registers no clinical task. | `services/pipeline/worker` after D07; preserve worker isolation. Model calls, clinical analysis and chart mutation remain disabled. |
| E07 | `apps/web`, `apps/mobile`, `apps/ehrfire-web`; `packages/{api-client,contracts,design-tokens,test-fixtures}`: shells, shared tooling and current core-API contracts. | Clinical/patient UI, generated EHRFire/Pipeline clients, grants/review workflows; the standalone upstream web shell is now outside the backend with its license preserved. No clinical mobile workflow or offline PHI. |
| E08 | `.sugar.yaml`, `infra/compose`, `infra/docker`, `scripts`, `.github/workflows`: current core API/worker stack and validation wiring. | Retain `infra/`: EHRFire/Pipeline database/credential/route/image/health definitions now exist; independent runtime acceptance remains open. |
| E09 | `services/n8n` and its optional Compose profile: private policy and inactive canonical workflow exports. | Retain `services/n8n`; keep optional and inactive. `cds_hooks` and `smart_fhir` are not implemented. |
| E10 | `AGENTS.md`, ADRs 0010/0011, `docs/implementation-status.md`, safety/threat/runbook records, EMRFire license/branding docs and boundary/extraction scripts. | ADRs 0012/0013 and M00/M01 records distinguish migrated source, diagnostic tests and unverified deployment; public release remains disabled. |
| E11 | EHRFire/Pipeline paths, both extension packages and `publication/components.toml` now exist. `uv.lock` and `pnpm-lock.yaml` remain absent. | M01 source/static/diagnostic evidence is in E12; exact-matrix installs and container acceptance remain blocked. |
| E12 | `docs/validation/m01-foundation.md`: M01 package/source migration, authorization contracts and deny-only extension, separate compositions/databases/broker configuration, publication inventory, safe disposable harness and validation results. | 29 standard-library tests; 28 EHR API/upgrade + 26 Pipeline API + 5 worker + 4 composition/extension + 4 R5 + 7 generator diagnostic passes, 2 PostgreSQL skips; full locked/runtime acceptance remains blocked. |
| E13 | `docs/validation/m02-generator.md` and `packages/pydantic-djmodel`: generic graph compiler, registered policies, scalar/owned/ordered persistence, tagged reconstruction, CLI/schema, manifest v3, review proposals and package-only build harness. | 45 diagnostic tests pass, including 25 SQLite-persisted round trips and generated migration checks; Hypothesis is unavailable (one skipped module), clean standalone resolution fails registry DNS, and the locked approved matrix remains open. No Docker work or FHIR activation. |
| E14 | `docs/validation/m03-r5-hybrid.md`: bounded external R5 hybrid policy, reviewed selected/residual layout, static diagnostic artifacts, reference inventory, passive XHTML guard, strict archive tools and snapshot-equivalence tests. | 47 R5 diagnostic tests including eight exact SQLite-persisted round trips; 28 retained EHR API passes with two PostgreSQL skips. Official archive, exact 8.3.0 inputs, accepted regeneration/validator and upgrade evidence remain blocked/open. No projection app is installed in either backend. |
| E15 | `docs/validation/m04-kernel.md`: mandatory transaction scope, versioned envelope and evidence chains, authorized version/path reference indexes, atomic search repair, additive PostgreSQL guard SQL and EHR-owned polling outbox/receipt contracts. | Diagnostic SQLite lifecycle/fault/replay tests exist. PostgreSQL guards/races/roles/recovery, accepted projections, clinical/Consent policy and an authenticated live delivery adapter remain open; M04 is not complete. |
| E16 | `docs/validation/m05-resource-profiles.md`: five foundation types in the synthetic repository, six offline candidates, versioned bounded profiles/terminology contracts, native relationship assertions, read-only inspection and packaged support matrix. | 99 API/core and 101 R5 diagnostic tests pass; 11 PostgreSQL cases skip. New REST routes stay disabled; official IG/terminology inputs, generated persistence, identity/clinical workflows, attachments and declared-matrix/runtime acceptance remain open. |

| E17 | `docs/validation/m06-api-contracts.md`: server metadata/preconditions, body-only bounded search, atomic policy-rechecked Bundle experiment, workload snapshot boundary, generated OpenAPI and isolated Python/browser clients. | Synthetic consumer/denial/rollback diagnostics exist. Bundles stay disabled, workload authenticator unselected; full clinical contracts, official conformance, PostgreSQL and exact Python/Node/toolchain acceptance remain open. |
| E18 | `docs/validation/m07-access-governance.md`: append-only synthetic access facts, exact-version query predicates, read-only combined policy/grant engine, revocation/integrity checks and a separate non-network React governance simulation. | Default composition still denies access. Approved identity/Consent/jurisdiction/clinical workflows, durable deny auditing, PostgreSQL and actual frontend/human-factors acceptance remain open. |
| E19 | `docs/validation/m08-synthetic-pipelines.md`: isolated no-model SDK, durable dispatch/recovery, versioned runs/steps/drafts, immutable synthetic reviews, blocked proposal intents, reference-only snapshot helper, invalidation receipts and separate React review routes. | Diagnostic synthetic lifecycle/replay/revocation tests only. No live snapshot integration, approved clinical promotion/model execution, PostgreSQL/broker recovery or declared-browser acceptance; M08 remains in progress. |
| E20 | `docs/validation/m09-mvp-hardening.md`: reusable HTTP/session safety, Pipeline admission/aggregate operations, bounded synthetic capacity probe and private offline readiness/recovery inventory tools. | Local diagnostics only; no selected clinical expansion, identity/TLS deployment, encrypted restore, approved SLO/RPO/RTO, SBOM/security review or production release. M09 remains in progress. |
| E21 | `docs/validation/m10-local-extraction.md`: explicit public-intended file allowlists, deterministic private local source rehearsals, copy/wheel guards, standalone runners and component release/cutover docs. | Source-only and cached-library diagnostics; no Git history export, external repository, license change, publication, clean declared-matrix artifact acceptance or canonical-source transfer. M10 preparation is in progress; release remains deferred. |
| E22 | `docs/validation/m04-operator-retry.md`: opt-in tenant-bound operator retry, exact-episode/idempotency checks, immutable receipts and additive PostgreSQL guards. | Cached-library SQLite diagnostics; PostgreSQL guards/races and exact-matrix acceptance remain open. No terminal identity verification, transport activation, clinical grant or publication. ADR 0014 records assumptions and alternatives. |
| E23 | `docs/validation/m01-developer-bootstrap.md`: private Docker-optional diagnostics, scoped explicit lock resolution/locked installs, new-only protected env preparation and startup without migrations. | Standard-library orchestration/safety tests and actual read-only prerequisite checks, not resolved locks, installed dependencies, Docker startup or database acceptance. ADR 0015 records defaults and alternatives; public candidates are unchanged. |
| E24 | `docs/validation/m01-conda-runtime.md`: Conda-native local bootstrap and guarded no-sync checks (ADR 0016). | Stdlib/fake-manager tests and real no-sync interpreter selection, not a dependency installation. Existing `.venv`, locks and user manifest changes are preserved; CI/public standalone isolation remains separate. |

**Key gaps:** `ehrfire-access` now has an opt-in synthetic read/grant engine, but the normal composition still denies all. There is no approved clinical grant/Consent engine, workload authenticator or clinical snapshot policy, active authorized generated-projection transaction pipeline (the M03 experiment is uninstalled), clinician/patient clinical UI, or live model-backed workflow. Existing reference checks support only bounded same-tenant/contained references, not the complete reference index in §7.5. Internal audit/provenance snapshots are not full FHIR AuditEvent/Provenance interaction support. The EHR-owned polling publisher has no selected network transport; delivery is not established by outbox rows alone.

**Superseded source:** OpenEMR/R4 synthetic adapters remain transitional; do not port them as an R5 compatibility promise. The removed FastAPI service is not the new Pipeline API. Neither n8n nor the AI worker becomes an authorization authority or a second chart.

### 0.4 Validation evidence from this review

| Check | Result on 2026-09-14 | Scope / limitation |
| --- | --- | --- |
| `python3 scripts/check-open-source-boundaries.py` | `[DONE]` Passed | Updated EHRFire/converter, extension and cross-service import checks; not a hostile-plugin or database-privilege sandbox. |
| `TMPDIR="$PWD/.cache" python3 scripts/check-ehrfire-extraction.py` | `[DONE]` Passed | Clean temporary-copy metadata, license/identity and syntax smoke checks; not package installation, wheel build or standalone runtime tests. |
| `python3 scripts/validate-fhir-package-lock.py` | `[DONE]` Metadata check passed | The validator explicitly permits unresolved integrity. Archive integrity, official validator and conformance remain `[BLOCKED]`; M01 dependency acquisition also failed because public registry DNS is unavailable. |
| `scripts/compose-config.sh` | `[DONE]` All five example-environment configurations passed | Two-backend configuration rendering and five-overlay isolation checks; not startup or database/broker runtime. |
| AST parsing of maintained Python in services/scripts/generator/EHRFire | `[DONE]` Original review parsed 157 files; M01 adds source | Syntax only; no dependency imports, migrations or application execution. |
| `python3 scripts/check-m00-readiness.py` and its standard-library unit suite | `[DONE]` Metadata consistency and 16 tests passed | Covers missing/forged completion metadata, evidence paths, approval fields and PLAN status drift; not human sign-off validation. |
| `python3 scripts/check-m00-readiness.py --require-complete` | `[BLOCKED]` Correctly exits 2 | M00-T04–T08 and six approval records remain deferred/open. Strict full-scope rejection is expected and does not block generic synthetic MVP infrastructure. |
| Full declared-matrix Python/TypeScript tests, builds and OpenAPI regeneration | `[BLOCKED]` Not complete | pnpm/Node 24 and resolved dependencies/locks are missing. A local uv executable was found outside PATH, but the offline cache lacks exact FHIR 8.3.0 and registry DNS fails. Local Ruff passes; alternate-version diagnostic results are E12, not accepted pin changes. |
| Container builds, PostgreSQL concurrency, broker integration, health and recovery tests | `[BLOCKED]` Not run | Docker 27.5.0 client exists, but daemon socket access is denied. CI definitions are not proof of passing runs. |

M01 replaces unsafe integration/restore cleanup with a random, collision-checked disposable Compose project and explicit `--disposable` option. Existing/operator projects, external volumes and writable host mounts are rejected, and application secrets are not inherited. Guard tests pass; Docker/restore execution is still blocked and explicitly skipped for the current work per the 2026-09-15 user direction. Local commands must activate Conda `hipercare`. Never delete retained volumes to repair an upgrade or migration.

## 1. Executive decision

HiPerCare will implement its own EHR backend, named **EHRFire**, as independently reusable backend-only Django packages and a minimal standalone project, consumed by a private Django REST composition/service. Web/mobile interfaces are separate components and deployments; backend authorization, domain validation and audit remain mandatory. EHRFire will use models from [`fhir.resources`](https://github.com/nazrulworld/fhir.resources) as its validation and serialization contract. A substantially improved version of [`pydantic-djmodel`](https://github.com/osl-incubator/pydantic-djmodel) will generate deterministic Django persistence models and bidirectional mappers from the Pydantic models.

The Clinical Intelligence/Pipeline Service remains independent. It may read authorized, version-pinned clinical snapshots from EHRFire and submit proposed clinical updates, but it cannot write EHRFire tables directly.

All components will initially live in one **private canonical monorepo**, including components intended for later open-source publication and components intended to remain private. No repository split is required for the first version. EHRFire and `pydantic-djmodel` must nevertheless remain extractable: they cannot import private HiPerCare packages, must build and test independently, and must carry an explicit publication manifest. When the first useful version is stable and publication is desirable, their directories can be moved to independent repositories without redesigning runtime boundaries.

The target consists of two bounded services:

1. **EHRFire:** authoritative clinical records, FHIR API, record history, consent, clinical access control, audit and terminology enforcement.
2. **Pipeline Service:** pipeline definitions, plugins, runs, AI gateway, AI drafts, human review workflow and AI provenance.

Each service is internally a modular monolith composed from independently packaged components and owns a separate PostgreSQL database. The private EHRFire composition installs public-ready EHRFire packages and selected private policy/business extensions; the Pipeline service never installs clinical ORM apps or shares chart credentials. See ADR 0012 and the M00 migration specification.

## 2. Confirmed assumptions and decisions

### Confirmed within the supplied target proposal

Accepted architecture/identity/runtime direction is recorded in ADRs 0012/0013 and §0.2. Clinical, legal, access-policy and conformance assertions below remain requirements subject to the open approval gates; they are not implemented controls.

- Django is the EHRFire application framework.
- PostgreSQL is the EHRFire database.
- `fhir.resources` supplies the Pydantic resource models.
- FHIR R5 `5.0.0` is the only FHIR release targeted by the initial implementation.
- `fhir.resources==8.3.0` is the initial exact package pin.
- `pydantic-djmodel` is developed locally inside the HiPerCare monorepo first.
- General improvements will later be moved to an independent upstream package.
- EHRFire and its supporting HiPerCare services are home-built; Marley and GNU Health are not runtime, codebase or data-model foundations.
- The complete monorepo is private during initial development.
- EHRFire and `pydantic-djmodel` are candidates for later open-source publication but remain private until an explicit release decision.
- The web app, mobile app and Clinical Pipeline Service are private product components by default.
- Repository co-location does not change runtime boundaries: EHRFire and the Pipeline Service have separate deployments and authoritative data responsibilities.
- Patient self-access is a protected baseline entitlement, subject only to explicit jurisdictional exceptions.
- Patient grants may target practitioners or organizations and are intersected with roles, relationships, purposes and resource policies.
- RBAC alone is insufficient; EHRFire combines RBAC, ReBAC, ABAC, consent/grants, legal authority and FHIR security labels.
- The concrete authorization implementation is the in-process Django extension `ehrfire-access`; it is separately packaged but loaded into the EHRFire service and uses the EHRFire database.
- Authorization enforcement points and fail-closed behavior remain mandatory EHRFire core responsibilities.
- Celery belongs to the Pipeline Service initially.
- n8n remains an external integration adapter and never accesses either database directly.
- No backward-compatibility layer is required for existing Python APIs or database schemas.

### FHIR release decision

EHRFire will use **FHIR R5 `5.0.0`** as its canonical and only FHIR release for the initial implementation. The dependency lockfile will pin **`fhir.resources==8.3.0`**, whose root package provides R5 models.

R4, R4B and STU3 models, adapters, endpoints and generated tables are out of scope. Code must import models only from the R5 root namespace; imports from versioned legacy subpackages are prohibited by CI. EHRFire's `CapabilityStatement`, implementation guide, generation manifest and API tests must all declare `fhirVersion` `5.0.0`.

An external system that does not support R5 will require a separately approved integration adapter or gateway in a future phase. It must not change the canonical EHRFire schema implicitly. Adding another FHIR release later is a new architecture decision and is not a backward-compatibility requirement for the initial product.

### Upstream repository status

`osl-incubator/pydantic-djmodel` was archived and made read-only on 2026-06-08. Its author is part of the HiPerCare project and can unarchive it when the upstreaming phase begins. The archived status is therefore not an implementation blocker. Until then, the monorepo copy is the canonical development version.

## 3. Target runtime architecture

```mermaid
flowchart TD
    Clients["React web / mobile / integrations"] --> Edge["API gateway or BFF"]
    Edge --> EHR["Private EHRFire Django composition"]
    EHR --> Core["Reusable EHRFire core + REST + access packages"]
    EHR --> Private["Private business / policy extensions"]
    Edge --> Pipeline["Pipeline Service"]
    Pipeline --> Workers["Celery AI workers"]
    EHR <--> Pipeline
```

Shared infrastructure may include an identity provider, object storage, broker cluster and observability platform. The initial authorization decision engine runs in-process through `ehrfire-access`; it is not a separately deployed policy service. Sharing infrastructure does not permit shared schemas, credentials or authorization shortcuts.

### Required boundaries

Package isolation does not require a new service per package. EHRFire and Pipeline are the selected backend deployments; the minimal public EHRFire project is a standalone/testable alternative composition, not a third mandatory production backend. Frontend builds are never required to import, migrate, test or run reusable Django packages.

- Clients never call workers, brokers, model providers or databases.
- EHRFire owns all authoritative clinical resources.
- The Pipeline Service owns all pipeline execution state and AI drafts.
- The services communicate only through authenticated APIs and versioned events.
- Neither service imports the other's ORM models.
- Neither service reads or writes the other's database.
- Shared packages contain contracts and clients, not shared persistence entities.
- Source co-location inside the private monorepo must not weaken these runtime boundaries.
- `ehrfire-access` is a source/package boundary inside EHRFire, not a network or data-ownership boundary.

## 4. Source of truth, stewardship and authority

| Information | Authoritative service |
| --- | --- |
| Patient, RelatedPerson and demographics | EHRFire |
| Practitioner, PractitionerRole and Organization | EHRFire |
| Appointment, Encounter and EpisodeOfCare | EHRFire |
| Observation, Condition and AllergyIntolerance | EHRFire |
| ServiceRequest, DiagnosticReport and Specimen | EHRFire |
| Medication and MedicationRequest | EHRFire |
| DocumentReference metadata and clinical Binary references | EHRFire |
| Consent and clinical relationship data | EHRFire |
| Pipeline definition, version and safety profile | Pipeline |
| Pipeline run and step state | Pipeline |
| AI prompt/model/policy version | Pipeline |
| Unreviewed AI hypothesis or recommendation | Pipeline |
| Clinician review record and AI provenance | Pipeline, correlated to EHRFire identity |
| Approved clinical record update | EHRFire |
| Authentication identity | Identity provider |
| Security audit | Each service, forwarded to a protected central sink |

The Pipeline Service sends a `ProposedClinicalUpdate`; EHRFire revalidates the payload, current resource versions, clinician authorization and required approval before creating or updating a resource.

### 4.1 Do not model healthcare data with one ambiguous `owner`

Every clinical resource must have accountable parties, but the word `owner` is too ambiguous for authorization, clinical integrity and jurisdictional compliance. EHRFire must distinguish:

| Responsibility | Meaning |
| --- | --- |
| Subject | The patient or person the clinical information is about |
| Author/asserting agent | Person, device, organization or process that asserted the content |
| Custodian | Organization responsible for maintaining the authoritative record or document |
| Steward | HiPerCare/EHRFire tenant responsible for operating controls over the stored copy |
| Source system | System from which the data originated or was imported |
| Legal authority | Consent, treatment relationship, contract, law or other basis permitting an action |
| Provenance | Immutable chain describing how the current version came to exist |

The patient is the data subject and receives a baseline right to read and obtain their records under the HiPerCare product policy, subject only to explicit jurisdictional exceptions. That right does not make the patient the clinical author or permit them to overwrite signed clinician-authored content. Patients may add patient-generated data and request corrections; accepted corrections and disagreements create new versions rather than erasing history.

An organization or practitioner does not gain ownership of the patient's entire record merely by receiving access. A grant conveys specified actions over specified data for specified purposes and periods. Granting shared record-management access does not transfer authorship, custodianship or the ability to broaden the grant.

### 4.2 Required stewardship metadata

The handwritten `FHIRResource` envelope must carry or index, as applicable:

- patient/subject and patient-compartment identity;
- author/asserting-agent references;
- custodian and managing organization;
- source system and import identity;
- tenant and jurisdiction;
- confidentiality, sensitivity, integrity and provenance labels;
- legal-authority and consent references used at collection or disclosure;
- retention/hold class;
- signed/final/amended status;
- immutable version and provenance references.

FHIR-native fields remain authoritative where the relevant resource defines them. The envelope provides uniform enforcement metadata across resource types and must never silently contradict the FHIR payload.

## 5. Monorepo target

```text
projects/
  ehrfire/                         # intended-public, backend only
    packages/ehrfire-core/         # models, domain/repository, core authorization contracts
    packages/fhir-r5/              # R5 validation, profiles/mapping, generated artifacts
    apps/api/                      # packaged REST adapters + minimal standalone Django project
extensions/
  ehrfire_access/                  # intended-public in-process access backend
  hipercare_access_policies/       # private product/jurisdiction extensions
services/
  ehrfire/                        # private thin Django composition, installs reusable packages
  pipeline/                       # private separate backend/database
    api/                          # independently packaged product/run/job/review modules
    worker/                       # independently packaged restricted non-HTTP AI runtime
apps/
  web/                            # private, independently deployed React frontend
  mobile/                         # private Expo client
  ehrfire-web/                    # retained independent UI candidate, publication undecided
packages/
  pydantic-djmodel/                # existing MIT generic generator; do not rename just for layout
  api-client/                     # existing generated product client
  contracts/                      # existing private/undecided product contracts
  design-tokens/                  # shared client design primitives
  test-fixtures/                  # synthetic only
  ehrfire-client/                 # narrow versioned API client, publication undecided
infra/                            # current maintained path; naming move not a reuse prerequisite
services/n8n/                     # current optional external-integration source
publication/
  components.toml                 # future validated source/classification/extraction manifest
  README.md                       # release gates and ownership
```

The exact source/namespace/schema mapping, private ownership boundaries and non-destructive move order are specified in `docs/architecture/ehrfire-migration.md`. Public core authorization/event contracts must not depend on a private or undecided contracts package. Every meaningful reusable package gets independent metadata/tests; avoid a distribution per trivial internal module. No target source move has occurred yet.

Do not vendor all generated `fhir.resources` source into the repository. Pin the dependency and record its version and schema fingerprint in the generation manifest.

### 5.1 Private-monorepo incubation policy

The private monorepo is the only canonical source during initial development. Labels such as `intended-public` describe a future publication option; they do not make code public or change existing licenses, attribution, or third-party obligations.

Every top-level component must be classified in `publication/components.toml` as one of:

- `private`: expected to remain part of the proprietary HiPerCare product;
- `intended-public`: designed for later extraction and open-source publication;
- `undecided`: cannot be published until ownership, dependency and security review is complete.

The initial classifications are:

| Component | Initial classification | Expected destination |
| --- | --- | --- |
| `projects/ehrfire` | `intended-public` | Independent backend-only EHRFire repository when release-ready |
| `services/ehrfire` | `private` | Private composition installing reusable EHRFire packages |
| `packages/pydantic-djmodel` | `intended-public` | Unarchived upstream repository |
| `extensions/ehrfire_access` | `intended-public` | Independent package or EHRFire distribution extra when release-ready |
| `extensions/hipercare_access_policies` | `private` | Remain in the HiPerCare private monorepo |
| `apps/web` and `apps/mobile` | `private` | Remain in the HiPerCare private monorepo |
| `apps/ehrfire-web` | `undecided` | Backend-independent UI; preserve existing Apache-2.0 notices |
| `services/pipeline` | `private` | Remain in the HiPerCare private monorepo initially |
| production infrastructure and n8n workflows | `private` | Remain private |
| reusable clients/contracts | `undecided` | Publish only when they enable a real integration use case |

### 5.2 Extractability rules

An `intended-public` component must satisfy all of the following while still private:

- it has no imports from `private` or `undecided` components;
- its dependency direction is enforced by CI architecture tests;
- it has its own `pyproject.toml`, tests, documentation, changelog and ownership metadata;
- its build and test commands run from a clean checkout using only declared dependencies;
- its fixtures contain no production data, PHI, customer identifiers or private model prompts;
- it has no dependency on private deployment configuration or secrets;
- generated artifacts record their public input dependencies and can be reproduced independently;
- HiPerCare-specific behavior is provided through documented interfaces rather than embedded private imports;
- extraction tooling can create a clean candidate repository from its directory;
- the candidate repository is scanned and reviewed before any public push.

Commits may change several monorepo components while development is private. Before extraction, rewrite or split history only through a reviewed release process. Never publish the private monorepo or assume that filtering a directory automatically removes sensitive commit messages, fixtures, binary objects or historical secrets.

### 5.3 Publication decision gate

Publication is optional and occurs only after the first useful version exists. Before publishing EHRFire or `pydantic-djmodel`:

1. freeze the candidate directory for the release review;
2. confirm authorship and third-party license compatibility;
3. select the project license and contributor policy;
4. remove HiPerCare-private names, configuration, data and dependencies that are not part of the public project;
5. generate and inspect the candidate repository and its full history;
6. run standalone build, test, security and secret-scanning pipelines;
7. create or unarchive the destination repository;
8. publish a tagged initial release;
9. decide whether the independent repository or the monorepo directory becomes canonical from that point forward.

Until this gate passes, no automation may publish, mirror or synchronize an `intended-public` directory externally.

## 6. Local `pydantic-djmodel` development strategy

### 6.1 Monorepo development and future extraction

Develop the package in `packages/pydantic-djmodel/` while preserving its MIT license and authorship metadata. Preserve or reconnect its earlier repository history where practical, but do not let history migration block implementation. Keep all converter changes under this directory and prohibit HiPerCare-specific imports.

The private monorepo copy is canonical until the publication decision gate. Later, unarchive the author-controlled upstream repository, extract the directory through the reviewed release process and push the approved history and source. HiPerCare-specific FHIR mapping policies must live outside the generic package.

### 6.2 Redesign objective

The converter must become a deterministic build-time code generator, not an implicit runtime model factory.

Generated Django source and migrations must be:

- deterministic;
- reviewable;
- reproducible from pinned inputs;
- checked into the monorepo;
- stable when inputs have not changed;
- explicitly regenerated when Pydantic/FHIR versions change.

Never generate or alter Django models during application startup.

### 6.3 Package architecture

```text
pydantic_djmodel/
  inspection/       # Pydantic v2 model/core-schema inspection
  ir/               # framework-neutral intermediate representation
  mapping/          # type and relationship mapping policies
  naming/           # stable model, table, field and constraint names
  generation/       # Django AST/source renderer
  runtime/          # Pydantic <-> Django conversion helpers
  diagnostics/      # unsupported-type reports and generation warnings
  manifest/         # source versions, hashes and generation metadata
  cli/              # inspect, generate, check and diff commands
```

The intermediate representation is mandatory. Directly translating arbitrary annotations into Django fields with nested `if` statements will become unmaintainable for FHIR.

### 6.4 Required intermediate-representation nodes

- scalar and constrained scalar;
- nullable/optional field;
- enum and literal;
- date, datetime, time, decimal and URI-like scalar;
- nested owned Pydantic model;
- ordered collection;
- map/dictionary;
- union and discriminated union;
- recursive model reference;
- external/resource reference;
- opaque/custom value;
- field alias and serialization alias;
- validation constraint;
- model-level constraint;
- source-model metadata.

Unsupported constructs must fail generation with a path-specific diagnostic. Silent fallback to `TextField` or `JSONField` is forbidden unless an explicit mapping policy selects that fallback.

### 6.5 Mapping profiles

The generic package should support pluggable mapping profiles:

- `default`: conservative generic Pydantic-to-Django mapping;
- `fhir_hybrid`: FHIR-aware relational mapping with explicit JSON-preservation rules;
- project-supplied profiles through registered hooks.

The FHIR profile must not be hard-coded into the generic inspection or generation layers.

### 6.6 Initial mapping policy

| Pydantic construct | Django representation |
| --- | --- |
| `str`, `int`, `bool`, `float`, `Decimal` | Appropriate scalar field with constraints |
| `date`, `datetime`, `time` | Native Django temporal field |
| Optional value | `null=True`; API omission remains separately tracked where required |
| Enum/Literal | Scalar storage plus validator/choices when stable |
| Nested owned model | Generated owned component model and relation |
| Ordered list of components | Child table with parent relation and ordinal |
| Ordered list of scalars | Generated child-value table with ordinal |
| FHIR `Reference` | Dedicated reference representation; not a database foreign key |
| FHIR `value[x]` choice | Explicit alternative fields plus discriminator/check constraint |
| `Extension` and primitive extensions | Lossless JSONB representation initially |
| `contained` resources | Lossless JSONB representation initially |
| `Narrative.div` | Dedicated text/XHTML field with safe rendering policy |
| Arbitrary/unsupported type | Generation error unless explicitly overridden |

FHIR references may be relative, absolute, logical, versioned, contained or temporarily unresolved. Consequently, a generated relational foreign key must not replace the original FHIR `Reference` value.

### 6.7 Generator commands

The package should eventually provide commands equivalent to:

```text
pydantic-djmodel inspect <python-model>
pydantic-djmodel generate --config generation.toml
pydantic-djmodel check --config generation.toml
pydantic-djmodel diff --config generation.toml
```

`check` must fail CI when committed generated code differs from fresh generation.

### 6.8 Generation manifest

Every generation should record:

- generator version and commit;
- Python version;
- Django version;
- Pydantic version;
- `fhir.resources` version;
- FHIR release;
- selected resource/profile list;
- mapping-profile version;
- source schema hashes;
- output hash.

Generated files must include a header stating that they are generated and must not be edited manually.

## 7. FHIR persistence kernel

A purely normalized representation of every FHIR datatype would create a very large, fragile schema. A single JSONB table would make Django models and relational integrity largely irrelevant. Use a hybrid design.

### 7.1 Resource envelope

Create a hand-written `FHIRResource` model containing infrastructure metadata that does not belong in generated clinical content:

- internal UUID primary key;
- tenant/organization scope;
- FHIR logical ID;
- resource type;
- FHIR release;
- current version number;
- last-updated timestamp;
- current/deleted state;
- patient-compartment key where applicable;
- security-label index;
- profile URLs;
- content hash.

Require uniqueness for `(tenant, resource_type, logical_id)`.

### 7.2 Immutable resource history

Create `FHIRResourceVersion` with:

- resource envelope relation;
- immutable version ID;
- validated FHIR JSON payload;
- canonical content hash;
- operation (`create`, `update`, `delete`, `restore`);
- actor and principal type;
- request/correlation ID;
- timestamp;
- provenance reference;
- reason for change where required.

FHIR recommends version-aware updates, `vread` and history support. HiPerCare should support them from the first persistent implementation rather than retrofitting history later.

### 7.3 Generated current-state projections

Generate relational models for the current operational state of supported resources and selected components. On every accepted write, one database transaction must:

1. validate input through the selected `fhir.resources` model;
2. validate supported HiPerCare profiles and terminology rules;
3. enforce authorization and optimistic concurrency;
4. update the generated relational projection;
5. append an immutable JSON resource version;
6. rebuild affected reference/search indexes;
7. append audit and outbox records.

No code may update generated resource tables directly. All writes pass through the EHRFire resource repository/service.

### 7.4 Round-trip invariant

For every supported resource:

```text
FHIR JSON
→ fhir.resources validation
→ generated Django persistence
→ fhir.resources reconstruction
→ canonical FHIR JSON
```

must preserve all supported content. The write transaction must fail if projection and serialized snapshot disagree.

### 7.5 Reference index

Maintain a `FHIRReferenceIndex` containing source resource, source version/path, original reference text, target type, target logical ID/version, canonical URL, identifier and resolution status.

Reference resolution must enforce tenant and authorization boundaries. Never resolve a reference merely because the target logical ID exists.

### 7.6 Search indexes

Implement FHIR search incrementally using explicit indexes for:

- token;
- string;
- date;
- number;
- quantity;
- reference;
- URI;
- composite parameters later.

SearchParameter definitions and supported modifiers must be versioned. Do not claim support for a search parameter until its extraction, indexing, authorization filtering and tests exist.

## 8. Profiles, terminology and validation

`fhir.resources` provides valuable structural Pydantic validation, but it is not the complete clinical validation layer. Its documentation notes that enum constraints are not automatically enforced. FHIR profiles, invariants, terminology bindings and jurisdiction-specific rules therefore require separate validation.

Create a HiPerCare implementation guide/profile registry that defines:

- supported resources;
- required profiles;
- permitted extensions;
- Must Support fields;
- invariant policy;
- terminology bindings;
- accepted code systems;
- jurisdiction and tenant overlays;
- profile/version compatibility.

Do not encode evolving medical value sets as permanent Django `choices`. Validate codes through the terminology subsystem and retain `system`, `version`, `code`, `display` and user-selected text.

Initially support only JSON. Add FHIR XML only when required by a real integration.

## 9. Initial resource scope

Do not generate and expose every FHIR resource at once. Start with a clinically coherent subset. Status below concerns the full support contract, not whether `fhir.resources` includes a model. D03 selects the first-release subset; M05/M09 track implementation and later expansion.

### Foundation milestone

- [ ] `[IN_PROGRESS]` Patient — experimental JSON kernel/API only (E02–E04); M03/M04/M05-T01.
- [ ] `[IN_PROGRESS]` RelatedPerson — synthetic JSON repository/search/history; REST and accepted generation disabled (E16); M05-T02.
- [ ] `[IN_PROGRESS]` Practitioner — synthetic JSON repository/search/history; REST and accepted generation disabled (E16); M05-T02.
- [ ] `[IN_PROGRESS]` PractitionerRole — synthetic JSON repository/search/history; REST and accepted generation disabled (E16); M05-T02.
- [ ] `[IN_PROGRESS]` Organization — synthetic JSON repository/search/history; REST and accepted generation disabled (E16); M05-T02.
- [ ] `[IN_PROGRESS]` Location — synthetic JSON repository/search/history; REST and accepted generation disabled (E16); M05-T02.

### First clinical milestone

- [ ] `[IN_PROGRESS]` Appointment — offline structure fixtures only, repository/REST disabled (E16); M05-T03.
- [ ] `[IN_PROGRESS]` Encounter — experimental JSON kernel/API only (E02–E04); M03/M04/M05-T01.
- [ ] `[IN_PROGRESS]` EpisodeOfCare — offline structure fixtures only, repository/REST disabled (E16); M05-T03.
- [ ] `[IN_PROGRESS]` Observation — experimental JSON kernel/API only (E02–E04); M03/M04/M05-T01.
- [ ] `[IN_PROGRESS]` Condition — offline structure fixtures only, repository/REST disabled (E16); M05-T03.
- [ ] `[IN_PROGRESS]` AllergyIntolerance — offline structure fixtures only, repository/REST disabled (E16); M05-T03.
- [ ] `[IN_PROGRESS]` Procedure — offline structure fixtures only, repository/REST disabled (E16); M05-T03.
- [ ] `[IN_PROGRESS]` DocumentReference — offline structure fixtures only, repository/REST and attachments disabled (E16); M05-T03/T08.

### Diagnostic milestone

- [ ] `[DEFERRED]` ServiceRequest — M09-T01 (use-case selection required).
- [ ] `[DEFERRED]` DiagnosticReport — M09-T01 (use-case selection required).
- [ ] `[DEFERRED]` Specimen — M09-T01 (use-case selection required).
- [ ] `[DEFERRED]` ImagingStudy reference support — M09-T01 (use-case selection required).

### Medication and care milestone

- [ ] `[DEFERRED]` Medication — M09-T02 (prescribing/care activation separately gated).
- [ ] `[DEFERRED]` MedicationRequest — M09-T02 (prescribing/care activation separately gated).
- [ ] `[DEFERRED]` MedicationStatement — M09-T02 (prescribing/care activation separately gated).
- [ ] `[DEFERRED]` CarePlan — M09-T02 (prescribing/care activation separately gated).

### Governance and interoperability milestone

- [ ] `[TODO]` Consent — canonical resource/profile and transactional policy compilation; M07-T07.
- [ ] `[IN_PROGRESS]` Provenance — internal version-linked R5 snapshots; external assertions, resource interactions and official evidence remain disabled/open (E15); M04-T08/M07-T12.
- [ ] `[IN_PROGRESS]` AuditEvent export/mapping — internal R5 snapshots and chains; export/interactions and official evidence remain open (E15); M04-T08/M07-T12.
- [ ] `[IN_PROGRESS]` CapabilityStatement — bounded reference metadata only; M06-T01/T08.
- [ ] `[IN_PROGRESS]` OperationOutcome — reference API error helper; full contract/conformance evidence remains M06-T02/T08.
- [ ] `[IN_PROGRESS]` Bundle — search/history and bounded synthetic snapshots plus default-disabled batch/transaction experiment (E17); full semantics/conformance remain M06-T04/T05/T08.

Only a resource/profile that has persistence, round-trip, authorization, search and API contract tests is considered supported.

## 10. EHRFire API

**Accepted baseline (ADR 0013): Django 6/Python 3.14.** Evaluate newest compatible dependencies first, record demonstrated incompatibilities and pin the nearest earlier maintained compatible release only when necessary. Verify current official versions during dependency updates; this plan does not claim an untested upgrade. Django owns backend models/domain enforcement and REST, not frontend rendering or builds. Use Django REST Framework or focused Django views for HTTP concerns; validate and serialize FHIR payloads through `fhir.resources` rather than duplicating every FHIR rule in DRF serializers.

### Initial FHIR interactions

- `GET /fhir/R5/metadata` and generated `/fhir/R5/openapi.json`
- `POST /fhir/R5/{ResourceType}`
- `GET /fhir/R5/{ResourceType}/{id}`
- `PUT /fhir/R5/{ResourceType}/{id}`
- `DELETE /fhir/R5/{ResourceType}/{id}` as versioned logical deletion
- `GET /fhir/R5/{ResourceType}/{id}/_history`
- `GET /fhir/R5/{ResourceType}/{id}/_history/{vid}`
- `POST /fhir/R5/{ResourceType}/_search` with body-only supported search values
- JSON batch/transaction Bundle at `/fhir/R5`: bounded experiment, disabled by default (E17)

M06 retains the versioned prefix and adds slash aliases without redirects. Only the original three experimental types are exposed. The bounded POST cursor extension is not full standard FHIR paging; approved deployment/profile and official conformance evidence remain open. See `projects/ehrfire/docs/api-contracts.md` for implemented limits versus target support.

### Concurrency and HTTP rules

- Return and honor version ETags.
- Require `If-Match` for updates/deletes; stale versions return 412.
- Maintain server-controlled `meta.versionId` and `meta.lastUpdated`.
- Return FHIR `OperationOutcome` for validation and business failures.
- Use idempotency keys for create commands where clients may retry.
- Enforce JSON content types explicitly.
- Publish exact capabilities and supported profiles in `CapabilityStatement`.

### Internal pipeline API

Avoid forcing the Pipeline Service to issue many loosely correlated FHIR searches. Provide a narrowly scoped internal endpoint such as:

```text
POST /internal/v1/clinical-snapshots
```

The target returns an authorized Bundle plus exact resource/version references. M06 implements bounded patient/optional-encounter/category/version selection, hashes and decision/authority evidence, with purpose taken from the verified workload context rather than the body. It remains synthetic-only and denied without a configured authenticator; no real identity provider or clinical minimum-necessary policy is selected. M07 must complete those semantics before clinical use. The browser edge explicitly denies `/internal/*` (runtime verification remains open).

## 11. Security, identity and audit

FHIR schemas describe healthcare data; they do not provide tenant isolation or a complete authorization system. RBAC alone is insufficient for patient-directed, cross-organization clinical access. EHRFire must combine role-based access control (RBAC), relationship-based access control (ReBAC), attribute-based access control (ABAC), patient consent/grants, legal authority and FHIR security labels.

### 11.1 EHRFire core and `ehrfire-access`

Use **`ehrfire-access`** as the package/distribution name and **`ehrfire_access`** as the Python package and Django application label. Do not call it `ehrfire-rbac`, because roles are only one input to the authorization decision.

The boundary is:

| EHRFire core | `ehrfire-access` extension |
| --- | --- |
| Authorization-aware resource repository | RBAC, ReBAC and ABAC policy evaluation |
| Policy enforcement points for every data path | Roles, relationships, grants and legal-authority models |
| Stable `AuthorizationBackend` protocol | Default `AuthorizationBackend` implementation |
| Request/decision/query-constraint/obligation contracts | Policy compilation and database predicates |
| Deny-by-default and fail-closed behavior | FHIR Consent compilation and grant-management APIs |
| Stewardship/security metadata and protected audit hooks | Patient transparency APIs and policy packs |

The extension is separately packaged for modularity and future extraction, but it runs inside the EHRFire Django process, uses the EHRFire PostgreSQL database and participates in the same transactions. It is not a microservice and introduces no HTTP call between enforcement and decision evaluation.

Dependency direction is one way: `ehrfire-access` imports the stable EHRFire authorization contracts; EHRFire core does not import the concrete extension. Django settings select the backend explicitly:

```python
INSTALLED_APPS += ["ehrfire_access"]
EHRFIRE_AUTHORIZATION_BACKEND = "ehrfire_access.backend.AccessBackend"
```

All non-test environments must load an approved backend. If none is configured, EHRFire must fail startup or expose only health/metadata endpoints through a deny-all backend; it must never serve clinical data with authorization disabled. Tests cannot monkey-patch or bypass the policy-aware repository except in isolated unit fixtures.

`ehrfire-access` owns its Django migrations for `Principal`, `RoleAssignment`, `CareRelationship`, `AccessGrant`, `LegalAuthority`, `PolicySet`, `BreakGlassSession` and decision indexes. Core EHRFire continues to store the canonical FHIR `Consent`, `AuditEvent`, `Provenance` and clinical resources. The extension compiles Consent into enforcement data transactionally and retains links to the exact Consent and Provenance versions.

Keep generic enforcement and reference policies in `ehrfire-access`, making it an intended-public component alongside EHRFire. Put proprietary workflows, customer rules and jurisdiction-specific HiPerCare policy packs in `hipercare-access-policies`, which may extend but cannot bypass the generic engine.

### 11.2 Core authorization principles

- Authenticate every human, application and service through OIDC/OAuth or an approved workload-identity mechanism.
- Deny by default and grant the minimum actions, resources, purposes and duration required.
- Make EHRFire—not the frontend, BFF, identity provider or token—the final authorization enforcement point for clinical data.
- Apply the same policy to REST reads, searches, history, reference resolution, `_include`, `_revinclude`, operations, Bundles, exports, attachments, internal snapshots, admin tools and background jobs.
- Evaluate access using the exact resource instance and current request context, not only endpoint-level roles.
- Record the policy version, authority, grant and reason behind every consequential decision.
- Prefer resource- or clinically defined category-level segmentation. Element-level redaction is allowed only through tested profiles that preserve valid, clinically safe FHIR resources.
- Never reveal whether a hidden patient or resource exists when policy requires non-disclosure.

### 11.3 Patient access policy

The product baseline is that an authenticated, identity-proofed patient can read, search and export all records in which they are the subject, across custodians represented in EHRFire. An ordinary organization administrator, practitioner, patient grant or tenant policy cannot revoke this self-access entitlement.

The entitlement is still evaluated through the policy engine so that jurisdiction-mandated exceptions can be represented explicitly. Any exception must be narrowly scoped, carry a machine-readable legal/policy basis, expire or be reviewed, and appear in protected audit and patient-facing transparency workflows where disclosure of the exception is lawful. The product must not promise technically unconditional access before the launch jurisdiction's rules for minors, personal representatives, sealed records, third-party information and specially protected notes are approved.

Patient self-access permits:

- read, search, history and export;
- viewing custodianship, authorship, provenance and access history;
- granting, narrowing and prospectively revoking delegated access where the patient has authority;
- submitting patient-generated information;
- requesting an amendment and attaching a statement of disagreement.

Patient self-access does not permit:

- altering or deleting signed clinician-authored facts;
- impersonating an author or changing provenance;
- deleting records subject to clinical, legal, retention or safety obligations;
- revoking access that rests on an independent legal authority unless applicable policy permits it;
- silently invalidating copies already lawfully disclosed.

### 11.4 Combined authorization model

An access decision evaluates all of the following:

| Layer | Examples |
| --- | --- |
| RBAC | patient, practitioner, nurse, lab professional, claims reviewer, organization administrator, auditor, service account |
| ReBAC | self, personal representative, treating practitioner, care-team member, organization member, assigned lab, delegated record manager |
| ABAC | tenant, jurisdiction, resource type, patient compartment, custodian, author, encounter, status, time, location, assurance level and security labels |
| Consent/grant | grantee, permitted actions, data categories, purpose, period, restrictions, delegation and redisclosure conditions |
| Legal/policy basis | patient direction, treatment, payment, operations, contract, public-health duty, court order or another jurisdiction-defined authority |
| Request context | requested action, purpose of use, interactive/background mode, token scope, device/session risk and emergency context |

Roles establish the maximum kinds of actions a principal may perform; they never establish patient-record access by themselves. Relationships and grants identify the records to which those actions may apply. Attributes, security labels, purpose and legal policy further narrow the result.

For a practitioner acting through an organization, effective permission is the intersection of:

```text
patient grant or independent legal authority
∩ active organization membership and PractitionerRole
∩ assigned care/work relationship
∩ role action ceiling
∩ requested purpose of use
∩ resource sensitivity and policy
∩ time, tenant, jurisdiction and request context
```

A patient may grant access directly to a practitioner or to an organization. An organization grant enables access only for active members whose role and work assignment qualify. An organization cannot broaden the patient's grant, and a member leaving the organization or care team loses derived access immediately.

### 11.5 Grant and relationship model

Implement normalized, immutable-versioned authorization entities outside generated FHIR resource tables:

- `Principal`: human, organization, application, device or service identity;
- `PrincipalLink`: verified mapping to Patient, RelatedPerson, Practitioner, PractitionerRole and Organization;
- `RoleAssignment`: role, organization, jurisdiction, validity and assurance requirements;
- `CareRelationship`: patient, practitioner/organization, encounter/care team, relationship type, source and validity;
- `AccessGrant`: grantor, grantee, actions, data categories, purpose, period, delegation/redisclosure rules and status;
- `AccessGrantVersion`: immutable terms, evidence/signature reference, actor, reason and timestamp;
- `LegalAuthority`: authority independent of or constraining patient consent;
- `PolicySet`: versioned rules and jurisdiction/tenant overlay;
- `BreakGlassSession`: actor, patient, reason, approval/context, scope and expiry;
- `AccessDecisionRecord`: decision, policy version, matched authorities/grants, obligations and correlation ID.

Represent interoperable patient choices using a profiled FHIR R5 `Consent` resource, including grantor, grantee, purpose and period. Do not make raw `Consent` JSON the only enforcement database. Compile validated Consent plus organizational and jurisdictional policies into the normalized decision inputs, while preserving the original directive, signatures and Provenance.

Grants must be explicit and versioned. Avoid open-ended wildcard grants by default. The patient-facing grant flow should show the grantee, data categories, actions, purpose, expiry, downstream-sharing rule and consequences of revocation in plain language.

### 11.6 Action model and record integrity

Do not reduce permissions to `read` and `write`. At minimum distinguish:

- discover/search;
- read and vread/history;
- export/download;
- create/append;
- edit draft;
- correct/amend signed content;
- sign/finalize;
- share/disclose;
- manage grants/delegates;
- archive/logically delete;
- execute a clinical operation;
- break glass.

Default action boundaries:

| Actor | Default authority |
| --- | --- |
| Patient | Read/export own record, manage permitted grants, contribute patient-generated data and request amendments |
| Treating professional | Minimum-necessary clinical access for an active relationship and purpose; create/sign within professional role |
| Organization | Custodial and operational actions over records it manages, constrained by member role, purpose and legal basis |
| Laboratory | Access orders and relevant context; append/finalize its results; no unrelated-record access |
| Insurer/payer | Minimum-necessary payment/coverage data; no general clinical editing |
| Pipeline Service | Read approved snapshots and create proposals; never directly alter authoritative clinical records |
| Auditor/privacy officer | Protected audit/report access without ordinary clinical editing |

A finalized clinical assertion is amended by a new immutable version linked through Provenance. No patient, clinician, institution, administrator or automated process may rewrite history in place.

### 11.7 Policy decision and enforcement architecture

```mermaid
flowchart TD
    Request["Authenticated request"] --> PEP["EHRFire policy enforcement"]
    PEP --> PDP["Authorization decision engine"]
    PDP --> Facts["Roles, relationships, grants and legal policy"]
    PDP --> Metadata["Resource metadata and security labels"]
    PDP --> Decision["Permit, deny and obligations"]
    Decision --> PEP
    PEP --> Data["Authorized query or write"]
```

The decision engine returns a structured result containing:

- `permit` or `deny`;
- query constraints or the authorized resource set;
- permitted actions and data categories;
- masking/redaction obligations where valid;
- matched role, relationship, grant and legal-authority identifiers;
- policy version and machine-readable reason codes;
- audit, notification, retention or review obligations;
- decision and correlation identifiers.

List and search authorization must compile into database/search predicates. Fetching unauthorized rows and filtering them in application memory is prohibited. Direct unrestricted ORM use from API views is prohibited; all clinical reads and writes pass through an authorization-aware resource repository.

OAuth/SMART scopes are ceilings delegated to a client, not proof that the actor may access a specific record. Never embed the entire mutable permission graph into long-lived JWTs. Tokens carry stable identity, coarse scopes and context handles; EHRFire evaluates current grants, relationships, revocations and labels at request time.

### 11.8 Revocation, delegation and background work

- Revocation blocks future access promptly and invalidates affected sessions/refresh grants where feasible.
- Revocation is prospective; it does not silently delete lawfully retained clinical records or copies already disclosed.
- Delegation is non-transitive unless the patient and applicable policy explicitly allow further delegation.
- A grantee cannot delegate more actions, data, purposes or time than it received.
- Scheduled exports, Celery tasks and Pipeline steps reauthorize before reading each new snapshot or committing a result.
- Broker messages contain identifiers and authorization context references, never reusable broad permissions or unnecessary PHI.
- Consent and relationship changes emit versioned events; consumers are idempotent and fail closed when current authority cannot be confirmed.

### 11.9 Representatives, minors and shared decision-making

Personal representatives, guardians, caregivers and substitute decision-makers use their own identities; shared accounts are forbidden. Store the source, scope, jurisdiction, verification evidence, effective period and limitations of representative authority. Support multiple concurrent representatives and conflicts without merging their identities with the patient.

Age-of-majority transitions, emancipated-minor rules, dependent access, confidential adolescent care, patient incapacity and post-mortem access must be supplied by versioned jurisdiction policy packs. These policies are production blockers for affected use cases, not assumptions to leave to frontend behavior.

### 11.10 Break-glass access

Emergency access is a separate, high-friction action rather than a privileged role. It requires an authenticated eligible professional, declared patient, treatment purpose, reason, narrow scope and short expiry. Every use generates a protected `AuditEvent`, security/privacy review and notification where policy permits. Break-glass never permits silent data modification, grant management or bulk export.

### 11.11 Audit, provenance and patient transparency

Record immutable or append-only audit for:

- successful and denied clinical access decisions;
- searches, reads, history, exports and disclosures;
- resource creation, signing, amendment and logical deletion;
- grant creation, acceptance, narrowing, expiry and revocation;
- role, organization-membership, relationship and policy changes;
- break-glass requests and use;
- service and AI snapshot access.

Use FHIR `AuditEvent` for security/privacy events and `Provenance` for how resource versions came to be. Raw audit storage is restricted and tamper-evident; ordinary logs must remain PHI-safe. Provide patients with a comprehensible access/disclosure history derived from protected audit records without exposing security-sensitive internals or another person's protected information.

## 12. Pipeline Service integration

### Starting a run

1. The user requests analysis through the public API/BFF.
2. The Pipeline Service authorizes the requested pipeline capability.
3. It requests a minimum-necessary, version-pinned clinical snapshot from EHRFire.
4. It persists the run, resource/version references and snapshot hash.
5. After commit, it dispatches a Celery task containing identifiers only.
6. Workers execute restartable pipeline steps and store AI outputs as drafts.

Prefer retaining EHRFire resource/version references over duplicating entire patient histories. If reproducibility requires preserving a snapshot payload, encrypt it, record the purpose and retention policy, and minimize its contents.

### Completing a run

1. Pipeline output is validated into a structured HiPerCare result.
2. The result remains advisory and is marked `needs_review`.
3. A clinician accepts, edits or rejects it.
4. The Pipeline Service creates a `ProposedClinicalUpdate` referencing the clinician, provenance and input versions.
5. EHRFire rechecks authorization, stale inputs and FHIR/profile validity.
6. EHRFire creates the authoritative FHIR resource/version.
7. Both services retain the same correlation and provenance identifiers.

Suitable finalized FHIR resources may include `ClinicalImpression`, `RiskAssessment`, `DetectedIssue`, `ServiceRequest`, `CarePlan` or another profile selected for the actual use case. Do not force every internal AI result directly into a FHIR resource.

### Events

EHRFire outbox events should initially include:

- `EhrResourceCreated`
- `EhrResourceUpdated`
- `EhrResourceDeleted`
- `EncounterClosed`
- `DiagnosticResultAvailable`
- `ConsentChanged`

Pipeline events should include:

- `PipelineRunStarted`
- `PipelineRunCompleted`
- `ClinicalReviewRequired`
- `ClinicalRecommendationReviewed`

Event payloads contain identifiers, versions and classifications—not unnecessary PHI.

## 13. Development and deployment topology

Sugar-managed local development should run:

- EHRFire API;
- EHRFire PostgreSQL;
- Pipeline API;
- Pipeline PostgreSQL;
- Celery worker;
- RabbitMQ;
- React frontend;
- identity provider;
- object-storage emulator when needed;
- n8n only in the integration profile;
- observability services only in the relevant profile.

Use separate database users and credentials. If one PostgreSQL cluster or RabbitMQ cluster is shared locally, use separate databases/schemas and broker virtual hosts. Production deployment remains independently scalable.

EHRFire may later receive its own worker application for imports, terminology indexing and large Bundle processing. It must use EHRFire-specific queues and task contracts rather than importing Pipeline Celery tasks.

## 14. Testing strategy

### `pydantic-djmodel`

- unit tests for every IR node and mapping rule;
- property-based tests for constrained/optional/union types;
- recursive and cyclic graph tests;
- naming-collision tests;
- deterministic generation golden tests;
- unsupported-type diagnostic tests;
- Django system checks and migration generation tests;
- Pydantic-to-Django-to-Pydantic round trips;
- supported Python, Pydantic and Django version matrix.

### FHIR persistence

- official example resources and curated edge cases;
- primitive extension preservation;
- `value[x]` exclusivity;
- ordered repeating-element preservation;
- contained and external references;
- unresolved and versioned references;
- extension round trips;
- optimistic concurrency;
- history and logical deletion;
- transaction rollback on projection/snapshot mismatch;
- terminology and profile failures;
- schema regeneration drift.

### Security

- startup fails closed when no approved authorization backend is configured;
- every clinical API, admin and internal path is covered by an EHRFire core policy enforcement point;
- API code cannot bypass the authorization-aware repository through direct ORM access;
- `ehrfire-access` migrations and Consent projections remain transactionally consistent with EHRFire resources;
- cross-tenant read/write/search denial;
- patient self-read across multiple custodians;
- patient export and access-history visibility;
- patient amendment request without rewriting signed content;
- patient-compartment and instance-level access;
- direct practitioner grant and organization-level grant;
- active/inactive PractitionerRole and care-team relationships;
- organization member cannot exceed the patient grant or role ceiling;
- lab, payer and other purpose-limited access profiles;
- expired, narrowed and revoked consent/grants;
- non-transitive delegated access;
- personal-representative scope and expiry;
- jurisdiction exception and legal-authority precedence;
- purpose-of-use and security-label mismatch;
- break-glass eligibility, expiry, audit and review;
- service-account scopes;
- unauthorized reference traversal;
- unauthorized `_include`, `_revinclude`, Bundle, history and attachment access;
- database-level filtering of mixed authorized/unauthorized search results;
- denied categories/resources in clinical snapshots;
- revocation between task enqueue and execution;
- token remains valid while underlying grant is revoked;
- audit completeness and tamper resistance;
- patient-facing disclosure report privacy;
- PHI absence from ordinary logs and broker messages.

### Service integration

- EHRFire API contract tests consumed by Pipeline;
- stale snapshot detection before committing recommendations;
- worker retry and idempotency;
- outbox delivery and duplicate-event handling;
- clinician review and approved-update flow;
- EHRFire or Pipeline restart during execution;
- representative end-to-end clinical journeys.

## 15. Implementation milestones and task backlog

This section expands the earlier phase outline into evidence-based delivery tasks. Phase numbers are preserved as M00–M10. Evidence keys resolve to current source in §0.3, not to the unimplemented target paths. No task authorizes production data, external publication or model execution.

### 15.1 Milestone dashboard and dependency order

| Milestone | Status | Delivery outcome | Hard prerequisites / release gates |
| --- | --- | --- | --- |
| M00 / Phase 0 | `[IN_PROGRESS]` | Reconciled architecture, scope, policy contracts and inventory | D01–D08; accountable reviewers |
| M01 / Phase 1 | `[IN_PROGRESS]` | Generic synthetic MVP package/service foundations | D01/D02/D07; current license/boundary controls and usable toolchain; no production approval prerequisite |
| M02 / Phase 2 | `[IN_PROGRESS]` | Generic deterministic generator and bidirectional mappers | M00 mapping contract; M01 package/toolchain checks |
| M03 / Phase 3 | `[IN_PROGRESS]` | Reviewed R5 hybrid mapping and reproducible artifacts | M02; D05; official package integrity |
| M04 / Phase 4 | `[IN_PROGRESS]` | Policy-aware transactional persistence, history, references and events | M01 enforcement contracts; M03 for projections; M07 for access policy |
| M05 / Phase 5 | `[IN_PROGRESS]` | Approved resource/profile set for one non-AI encounter | D03–D05; M03/M04; terminology/profile evidence |
| M06 / Phase 6 | `[IN_PROGRESS]` | Versioned FHIR/internal API contracts and snapshots | M04/M05; M07 policy tests before any clinical exposure |
| M07 / Phase 7 | `[IN_PROGRESS]` | Access extension, patient governance and non-AI web vertical slice | D03/D04/D08; M01 contracts; M04–M06 integration |
| M08 / Phase 8 | `[IN_PROGRESS]` | Synthetic no-model lifecycle/review (E19); clinical integration/promotion blocked | M07 non-AI acceptance plus separate AI/use-case/provider approval for clinical/model activation |
| M09 / Phase 9 | `[IN_PROGRESS]` | Synthetic MVP hardening/evidence tools (E20); production acceptance open | Scope-specific M05–M08 evidence; D08 approvals |
| M10 / Phase 10 | `[IN_PROGRESS]` | Local extraction/release preparation (E21); publication deferred | D06 and explicit release decision before external actions; standalone/security/history review |

M01 enforcement contracts and M07 policy design start before new clinical endpoints. M04–M07 are integrated workstreams, not permission to postpone authorization until after an API ships. M03 can use synthetic fixtures before clinical content is selected, but cannot claim official conformance without integrity-pinned inputs and validator evidence. M08's synthetic client/run scaffolding is not blocked by model-provider selection; **clinical/model execution is**.

**Next executable work:** restore M01's declared toolchain/locks and independent installed-package acceptance when dependencies are available, then run maintained PostgreSQL guard/concurrency and two-database isolation cases on disposable infrastructure. Docker remains skipped at the user's request. In parallel with those runtime gates, finish bounded synthetic engineering gaps without inventing clinical policy; E22 closes the source gap in operator retry evidence. The user delegates reversible engineering defaults: record assumptions and alternatives as in ADR 0014. Production reviewers, client selection and state-specific policy do not block generic infrastructure, but actual clinical/model activation, identity/hosting commitments, conformance and publication retain separate gates.

### M00 / Phase 0 — Architecture decisions, scope and inventory

**Status:** `[IN_PROGRESS]` for the original full scope; engineering artifacts delivered and five clinical/release approval tasks deliberately deferred beyond the synthetic MVP. M01 foundation work may proceed now. Readiness is tracked in `docs/architecture/m00-readiness.toml`; `--require-complete` checks the original full scope, not permission to start MVP infrastructure. Deferred approvals are not marked done.

- [x] `[DONE]` **M00-T01** Inventory the local target/source gap, converter implementation/tests, current reference API, retained product state, workers, UI and infrastructure. Evidence: E01–E11 and §0; this is not a completed runtime review.
- [x] `[DONE]` **M00-T02** Locate the declared R5 `5.0.0` / `fhir.resources==8.3.0` pin, MIT provenance and accepted build-time/immutable-history decisions. Evidence: E01/E02/E10. Lock resolution and official integrity remain separate tasks.
- [x] `[DONE]` **M00-T03** Record D01/D02/D07 and the explicit current-to-target source, ownership, namespace, Django app/table, credential and retained-data migration design. Evidence: ADRs 0012/0013 and `docs/architecture/ehrfire-migration.md`. Architecture/design is recorded; actual source/schema moves are M01, not completed here.
- [ ] `[DEFERRED]` **M00-T04** Select and approve the first non-AI workflow, actors, exact required resources/profiles, exclusions and acceptance journeys; separately select later AI scope. Decision packet: `docs/architecture/clinical-scope-gates.md`. No workflow or clinical reviewer has been supplied; do not choose the historical dyspepsia proposal automatically. **MVP scope update:** Current stage is explicitly a generic non-production demonstration MVP for physicians/investors. First real workflow/profile selection is deferred until a concrete client/use case; synthetic demo journeys are not clinical activation.
- [ ] `[DEFERRED]` **M00-T05** Approve patient self-access, custodian/tenant identity, representatives/minors, sensitive categories, authority/consent conflicts, amendment/retention and emergency rules for named launch jurisdictions. Engineering requirements: `docs/architecture/authorization-v1.md` and the scope decision packet. Jurisdictions/policy approval remain missing. **MVP scope update:** US-first market intent is recorded; no state or nationwide clinical deployment is selected. Client-specific access/jurisdiction policies and reviewer sign-off are deferred, while generic policy hooks and tenant isolation proceed now.
- [ ] `[DEFERRED]` **M00-T06** Retain accepted lossless JSON/derived-projection authority and approve exact profiles/terminology, normalization/equality and reference policies and conformance claims. The engineering requirements are recorded in `docs/architecture/clinical-scope-gates.md`; exact inputs, official integrity and reviewer approval remain open. **MVP scope update:** Client-specific profile/terminology selection and conformance-claim approval are deferred. Generic R5 integrity acquisition, JSON preservation, generator and structural tests may proceed now without a conformance claim.
- [ ] `[DEFERRED]` **M00-T07** Deliver the versioned authorization technical specification covering DTOs/entities, actions, precedence/conflicts, query constraints, fail-closed obligations, Consent transactions, revocation/caches, REST interfaces and migration/test requirements. Evidence: `docs/architecture/authorization-v1.md`. The engineering draft exists; clinical/privacy/security approval is still required. **MVP scope update:** The engineering contract draft remains available for synthetic scaffolding. Clinical/legal policy acceptance is deferred until a concrete use case; backend-absence denial and generic authorization interfaces can be implemented now.
- [ ] `[DEFERRED]` **M00-T08** Classify candidate component visibility and preserve current licenses using the migration specification; obtain exact license/ownership decisions and named launch/release reviewers, hosting/identity/provider-PHI/broker approvals. Evidence: scope decision packet and open-decisions register. No production/publication approval has been invented. **MVP scope update:** Production reviewers, hosting/provider arrangements and public release decisions are deferred. Preserve current licenses/notices and private publication boundaries throughout MVP development; no release permission is implied.
- [x] `[DONE]` **M00-T09** Extend the engineering threat model, hazard log and data flows for two APIs, organizational grants, patient identity/access, snapshots, consent abuse, emergency access, prompt/document attacks and audit tampering. Evidence: `docs/threat-models/foundation.md`, `docs/clinical-safety/hazard-log.md`, `docs/data-flows/foundation.md`. Clinical risk acceptance remains an explicit gate, not a completed review.
- [x] `[DONE]` **M00-T10** Record confirmed supersessions in ADRs 0012/0013 and synchronize PLAN.md, AGENTS.md, README, implementation status, open safety decisions, licensing register and deployment runbook with accepted direction versus current source. Unapproved §16 policy topics remain pending; no runtime migration is claimed.

**Original full-scope exit evidence (deferred beyond MVP):** approved clinical/workflow/profile decisions and named reviewers, with consistent decision records. The current synthetic MVP foundation is allowed to proceed from the recorded architecture and engineering drafts; this does not close the deferred approval tasks or enable policy-dependent clinical endpoints.

### M01 / Phase 1 — Monorepo, service isolation and developer foundation

**Status:** `[IN_PROGRESS]` · **Depends on:** confirmed D01/D02/D07 and current license/boundary controls, not future D06 publication or clinical-launch approval. **Accountability:** platform and architecture; owners pending.

- [x] `[DONE]` **M01-T01** Retain the converter's local upstream provenance, authorship and MIT license, and EMRFire's existing Apache-2.0 LICENSE/NOTICE files. E01/E10 inspected; original Git history is not claimed to have been imported.
- [x] `[DONE]` **M01-T02** Perform the approved path/namespace migration into the §5 layout. EHRFire imports/workspaces/tests/CODEOWNERS/CI/Docker/env/docs now use the target paths; the frontend is outside Django. Original notices and Django app/table/migration identities are preserved. Evidence: E12 and the migration map; retained-data cutover is not claimed.
- [ ] `[VERIFY]` **M01-T03** Independently package EHRFire core/REST/reference project and private EHRFire/Pipeline compositions with separate PostgreSQL services, non-superuser owners, credentials, sessions and health/readiness contracts. Source/configuration and diagnostic composition/upgrade tests exist (E12). Exact-matrix standalone installation and actual two-database/negative-credential runtime tests remain blocked.
- [x] `[DONE]` **M01-T04** Create the independently packaged `extensions/ehrfire_access` app, metadata/config, owned initial migration, core protocol dependency and deny-only tests, plus the private empty policy-pack boundary. E12 records diagnostic tests; no clinical policy or public release license is approved. Combined installed-package acceptance remains T03/T13.
- [x] `[DONE]` **M01-T05** Define public core v1 principal/action/request, decision, query-constraint, obligation and `AuthorizationBackend` contracts. Settings selects the implementation without a core-to-extension/private import. Unknown versions/actions/restrictions and unhandled obligations deny; future clinical actions/handlers remain gated. Evidence: E12, core authorization package and negative tests.
- [ ] `[VERIFY]` **M01-T06** Implement default denial, startup rejection for malformed backend configuration, sanitized backend failures, mandatory repository context, membership/action ceilings, search constraints and transactional freshness checks. HTTP metadata/health remain nonclinical. Backend-removal, forged-context/repository-bypass and CI chart-import tests exist and diagnostics pass (E12); declared-matrix and PostgreSQL evidence remain open. Trusted Python/raw SQL is not sandboxed; full clinical policy/DB hardening remains M04/M07.
- [x] `[DONE]` **M01-T07** Add `publication/components.toml`, JSON schema, dependency-free validator and complete maintained-component inventory including shared packages and the moved UI. Enforce intended-public/private/undecided dependency direction and private JS package flags; disable automatic registry push/mirror/publication. Negative tests pass (E12). Existing MIT/Apache licenses remain; the new access extension license stays pending.
- [ ] `[IN_PROGRESS]` **M01-T08** Extend CI to cross-service/chart-ORM and extension import rules, R5-only imports, publication validation, current generator determinism and clean-copy extraction. Add an isolated public-wheel build/test job using only public inputs and declared dependencies. Static checks pass; wheel execution and exact-matrix jobs remain blocked (E12/E21). M02/M03 now supply diagnostic generated-artifact drift checks; accepted official-input regeneration remains gated (E13/E14), rather than absent source.
- [ ] `[IN_PROGRESS]` **M01-T09** Resolve and verify the declared dependency matrix, review/commit genuine locks and enable frozen CI/image installs. E24 confirms Python 3.14.6, uv 0.12.15, Node 24.21.0, pnpm 11.22.0 and both root locks present. The newly selected direct Conda runtime lacks Django/pytest/Pydantic/Ruff; dependencies must be explicitly installed there after reviewing the user's manifest change. Earlier `.venv` checks do not establish Conda installation. No resolution, install, version downgrade or lock rewrite was performed in E24; clean-install and frozen CI/image acceptance remain open.
- [ ] `[VERIFY]` **M01-T10** Adapt all five Sugar/Compose profiles for private EHRFire/Pipeline databases, separate application credentials/sessions, worker broker identity/vhost/queue and broker-only networking, same-origin routing and optional identity/n8n/observability. Five example renders and overlay isolation checks pass. Broker initialization, actual network/credential denial, image startup and recovery require Docker acceptance (E12).
- [x] `[DONE]` **M01-T11** Retain the thin Caddy edge: same-origin routing only, no clinical authorization or persistence and no custom BFF. `/api/*` reaches Pipeline; `/fhir/*` reaches EHRFire. Preserve backend session/CSRF controls with separate cookies/keys and private infrastructure. OIDC/PKCE remains a future identity integration, not an implemented feature. Evidence: edge config and deployment/architecture records; route runtime verification remains T13.
- [x] `[DONE]` **M01-T12** Replace unsafe integration/restore traps with a generated, collision-checked disposable project requiring `--disposable`; reject retained/external volumes, fixed names and writable host mounts, and ignore inherited application credentials. Guard tests pass. Fresh-role bootstrap and explicit operator migration/cutover commands are documented; no automatic production migrations or retained-data cleanup. Docker restore execution remains T13 (E12).
- [ ] `[BLOCKED]` **M01-T13** Run the complete pinned API/worker/frontend suites, migration/OpenAPI checks, independently installed public wheels and both private APIs/workers against clean PostgreSQL databases. E12 records passing local Ruff/static checks and alternate-version SQLite diagnostics, not exact-matrix acceptance. Frontend/tools, dependency/lock resolution, Docker socket, PostgreSQL concurrency, broker/health/restore and full declared-matrix acceptance remain unverified. Diagnostic Pipeline/worker suites and OpenAPI generation pass; the cookie security scheme is regenerated, with JSON types unchanged.
- [x] `[DONE]` **M01-T14** Separate developer bootstrap into read-only diagnosis, Python/web-scoped explicit resolution, locked installation, exclusive mode-0600 environment preparation and opt-in local service startup. Require explicit operator database migrations; preserve existing configuration, active Conda and retained data; filter ambient subprocess overrides and keep orchestration private. Standard-library positive/negative and fake-executable CLI tests pass (E23). This completes the workflow source/safety task, not the unavailable toolchain, lock-resolution, Docker or database acceptance in T09/T13. ADR 0015 records delegated assumptions and future alternatives.
- [x] `[DONE]` **M01-T15** Honor the confirmed Conda-native local workflow: verify the active owned `hipercare` prefix/interpreter, reject nested virtualenvs and conflicting targets, select explicit locked/inexact installs and enforce no-sync validation. Leave existing `.venv` and user inputs untouched, keep public packages/CI/standalone contexts independent, and document required-dependency replacement risks. ADR 0016 supersedes ADR 0015's local target; E24 validates guards without performing installation or closing T09/T13.

**Exit evidence:** independently starting APIs with tested credential/database isolation, non-bypassable deny-all contracts, reproducible installs, private publication controls, independently buildable/testable packages and validated safe local workflows. Passing current Compose rendering alone does not close this milestone.

### M02 / Phase 2 — Generic converter core and bidirectional mapping

**Status:** `[IN_PROGRESS]` — source implemented; exact-matrix/property/standalone acceptance open (E13). **Depends on:** M00 generic mapping direction, M01 package boundary; unresolved toolchain evidence remains explicit. **Accountability:** generator maintainers; owners pending.

On 2026-09-15 the user requested using Conda `hipercare`, skipping Docker work for now and proceeding to M02. Docker acceptance is deferred, not passed or permanently waived. Generic synthetic generator work does not require the deferred clinical decisions.

- [x] `[DONE]` **M02-T01** Run the original deterministic rendering, naming, overrides, unknown-type rejection, stable-write and manifest-diff regressions. All seven pass under the documented diagnostic environment; a subprocess verifies generation does not initialize Django. Lists now map relationally by default and explicit JSON uses tagged preservation (E13).
- [ ] `[VERIFY]` **M02-T02** Recursive type/model IR now records all §6.4 node categories, aliases/validation/serialization aliases, nullable/omitted fields, constraints, union alternatives/discriminators, external-value markers, source validators and normalized core-schema fingerprints. Unsupported inputs fail with model/field diagnostics. Local tests pass; approved-version matrix validation remains T10. Arbitrary Python model rules are source-validation contracts, not inferred SQL (E13).
- [x] `[DONE]` **M02-T03** Implement stable model/table/field/constraint naming, bounded hashed SQL identifiers, dependency-first traversal, named recursive/cyclic schema edges, case-insensitive model/child/field/attname/reverse-name collision diagnostics. Deterministic and mutually recursive graph tests pass; cyclic value instances are rejected (E13).
- [ ] `[VERIFY]` **M02-T04** Implement generic scalar/constraint/typed enum/literal/temporal/URI rendering, explicit Decimal precision, preserved defaults without executing source factories, protected owned component relations and ordered scalar/component child tables with ordinal uniqueness. Generated Django checks/migrations and SQLite tests pass; exact-matrix/native database behavior remains unverified (E13/T10).
- [x] `[DONE]` **M02-T05** Register versioned `default`, explicit `preserve`, and consumer mapping selectors. Unsupported strategies/implicit preservation and duplicate registration fail closed; custom field expressions require a consumer-owned runtime adapter. Generic code has no FHIR/profile/jurisdiction imports (E13).
- [ ] `[VERIFY]` **M02-T06** Add typed Pydantic ↔ persisted Django create/reconstruct helpers over static generated classes, tagged JSON v1 and trusted class registries. Preserve aliases, omission/nulls, order, union/enum identities and nested ownership; verify scalar projections, source schema freshness and Pydantic invariants, re-read before commit, and roll back failures. Twenty-five synthetic round trips plus negative checks pass; exact-matrix acceptance is T10. Updates, cleanup, authorization and concurrent snapshot isolation remain explicit consumer responsibilities (E13).
- [x] `[DONE]` **M02-T07** Emit manifest v3 with generator version/supplied commit, actual installed Python/Django/Pydantic versions, policy version, consumer-supplied metadata and source/core-schema/config/input/output/binding hashes. Unknown provenance is explicitly `null`/unavailable, never invented. No FHIR metadata policy or automatic v2 artifact migration is embedded (E13).
- [x] `[DONE]` **M02-T08** Add `inspect`, `generate`, `check`, `diff` and `schema` CLI commands, packaged configuration JSON Schema, deterministic 0/1/2 exit codes, unchanged-file preservation and stale source/manifest detection. CLI positive/negative tests pass (E13).
- [x] `[DONE]` **M02-T09** Diff relationships, constraints, type/policy/validator changes, renames, additions and removals. Emit deterministic classified review proposals; never guess/apply a migration or overwrite retained schema. Additive/destructive/ambiguous/data-migration and unchanged-input tests pass (E13).
- [ ] `[BLOCKED]` **M02-T10** Golden/schema/negative/property tests, generated checks/migrations, persisted round trips and a package-only wheel/sdist install-test script are implemented and wired into CI. Local result: 45 passed, one Hypothesis module skipped. Actual Hypothesis execution, the approved locked Python/Pydantic/Django matrix and clean standalone builds remain blocked on dependency acquisition; standalone `uv sync` failed registry DNS before any build. Diagnostic Django 6.0.5/pytest 9.0.3 are not the declared matrix. No Docker checks are attempted for this work, per user direction (E13).
**Exit evidence:** representative non-FHIR models generate byte-stable source/manifests/migration proposals and reconstruct correctly after database persistence. All mapping/diagnostic/property tests and standalone builds pass; no runtime model generation or hidden domain dependency.

### M03 / Phase 3 — Official R5 inputs and hybrid mapping profile

**Status:** `[IN_PROGRESS]` — bounded source/diagnostic artifacts exist; integrity/pinned/conformance acceptance remains open (E14). **Depends on:** M02 interfaces and generic R5 direction; D05 client/clinical profile choices remain deferred. **Accountability:** interoperability and generator integration; owners pending.

- [ ] `[BLOCKED]` **M03-T01** Bounded archive inspection, strict byte/hash/metadata/StructureDefinition verification, independently reviewed digest requirements and immutable content-addressed caching are implemented and tested using explicitly synthetic archives. Actual official archive and exact Python release-metadata requests fail DNS; the real `hl7.fhir.r5.core#5.0.0` lock remains `integrity: null`. Neither self-declared metadata nor a synthetic archive is accepted official evidence (E14).
- [ ] `[VERIFY]` **M03-T02** Add external `fhir_hybrid/1.0.0`, base Patient/Observation profile/resource allowlists, selected/residual field inventories, exact installed dependency/model-file/implementation hashes, and R4/R4B/STU3 import guards. No Python FHIR tree is vendored or endpoint activated. Exact 8.3.0/official-artifact acceptance remains open; checked-in metadata records actual diagnostic versions, not a downgrade (E14).
- [ ] `[VERIFY]` **M03-T03** Static projection DTO adaptation and mappers preserve aliases, source paths, selected owned components, ordered repetitions, absent/null distinctions, aligned primitive-extension arrays, partial dates and exact decimal/offset lexemes. Every accepted unselected field is explicitly inventoried in lossless residual JSON. Eight database round trips pass diagnostically; pinned/PostgreSQL acceptance remains T07/T08 (E14).
- [x] `[DONE]` **M03-T04** Implement dedicated Reference values/projections and complete validated-source inventory, including references in residual/contained fields. Preserve original text/identifier/path; classify relative, versioned-relative/absolute, absolute, logical, contained, URN and unresolved forms. All remain unresolved; no fetch, chart-target FK, implicit tenant inference or automatic resolution. Form/inventory/context tests pass; policy-aware resolution belongs to later repository work (E14).
- [x] `[DONE]` **M03-T05** Generate source-derived choice discriminators/value-presence flags and SQL exclusivity/coherence constraints for selected alternatives; retain extension-only choices and explicit Extension/primitive-extension/contained residuals. Preserve accepted passive-subset Narrative XHTML; reject active/XML-declaration content and preview only escaped text. Malicious-input and database-choice tests pass. This is narrower than full FHIR XHTML and does not claim conformance (E14).
- [ ] `[VERIFY]` **M03-T06** Replace the old JSON-fallback spike implementation with checked-in static Patient/Observation/selected-component models, manifest and create/read mappers. Wire fresh-generation `--diagnostic --check` into CI/full checks. Artifacts remain `accepted_inputs=false` and uninstalled in both backends; default strict generation/use rejects them. Accepted regeneration requires the actual archive and declared matrix. `ProjectionSnapshot` is only a test envelope, not a new chart (E14).
- [ ] `[VERIFY]` **M03-T07** Add synthetic/base-profile/hostile/golden tests for numbers, dates, aliases, primitives/extensions, contained/reference forms, choices, repetitions and exact persisted JSON round trips. Local result: 47 R5 tests pass, including generated checks/migrations, eight round trips, tenant/version denial and rollback. Actual official fixtures, locked/standalone/PostgreSQL execution remain open; no fake official fixture or validator evidence was committed (E14).
- [ ] `[IN_PROGRESS]` **M03-T08** Enforce projection/state/reference-inventory equivalence with the source snapshot; reject tampering, context drift and transactional disagreement. Deterministic regeneration and reviewed rename/schema-change proposals are tested. Actual approved-input regeneration, retained-data projection-schema upgrade migrations and exact official-validator evidence are still missing. No whole-FHIR, profile-conformance or clinical-readiness claim is made (E14).

**Exit evidence:** at least Patient and Observation pass lossless persisted round trips and deterministic generation from integrity-pinned inputs, with reviewed mapping exclusions and versioned artifacts. Current diagnostic SQLite results do not satisfy official/pinned/validator acceptance. M04 still owns integration with the existing authorized version/audit/outbox transaction; the experimental app must not be installed to bypass that work.

### M04 / Phase 4 — Transactional persistence kernel and durable events

**Status:** `[IN_PROGRESS]` · **Depends on:** M01 enforcement contracts, M03 projections, M07 policy integration. **Accountability:** EHRFire backend; owners pending.

- [ ] `[VERIFY]` **M04-T01** Retained uniqueness/history/hash/version behavior still passes diagnostic tests; additive PostgreSQL guards enforce monotonic append/current pointers in source. Actual PostgreSQL execution is outstanding (E15), not established by SQLite.
- [ ] `[VERIFY]` **M04-T02** Create replay/conflict, ETag update, content-free tombstones, retained-history upgrades and faults at each new mutation step have diagnostic coverage. PostgreSQL concurrency/commit evidence remains open; no retained database was reset or migrated (E15).
- [ ] `[IN_PROGRESS]` **M04-T03** New immutable version envelopes record FHIR release, native subject/security/profile/status/source assertions, asserting principal, operation/reason, policy revision and Provenance. Clinical authorship, custodian/steward, jurisdiction, legal authority/Consent, retention/hold and attestation are explicitly unassessed—not approvals. Full indexed stewardship/approved amendment/sign/restore semantics remain M07/client gates (E15).
- [ ] `[VERIFY]` **M04-T04** M01's mandatory authorization repository now owns a transaction-local scope, target read/vread decisions, final freshness checks and direct model-write guards. Consumers are prohibited from importing new storage/scope internals. The old tenant-only characterization is superseded. Trusted Python/raw SQL is not sandboxed; runtime-role and full policy-race acceptance remain open (E15).
- [ ] `[IN_PROGRESS]` **M04-T05** JSON/version, reference/search rows, internal Provenance, audit/hash evidence and outbox commit atomically with fault tests. A static-projection bridge performs tenant/version-bound equality checks and rejects missing/unaccepted inputs without diagnostic fallback; neither backend installs it. Actual approved projection/terminology/profile/Consent participation and retained projection upgrades remain blocked by M03/M07 acceptance (E15).
- [ ] `[VERIFY]` **M04-T06** Immutable `FhirReferenceIndex` stores original values, paths/forms and resolved-at-write target versions. Every local target requires read/vread policy; contained stays local, logical stays unresolved and external/URN resolution is denied. Active incoming references prevent deletion, including legacy unindexed sources. Hidden-target/revocation/history tests pass diagnostically; PostgreSQL race and full clinical traversal policy remain open (E15).
- [ ] `[IN_PROGRESS]` **M04-T07** `ehrfire.search/1.0.0` records bounded extraction; token absent-system semantics, constrained reference queries, unsupported modifier/OR/composite rejection and authorized ETag-bound atomic current-index repair have tests. Date matching remains exact stored lexemes, not full FHIR range semantics. Number/quantity/URI, official SearchParameter conformance and extraction upgrades need explicit semantics/evidence (E15).
- [ ] `[IN_PROGRESS]` **M04-T08** New versions/audits retain structurally checked internal R5 Provenance/AuditEvent snapshots and hash chains. Additive PostgreSQL UPDATE/DELETE, pointer and deferred mutation-evidence guards plus a read-only role/trigger checker exist. They have not run locally; current owner-role configuration is not runtime-role separation. Independent checkpoints/WORM retention, privileged-role acceptance and public FHIR export/access policy remain open (E15).
- [ ] `[IN_PROGRESS]` **M04-T09** Resource event v1 schema generation/strict validation/compatibility tests are implemented; envelopes contain opaque IDs, versions, classifications and time, never clinical JSON/logical IDs. `EncounterClosed`, `DiagnosticResultAvailable` and `ConsentChanged` remain deliberately unimplemented until their actual policy-controlled transitions exist (E15).
- [ ] `[IN_PROGRESS]` **M04-T10** EHR-owned bounded polling command, fenced leases, crash reclamation, retry/backoff/dead letters, aggregate monitoring, missing-event detection and atomic consumer receipts are implemented. E22 adds default-disabled tenant-administrator retry, exact episode/idempotency binding, original-actor/previous-state receipts, atomic reset and append-only guards; source diagnostics pass. There is no Pipeline task import or exactly-once claim. No network transport is selected/enabled: peer authentication/tenant binding, actual operator identity binding, supervision, alert routing, independent audit retention and actual end-to-end/PostgreSQL delivery still require acceptance (E15/E22). ADR 0014 records the delegated engineering default and future alternatives, not deployment or clinical approval.
- [ ] `[IN_PROGRESS]` **M04-T11** Diagnostic transaction rollback, lost-ack redelivery, stale-lease fencing, receipt conflicts and search rebuild rollback pass. PostgreSQL create/update/reference-delete/claim/guard/deferred-commit tests are maintained but skipped locally. Real process/network crash, database backup/recovery, accepted projection rebuild and policy/Consent-race evidence remain outstanding; Docker is skipped per request, not accepted (E15).

**Exit evidence:** not yet met. The bounded synthetic infrastructure above does not establish the required PostgreSQL lifecycle, accepted projections/Consent integration or live durable-delivery/recovery proof. Clinical activation still requires M07/M09 approvals. See E15 for commands and exact diagnostic/runtime distinctions.

### M05 / Phase 5 — Resource/profile support and the non-AI clinical model

**Status:** `[IN_PROGRESS]` · **Depends on:** D03–D05, M03/M04. **Accountability:** interoperability, backend and clinical reviewers; owners pending.

- [ ] `[IN_PROGRESS]` **M05-T01** Retained Patient/Encounter/Observation diagnostics now use the bounded profile registry and record validation evidence in new immutable versions. Existing authorization/search/API tests pass locally; accepted generated persistence, approved profiles/terminology and official conformance remain open. Current JSON validation is not full resource support (E16).
- [ ] `[IN_PROGRESS]` **M05-T02** RelatedPerson, Practitioner, PractitionerRole, Organization and Location now have synthetic policy-bound JSON persistence, version/replay/tombstone lifecycle, selected indexes and transactional audit/outbox. Additive migrations preserve retained identities. All new REST routes stay disabled; generated persistence, declared-matrix/PostgreSQL and official/profile acceptance remain open (E16).
- [ ] `[IN_PROGRESS]` **M05-T03** Appointment, EpisodeOfCare, Condition, AllergyIntolerance, Procedure and DocumentReference have offline structural validation and synthetic positive/negative fixtures. Repository and REST deny these types. D03 selects the actual encounter subset; persistence/search/profile/authorization/API matrix rows must pass before promotion (E16).
- [ ] `[IN_PROGRESS]` **M05-T04** Versioned bounded registry implements exact profiles, required presence, separate Must Support metadata, permitted extensions, two presence invariants and intersecting overlays. Composition-required profiles also cover contained resources. Unknown/incompatible claims deny writes. Official IG loading/FHIRPath/slicing, tenant-aware selection, approved overlays and official validator evidence remain open; this is not an IG validator (E16).
- [ ] `[IN_PROGRESS]` **M05-T05** Public terminology contracts require exact package/version/hash/license-review references and request-bound, expiring receipts. Required Coding checks preserve system/version/code/display/text; absent/failed/stale validation rolls back writes, including final precommit expiry. No actual provider, approved artifact/license evidence or evolving clinical value set is selected. Full clinical binding semantics remain open (E16).
- [ ] `[IN_PROGRESS]` **M05-T06** Immutable source/path/target-version indexes record bounded native patient-subject, custody/care, role and organization/location assertions with type/tenant/reference-policy checks and sealed hashes. These are not verified identities, compartments, care assignments or grants. Patient compartment policy, stewardship authority and extension-owned principal links remain M07/client work (E16).
- [ ] `[DEFERRED]` **M05-T07** Controlled patient contributions, drafts, signing/finalization, correction/amendment/disagreement and clinical archive workflows remain disabled pending D03/D04 and M07 actor/action/property semantics. Immutable versions/tombstones and native `status` assertions do not implement signatures or amendment authority. Preserve this requirement for the selected client workflow (E16).
- [ ] `[DEFERRED]` **M05-T08** DocumentReference is an offline candidate only; no attachment upload/download or Binary storage API exists. Authorized encrypted storage, integrity/scanning, retention, minimum-necessary access and attachment audit require the selected storage/identity/policy integration. No direct browser/provider/object-store access is added (E16).
- [ ] `[IN_PROGRESS]` **M05-T09** Public read-only inspection uses authorized read/vread/history with audit and returns minimum version/evidence metadata. The static `ehrfire_support` command queries no chart data; existing search maintenance requires UPDATE/ETag. No editable admin or impersonating CLI exists. Full operational UI, attachment inspection and deployment-identity integration remain open (E16).
- [x] `[DONE]` **M05-T10** Packaged/generated `resource-support.json` records all 28 §9 resource/base-profile rows across generation, JSON round trip, terminology/invariants, authorization, search, history, REST and official conformance. CI/local checks reject drift; all rows explicitly deny clinical readiness. This completes the inventory, not any unfinished support row or clinical activation (E16).

**Exit evidence:** not yet met. The target remains one approved non-AI encounter represented, validated, searched, versioned and audited with its identity/relationship context and all selected matrix rows passing. E16 records the delivered synthetic foundation and exact diagnostic limits; D03/D04/D05, accepted projections, official/terminology evidence, identity/clinical workflows and runtime acceptance remain open. No missing clinical choice prevents further generic MVP engineering.

### M06 / Phase 6 — FHIR contracts, internal snapshots and client APIs

**Status:** `[IN_PROGRESS]` — bounded synthetic source delivered, acceptance open (E17). **Depends on:** M04/M05 and M07 authorization before clinical exposure. **Accountability:** EHRFire API/contracts; owners pending.

- [ ] `[IN_PROGRESS]` **M06-T01** Retain canonical `/fhir/R5` with non-redirecting slash aliases; metadata reflects the original three REST types, bounded search/profile matrix, stable EHRFire engine identity and conditionally advertised Bundle experiment. Public OpenAPI v1 is generated. Approved deployment origins, clinical profiles and official capability conformance remain open (E17).
- [ ] `[VERIFY]` **M06-T02** Local synthetic CRUD/history/vread/replay/media/CSRF tests pass. Returned resources now overlay server `meta` without rewriting stored JSON; stale If-Match returns 412 and other conflicts remain 409. Declared dependency-matrix, PostgreSQL concurrency and selected-profile acceptance remain open (E17).
- [ ] `[IN_PROGRESS]` **M06-T03** Existing and new experimental interactions use the mandatory repository. Body-only POST search, bounded policy-rechecked cursors/history, safe unsupported-route errors, request limits, no-store responses and HTTP-log sanitization are implemented/tested. The custom search cursor is not full standard FHIR paging. Signed-content actions, full obligation semantics and all-profile conformance remain disabled/open (E17).
- [ ] `[IN_PROGRESS]` **M06-T04** Implement bounded default-disabled JSON batch/transaction handlers: per-entry policy, final group freshness, atomic rollback, dependency-ordered create URNs, ETag checks and existing create receipts. Independent batch outcomes are tested; cyclic/conditional/PATCH/dependent-batch interactions reject. No overall Bundle receipt or full FHIR transaction claim. PostgreSQL/official/recovery acceptance remains open (E17).
- [ ] `[IN_PROGRESS]` **M06-T05** Private `POST /internal/v1/clinical-snapshots` adapter and public core service bind a verified workload/delegated user context to tenant, patient/encounter, synthetic purpose, category and explicit version selection. Exact versions/hashes/authority evidence and fresh final checks are tested; browser edge denies the route. No authenticator/provider is shipped or selected. Clinical minimum-necessary/category/property policy and M07 identity/Consent integration remain open (E17).
- [ ] `[IN_PROGRESS]` **M06-T06** OpenAPI 3.1 v1, generated Python/TypeScript DTOs, packaged narrow validators and limits/error contracts are maintained with drift checks. Grant/transparency-query/amendment/proposed-update schemas are explicitly design-only: no endpoints, approved disclosure semantics, signed-content mutation or clinical activation. Those contracts require M07/client review and implementation (E17).
- [ ] `[VERIFY]` **M06-T07** Add intended-public Apache-2.0 `ehrfire-client` (Django-free, injected workload transport) and separate `@ehrfire/client` (same-origin browser read/search), both publication-disabled. Private Pipeline consumer and browser transport tests pass locally; web-app consumer tests are maintained but unrun. API tests validate real synthetic responses with the independent client. No chart ORM dependency or live adapter. Exact Node/pnpm lint/typecheck/build, standalone wheel installs and full declared-matrix consumer acceptance remain open (E17).
- [ ] `[IN_PROGRESS]` **M06-T08** Synthetic tests cover object/property/tenant/purpose denial, revocation, Bundle rollback, malformed/media/size errors, snapshot selection and unsupported includes/operations/export. Official R5/profile validator and artifacts, all declared-matrix and PostgreSQL race/recovery evidence remain missing. These diagnostics do not close conformance or clinical authorization acceptance (E17).

**Exit evidence:** not yet met. E17 records bounded source and diagnostic results, not a complete FHIR server, workload identity integration or clinical release. Generated contract freshness passes locally; official conformance, exact dependency/runtime evidence and M07 minimum-necessary identity/policy acceptance remain open. No clinical route is activated merely because its handler exists.

### M07 / Phase 7 — Access engine, patient governance and non-AI web slice

**Status:** `[IN_PROGRESS]` — bounded synthetic governance source and separate web simulation delivered (E18); clinical/runtime acceptance open. **Depends on:** D03/D04/D08, M01 contracts and M04–M06 integration. **Accountability:** access/backend, frontend, security/privacy and clinical safety; owners pending.

#### M07A — Identity, authorization and governance

- [ ] `[IN_PROGRESS]` **M07-T01** Add immutable, expiring Principal/PrincipalLink evidence and trusted provisioner hooks, with fresh account/membership/link checks and no body/header identity grant. No actual proofing, OIDC/OAuth/workload verifier, lifecycle/termination integration or assurance provider is selected. Keep browser CSRF/session and mobile PKCE requirements; clinical identity integration remains D04/D08 work (E18).
- [ ] `[VERIFY]` **M07-T02** Implement the named extension entities, immutable AccessGrantVersion, exact authorized version bindings, authority revision and protected decision/change records. Add migrations 0002–0004 with retained tenant identities and PostgreSQL UPDATE/DELETE guards. Combined graph/migration-drift diagnostics pass in disposable SQLite; actual PostgreSQL/role/retained-data upgrade acceptance remains open (E18).
- [ ] `[IN_PROGRESS]` **M07-T03** Synthetic read backend intersects exact pinned policy, purpose, fresh identity/role, explicit direct/organization grant, scoped organization role and care assignment. Role-only access denies; labeled/unmarked resource admission denies; security-sensitive new versions inherit no permit. Real legal precedence, obligation/redaction handlers and clinical ABAC remain unimplemented/default-denied (E18).
- [ ] `[IN_PROGRESS]` **M07-T04** Core authorization v1.1 adds bounded exact version UUID predicates for SQL reads/vread/history/search and target reference resolution/search. The unchanged repository/group boundary covers REST/Bundles/snapshots and current checks. Unsupported include/export/attachment/operation paths remain denied. Full selected-profile/all-path and PostgreSQL race evidence remain open (E18).
- [ ] `[IN_PROGRESS]` **M07-T05** Same-tenant, explicitly provisioned synthetic patient self-read/search/history has a path independent of revocable practitioner grants. This is not real patient proofing, a complete compartment/cross-custodian entitlement or an export API. Jurisdiction exceptions and approved D04 self-access policy remain deferred; no admin role becomes self-access authority (E18).
- [ ] `[IN_PROGRESS]` **M07-T06** Domain services implement explicit pending/accepted grants, narrowing, expiry, terminal revocation and stale-version rejection with immutable terms/hash chains. Direct and organization paths intersect separate authority facts; no transitive delegation or wildcard scope. These are trusted Python boundaries, not authenticated public grant APIs. Independent legal authority, real patient consent/evidence and client integration remain open (E18).
- [ ] `[DEFERRED]` **M07-T07** Canonical profiled R5 Consent, Provenance-linked transactional compilation and policy-conflict resolution remain disabled. Synthetic grant records must not be labelled Consent or used to infer jurisdictional authority. Implement after the selected clinical profile/identity/authority semantics are approved; bounded grant transactions are not a substitute (E18).
- [ ] `[IN_PROGRESS]` **M07-T08** No permit cache: current reads/retries and final repository-group checks re-evaluate roles, links, membership, assignment, grant expiry/revocation and exact policy revision. Decisions expire within ten seconds; any changed authority epoch invalidates them. Synthetic revocation/rollback tests pass. Identity-provider session invalidation and real queued-work/concurrent revocation acceptance remain open (E18).
- [ ] `[DEFERRED]` **M07-T09** Separate representative/service identities can be recorded, but the engine grants neither representative nor guardian access. Approved evidence/conflict, age/majority/incapacity/post-mortem and jurisdiction transitions are absent and must arrive through exact reviewed packs, never inferred from a RelatedPerson field (E18).
- [ ] `[IN_PROGRESS]` **M07-T10** The synthetic engine permits only separately listed read/vread/history/search actions; create/update/delete, clinical operations, export and grant administration through chart permissions deny. New versions need fresh admission; labeled resources deny rather than being unsafely redacted. Signing/amendment/contribution and property-redaction profiles remain deferred, not implemented by FHIR status values (E18).
- [ ] `[DEFERRED]` **M07-T11** BreakGlassSession records review-required evidence only and cannot grant permissions. Eligibility, reasons, expiry, notifications, review and constrained emergency policy remain unimplemented pending approved use-case/authority rules. No administrator/emergency override was added (E18).
- [ ] `[IN_PROGRESS]` **M07-T12** Add immutable, chained, content-free authority-change and decision records plus ORM/SQL guard source and integrity checks. Successful repository decisions commit with access audit; standalone denied evaluations can record safely, but decisions inside aborted transactions roll back. Durable denial sinks, independent checkpoints, FHIR AuditEvent mapping/export and patient-safe transparency remain open; no misleading patient audit export is provided (E18).
- [ ] `[IN_PROGRESS]` **M07-T13** Private registry retains an empty runtime selection and a separately selectable exact synthetic read pack using public hooks. Public extension imports no private rules. Unknown/version/hash drift and production/staging usage deny. No clinical/legal rules are added to country packs; approved jurisdiction/customer packs remain D04/client work (E18).
- [ ] `[IN_PROGRESS]` **M07-T14** Add synthetic direct/organization/role-only/self-read, exact-version/mixed-result SQL, property-label, reference, tenant, stale/revoked/expired authority, grant scope/immutability and rollback tests. Unsupported representative/service/emergency/legal paths deny. Full §14 matrix, durable deny audit, real credentials, PostgreSQL tamper/concurrency/race and approved redaction evidence remain open (E18).

#### M07B — User-facing non-AI workflow and acceptance

- [ ] `[IN_PROGRESS]` **M07-T15** Add `/demo/governance` to the separate React service, using generated design-only grant types and fixed invented records. It illustrates perspectives, explicit terms, acceptance/revocation, stale-state conflicts and local history with no HTTP/data persistence. It is not authenticated clinical lookup/edit/sign/amend/history or a server-policy integration; those remain gated on actual identity/clinical APIs (E18).
- [ ] `[IN_PROGRESS]` **M07-T16** The simulation explicitly labels every action non-authoritative, keeps self-preview separate from delegated preview, and includes no real PHI input, export, narrative HTML or analytics. Patient transparency/representatives/contributions/amendment journeys and real organization workflows remain unimplemented; local demo history is never presented as an audit log (E18).
- [ ] `[IN_PROGRESS]` **M07-T17** Maintain reducer/consumer tests and accessible semantic controls, focus styling and live status text. Four direct Node simulation checks pass diagnostically; full declared Node/pnpm/Vitest, browser accessibility, human-factors, approved encounter E2E and restart acceptance were not run (E18).
- [ ] `[DECISION]` **M07-T18** Review a future approved non-AI workflow's evidence with accountable product, privacy/security and clinical-safety reviewers. This remains a deferred clinical checkpoint, not a prerequisite to generic synthetic engineering or approval to enable AI.
- [ ] `[DEFERRED]` **M07-T19** Select later mobile clinical work after the non-AI web workflow is validated. Expo/shared contracts/tokens and offline-PHI-disabled defaults remain; clinical notifications/storage require separate evidence.

**Exit evidence:** not yet met. E18 records synthetic infrastructure and an explicitly disconnected simulation. §19.1's real non-AI checkpoint, approved identity/Consent/clinical action semantics, full security/human-factors/runtime matrix and reviewer acceptance remain open. Default deployments still expose no enabled clinical workflow and M09 still owns production release.

### M08 / Phase 8 — Pipeline lifecycle and reviewed clinical proposals

**Status:** `[IN_PROGRESS]` — synthetic no-model source and diagnostic evidence implemented (E19); clinical/model activation remains `[BLOCKED]`. **Depends on:** M01 service ownership, M06 contracts, M07 acceptance and separate AI approval. **Accountability:** Pipeline/AI, API, clinical safety and security; owners pending.

- [ ] `[VERIFY]` **M08-T01** Port the E05 PostgreSQL `AsyncJob` lifecycle and E06 non-HTTP HiperHealth boundary into the approved private Pipeline structure. Retain identifier-only RabbitMQ messages, bounded retries/cancellation, private queues and no authoritative Celery result backend; re-run lifecycle/isolation tests after migration. **Implementation:** E19 re-runs the private Pipeline/worker diagnostics and adds durable intents, live claim authorization, task-type binding and lease fencing. Declared-matrix/PostgreSQL/RabbitMQ/container acceptance is still open.
- [ ] `[IN_PROGRESS]` **M08-T02** Implement versioned pipeline definitions, plugins/SDK, safety profiles, runs and restartable steps with durable PostgreSQL state. Define idempotency, allowed plugin capabilities, input/output contracts, execution allowlists and provenance; shared packages contain no EHRFire ORM entities. **Implementation:** E19 implements the isolated private SDK with exact definition/safety/input/output contracts, a single no-I/O allowlisted plugin and durable definition/run/restartable-step source. Broader plugin capabilities and accepted PostgreSQL/runtime evidence remain open; no dynamic clinical plugin is enabled.
- [ ] `[IN_PROGRESS]` **M08-T03** Integrate the generated EHRFire client and minimum-necessary snapshots; pin input resource versions/hash, requesting clinician, purpose and decision/grant/authority references. Prefer references over duplicated charts; any retained snapshot requires approved encryption/retention. **Implementation:** E19 adds a generated-client adapter that freshly resolves short-lived delegated context and returns only exact version/hash/actor/purpose/authority references. No live resolver/transport, retained snapshot or run integration is enabled; the demonstration uses a fixed invented fixture.
- [ ] `[IN_PROGRESS]` **M08-T04** Reauthorize before each snapshot, step data read, retry and proposed update. Keep broker tasks to opaque job/tenant/correlation IDs and look up authorization context through an approved interface, not a transferable permission token or PHI payload. **Implementation:** E19 reauthorizes local synthetic actor/tenant/run policy at enqueue, claim, step/result access, retry and review, and resolves snapshot authority on every helper call. Real clinical delegation/snapshot/step/proposal authorization and M07 acceptance remain open.
- [ ] `[VERIFY]` **M08-T05** Close the post-commit dispatch gap with durable reconciliation/outbox handling; add lease/recovery, duplicate and delayed delivery, poison-job and bounded retry tests. E05's `transaction.on_commit` publishing is not proof of crash-safe dispatch. **Implementation:** E19 commits delivery intents with jobs, implements bounded leased reconciliation/recovery, duplicate/delayed delivery fencing, poison-job limits and explicit legacy adoption. Diagnostic fault tests pass; operator scheduling, PostgreSQL locks and actual broker/process restart/recovery remain unverified.
- [x] `[DONE]` **M08-T06** Implement a synthetic no-model pipeline first, returning versioned structured drafts marked `needs_review`. Add draft validation, model/prompt/plugin/policy versions, input hashes, evidence references and safe failure outcomes; never persist hidden reasoning. **Implementation:** E19 implements the fixed no-model checklist pipeline, strict versioned needs_review draft and explicit null model/prompt versions, with hashes/plugin/policy/validator/evidence provenance. This completed synthetic task neither enables nor proves AI execution.
- [ ] `[IN_PROGRESS]` **M08-T07** Add clinician accept/edit/reject APIs and React review UI with object/property/tenant policy, immutable decisions, no self-approval by workers and review-time reauthorization. Existing review-state model validation does not provide this workflow. **Implementation:** E19 adds CSRF-protected, owner/tenant/property/revision-bound synthetic accept/edit/reject APIs and separate React review/simulation routes. Decisions are immutable and replay-safe; edits are fixed codes, not clinical text. Verified clinician identity, real clinical review policy and actual browser/human-factors validation remain open.
- [ ] `[IN_PROGRESS]` **M08-T08** Define and implement idempotent `ProposedClinicalUpdate` submission/promotion: EHRFire verifies clinician action, current authority, stale input/current versions, FHIR/profile/terminology validity and approved resource mapping before its own transaction commits a new version. Pipeline/AI never writes EHRFire tables. **Implementation:** E19 creates idempotent immutable blocked proposal intents after explicit synthetic accept/edit and exposes only a deny-all promotion boundary. There is no approved resource mapping or EHRFire submission/promotion route; stale clinical input/current-version checks, clinical validation and actual chart promotion remain gated.
- [ ] `[IN_PROGRESS]` **M08-T09** Correlate both services' versioned resource/run/review/Consent/relationship events, audit and Provenance; implement idempotent consumers and revocation invalidation. Events contain identifiers/versions/classifications, not chart/prompt/result content. **Implementation:** E19 adds identifier-only versioned run/review events, correlated audit and idempotent tenant-bound invalidation receipts. Source authentication, cross-service dependency mapping/transport, Consent/relationship subscriptions and official Provenance semantics remain open.
- [ ] `[IN_PROGRESS]` **M08-T10** Test snapshot denial, stale proposal rejection, duplicate acceptance, revoke-after-enqueue, service/API/worker restart, partial failure and replay across the synthetic end-to-end review/promotion flow. Confirm no unrestricted DB credentials or chart mutation path exists in plugins/workers. **Implementation:** E19 tests synthetic snapshot denials, stale/duplicate review, revoke-after-enqueue, partial-step/draft commit recovery, old-dispatch fencing and replay. PostgreSQL concurrency/guards are selected CI tests but unexecuted locally; full live service/broker recovery and authorized EHR promotion cannot be claimed.
- [ ] `[DECISION]` **M08-T11** Approve the actual AI intended use, HiperHealth stages/pipeline versions, resource mapping, model/provider terms, minimum data, retention and provider-PHI policy; complete clinical evaluation, prompt/document attack tests, monitoring, rollout and kill-switch review. Historical scope/pins do not authorize model calls.
- [ ] `[BLOCKED]` **M08-T12** Enable and evaluate one approved model-backed workflow only after T11, M07 and applicable privacy/safety/operational gates pass. Current worker has no registered clinical task; keep model execution and provider PHI denied until explicitly approved.

**Exit evidence:** the synthetic review/promotion/recovery path passes first; the full §19.2 AI checkpoint closes only with independent use-case approval and successful model-backed evaluation. A synthetic no-model run must never be reported as AI execution.

### M09 / Phase 9 — Selected expansion, operations and production hardening

**Status:** `[IN_PROGRESS]` — generic synthetic MVP hardening implemented (E20); production acceptance is not met. **Depends on:** selected workflow evidence from M05–M08 and D08 for clinical/production activation, not generic MVP infrastructure. **Accountability:** platform, security/privacy, interoperability, clinical safety and release; owners pending.

- [ ] `[DEFERRED]` **M09-T01** If required by an approved use case, implement ServiceRequest, DiagnosticReport, Specimen and ImagingStudy references with the complete resource/profile support matrix, diagnostic provenance and result events. Do not add types solely because the Python package contains them. **Implementation/scope:** No client/use case or diagnostic-resource expansion is selected; these resources remain unexposed.
- [ ] `[DEFERRED]` **M09-T02** If selected, implement Medication, MedicationRequest, MedicationStatement and CarePlan with approved profiles/terminology/action rules. Storage support does not activate prescribing, ordering or autonomous treatment; these remain separately gated. **Implementation/scope:** No medication/care workflow is selected; no prescribing, ordering or treatment is enabled.
- [ ] `[DEFERRED]` **M09-T03** Expand number/quantity/URI/composite search, selected modifiers/chaining/includes and Bundle behavior only with extraction/indexing/query authorization, limits, performance and conformance tests. Keep undeclared operations disabled. **Implementation/scope:** Existing bounded synthetic interactions remain unchanged; no additional search/Bundle operation is selected.
- [ ] `[DEFERRED]` **M09-T04** Add selected import/export/terminology/indexing workers through EHRFire-owned task/API contracts, or approved adapters; define source mapping, version conversion, reconciliation, quotas and authorized attachment/export delivery. Reauthorize long-running work and protect private egress. **Implementation/scope:** No import/export/terminology/index worker or adapter is selected; private egress and clinical data transfer remain disabled.
- [ ] `[IN_PROGRESS]` **M09-T05** Implement deployment-grade TLS/OIDC/workload credentials, least-privilege DB/object roles, encryption/key rotation, secret injection, session/termination controls, request/rate/size limits and PHI-safe observability. Test EHRFire/Pipeline credential and network non-interchangeability. **Implementation/scope:** E20 adds independently reusable Apache-2.0 `ehrfire-security`, service-bound DB session fences/termination evidence, absolute lifetimes, bounded body/target/rate controls, safe framework HTTP logging and deployment configuration checks. EHRFire/Pipeline use separate service identities and additive tables in their own databases. Actual OIDC/workload credentials, TLS/cache topology, network separation, roles, encryption/rotation and retained migration acceptance remain open; LocMem is per-process, not global DoS protection.
- [ ] `[IN_PROGRESS]` **M09-T06** Validate production RabbitMQ queues/vhosts/TLS/failure domains, delivery limits, dead letters, reconciliation, backpressure and worker concurrency. Preserve private identifier-only Celery delivery; Beat/Flower remain opt-in and private, and temporary control/event queues must remain exclusive. **Implementation/scope:** E20 enforces tenant-locked pending-job admission for creation/manual retry, preserves idempotent replay and adds a private read-only aggregate operations command. M08 reconciliation remains operator-scheduled; real RabbitMQ TLS/ACL/topology/dead-letter/failure/concurrency evidence is not executed.
- [ ] `[IN_PROGRESS]` **M09-T07** Run load/capacity and denial-of-service tests for policy-filtered search, snapshots, writes, references, projection growth, event lag and audit throughput; define approved SLOs/alerts from measured evidence rather than invented targets. **Implementation/scope:** E20 records a bounded 20-sample sequential in-memory SQLite/eager synthetic run/review probe and HTTP-body guard microbenchmark, plus negative body/rate/capacity tests. These are not live clinical search/snapshot, PostgreSQL, multi-worker or DoS load results; no production SLO/alert threshold is approved.
- [ ] `[IN_PROGRESS]` **M09-T08** Prove encrypted backups/restores, retention/holds, disaster recovery and reconciliation across both databases, object content, versions, audit, outboxes and pipeline runs. Document approved RPO/RTO and operator-run migration/rollback rehearsals; never discard stored data to fix migration failures. **Implementation/scope:** Private `operations-kit` validates complete synthetic inventory components, a shared recorded barrier, logical counts/hashes and actual artifact bytes without restoring, decrypting or modifying data. Matching inventories explicitly do not verify encryption, database restore, quiescence or RPO/RTO. Real encrypted drills, logical collectors, retention/holds and operator migration/rollback rehearsals remain open.
- [ ] `[IN_PROGRESS]` **M09-T09** Complete vulnerability/dependency/license scans, SBOMs, digest-pinned builds, supported-version review, supply-chain controls, independent security testing and unresolved-hazard review. Existing security/build workflows are scaffolding, not evidence of passing target-service reviews. **Implementation/scope:** E20 inventories local distribution metadata, lock availability and base-image digests; the offline readiness command always exits unapproved and cannot turn file presence into scan/SBOM/signature/release evidence. Dependency resolution, supported-version review, real scans, resolved SBOMs, digest-pinned builds and independent review remain open.
- [ ] `[IN_PROGRESS]` **M09-T10** Complete launch-jurisdiction profile/policy packs, patient-rights/accessibility/human-factors checks, incident response, audit review, support/escalation, monitoring and training runbooks for the selected workflow. Identity-only country packs are insufficient. **Implementation/scope:** The M09 operations runbook documents synthetic limits, session cutover/termination, private aggregate monitoring, reconciliation, capacity/recovery evidence and incident/release handoffs. No state-specific rules, patient-rights policy, production training or accessibility/human-factors approval is invented; those remain client/workflow decisions.
- [ ] `[VERIFY]` **M09-T11** Re-run all applicable workspace, standalone, migration, client/schema drift, official FHIR, PostgreSQL, broker, end-to-end, image/health and recovery checks with retained redacted evidence. Most target tests must first be added; existing scripts/CI do not constitute a release pass. **Implementation/scope:** E20 records executed Python/Node diagnostics, disposable SQLite migration/drift checks, generated API/client freshness and boundary/publication validation. Declared locks/runtime, clean standalone install, official FHIR, PostgreSQL, live broker, browser/accessibility/E2E, images/health and encrypted recovery remain unverified. Docker was explicitly skipped; no retained database was migrated or deleted.
- [ ] `[DECISION]` **M09-T12** Obtain named clinical, legal/privacy, security, identity, hosting, third-party licensing and release sign-offs; approve rollout/rollback and permitted capabilities/data/provider use. A non-AI release need not wait for M08 or optional publication, but cannot bypass its own applicable gates.
- [ ] `[DEFERRED]` **M09-T13** Activate n8n, CDS Hooks, SMART/external EHRs, legacy FHIR adapters, XML, inpatient or prescribing workflows only through separately approved use cases and license/conformance/security review. Keep n8n private, inactive/credential-free in source, and barred from direct DB/clinical pipeline execution.

**Exit evidence:** not met. E20 delivers generic synthetic hardening and bounded diagnostics, not a production-readiness pass. The checklist must pass for the explicitly selected non-AI or AI scope and jurisdiction, with named release approval and tested recovery/rollback. Optional expansion resources, integrations and mobile do not silently become launch prerequisites. No production decision is needed merely to continue the non-production MVP.

### M10 / Phase 10 — Optional extraction and publication

**Status:** `[IN_PROGRESS]` — local preparation implemented (E21); actual extraction/publication release remains `[DEFERRED]`. **Depends on:** D06, useful component maturity and explicit publication approval before any external release, not local tooling/documentation. **Accountability:** component owners, release/security and license reviewers; owners pending.

- [ ] `[DECISION]` **M10-T01** Select EHRFire, the generic access extension, the converter, some combination or none for publication; freeze only approved candidates and record ownership, license/contributor policy, trademark/name/package/domain clearance and destination. Preserve current MIT/Apache-2.0 obligations. **Implementation/scope:** Four private local evaluation profiles exercise isolation; they do not select/freeze a public release. Ownership, access license, contributor/support/security contacts, name/package/domain clearance and destinations remain unapproved. No current remote archive/ownership state was queried.
- [ ] `[IN_PROGRESS]` **M10-T02** Complete component READMEs, changelogs, ownership/security/contribution/support docs, release metadata and standalone build/test commands. Remove/generalize private policy/config/dependency assumptions through public interfaces, not by stripping required notices or provenance. **Implementation/scope:** E21 adds component changelogs and ownership/security/contribution/support/release documentation, a public standalone/migration guide and explicit build/test commands. The browser client now owns its TypeScript config/dependency instead of extending private root config. Actual named maintainers, public support/contributor commitments and reviewed release metadata remain gates; licenses/notices are unchanged.
- [ ] `[IN_PROGRESS]` **M10-T03** Generate clean candidate repositories using the publication manifest; inspect complete source/history/commit messages/binaries and scan secrets, PHI, private prompts/customer data and third-party dependencies. Current extraction smoke checks are only a starting point. **Implementation/scope:** E21 replaces recursive tree copying with explicit allowlists, most-specific component ownership, preflight source/notice/dependency checks and new mode-0700 local copies. Deterministic manifests and exact copy verification detect drift, unsafe links/paths and unlisted bytes. No Git objects/messages/history or remote repositories are generated; heuristics are not complete secret/PHI/private-source review or independent dependency scanning.
- [ ] `[VERIFY]` **M10-T04** Verify standalone package/image/frontend builds, combined core/access migrations, generation/round-trip tests, supply-chain scans and supported versions using only declared dependencies and no private services/indexes. **Implementation/scope:** E21 runs copied public-only source tests, combined disposable SQLite migrations/drift, generated-contract checks and browser-client transport diagnostics without private Python imports. Updated standalone runners declare clean wheel/client verification with public registries and ambient credential/config refusal. An offline wheel/sdist build could not resolve uncached hatchling; exact locks/builds/installed-wheel, official FHIR/PostgreSQL/image/frontend and supply-chain acceptance remain open. Docker is skipped.
- [ ] `[DEFERRED]` **M10-T05** Reconfirm upstream ownership/archive state and unarchive `pydantic-djmodel` only after its release approval; create EHRFire/access repositories or distribution packages only for approved candidates. No external push/mirror/synchronization is authorized by this plan.
- [ ] `[DEFERRED]` **M10-T06** Publish reviewed signed/tagged releases with licenses/notices, reproducible artifacts, documentation and security/support policies after explicit approval; retain private policy packs, infrastructure, web/mobile product and Pipeline code privately.
- [ ] `[IN_PROGRESS]` **M10-T07** Decide post-extraction canonical ownership and contribution flow per component. If the external repository becomes authoritative, switch the private monorepo to pinned packages/images or a reviewed sync mechanism only after parity/upgrade tests pass; document migration and release responsibilities. **Implementation/scope:** The release worksheet records the private monorepo as canonical, contributions through maintained source, and explicit parity/pins/upgrade/rollback/security responsibilities required for a future cutover. No external repository becomes authoritative, no sync is enabled and no private consumer dependency is switched without that later decision.

**Exit evidence:** not met. E21 proves bounded local source-copy/diagnostic properties, not an independently verified release. Only approved components may later be released with reviewed data/code/history, licenses, builds and generation/authorization/FHIR evidence. Actual publication remains deferred and does not block product delivery; the private monorepo stays canonical.

## 16. Architecture decision register

M00-T03–T10 own this register. `ADR-xx` identifies a backlog topic, not an existing ADR filename/number. `[DONE]` means the narrow constraint is already recorded in the cited accepted ADR or maintained generator policy, not that every implementation using it is complete. Architecture/identity/runtime decisions are accepted in ADRs 0012/0013. The detailed access, clinical, jurisdiction and conformance policy topics still require explicit approval.

- [x] `[DONE]` **ADR-01** EHRFire and Pipeline are separate backend deployments composed from reusable packages; frontends deploy separately. ADR 0012.
- [x] `[DONE]` **ADR-02** EHRFire is the canonical project name; the source namespace migration remains M01. ADR 0012.
- [ ] `[DECISION]` **ADR-03** HiPerCare does not adopt Marley or GNU Health; EHRFire and the surrounding services are purpose-built components.
- [x] `[DONE]` **ADR-04** EHRFire owns canonical clinical state and authorization; the private Pipeline service owns product/run/job state, AI drafts and review. ADR 0012.
- [x] `[DONE]` **ADR-05** FHIR R5 `5.0.0` is the canonical and only supported release for the initial implementation. Evidence: ADR 0010; dependency/official integrity verification remains M03.
- [x] `[DONE]` **ADR-06** R4, R4B and STU3 support is out of scope; adding another FHIR release requires a future architecture decision. Evidence: ADR 0010; R5-only CI expansion remains M01/M03.
- [x] `[DONE]` **ADR-07** `fhir.resources` is a structural contract, not the complete validation system. Evidence: ADR 0010 official-definition/replaceable-model boundary; profile implementation remains M05.
- [x] `[DONE]` **ADR-08** generated Django code is build-time output committed to the repository. Evidence: ADR 0010; complete checked-in R5 generation remains M02/M03.
- [ ] `[DECISION]` **ADR-09** immutable JSON versions and relational current-state projections are written atomically.
- [ ] `[DECISION]` **ADR-10** FHIR `Reference` is not mapped directly to a relational foreign key.
- [x] `[DONE]` **ADR-11** unsupported converter constructs fail explicitly. Evidence: ADR 0010 and the E01 explicit-strategy generator policy; complete mapping coverage remains M02.
- [x] `[DONE]` **ADR-12** Deployed EHRFire and Pipeline backends never share databases, clinical ORM models or credentials; private EHR extensions compose public packages inside the EHR process. ADR 0012.
- [x] `[DONE]` **ADR-13** Celery delivers/executes approved Pipeline work while PostgreSQL owns durable job state; AI remains a restricted non-HTTP worker. ADRs 0009/0012; no clinical task is activated.
- [x] `[DONE]` **ADR-14** AI output requires clinician review before EHRFire promotion. Evidence: ADR 0003 and ADR 0010 clinician-review constraints; actual promotion remains M08.
- [x] `[DONE]` **ADR-15** All components remain independently packaged subprojects of one private canonical monorepo until reviewed extraction. ADR 0012.
- [x] `[DONE]` **ADR-16** Intended-public describes candidate visibility, not publication permission or a change to existing license obligations. ADR 0012.
- [x] `[DONE]` **ADR-17** EHRFire and the generic converter remain independently buildable/extractable without private imports; actual migrations/build evidence remain M01/M10. ADR 0012.
- [x] `[DONE]` **ADR-18** Public extraction/publication is optional and explicitly release-gated; it does not block internal package reuse. ADR 0012.
- [ ] `[DECISION]` **ADR-19** authorization combines RBAC, ReBAC, ABAC, patient consent/grants, legal authority and FHIR security labels.
- [ ] `[DECISION]` **ADR-20** patient self-read is a protected baseline entitlement; exceptions require explicit jurisdiction policy, reason and audit.
- [ ] `[DECISION]` **ADR-21** subject, author, custodian, steward and legal authority are distinct; the ambiguous field `owner` is not used for authorization.
- [ ] `[DECISION]` **ADR-22** an organization grant is narrowed by active membership, PractitionerRole, work relationship, purpose and resource policy.
- [ ] `[DECISION]` **ADR-23** patient consent is one possible authority and does not erase independent legal obligations or custodial duties.
- [ ] `[DECISION]` **ADR-24** FHIR R5 `Consent` is the interoperable representation, while normalized versioned entities provide enforcement inputs.
- [ ] `[DECISION]` **ADR-25** OAuth/SMART scopes are access ceilings, not instance-level authorization decisions.
- [ ] `[DECISION]` **ADR-26** every clinical data path uses the same EHRFire policy enforcement layer and authorization-aware repository.
- [ ] `[DECISION]` **ADR-27** signed clinical assertions are amended through new versions and Provenance, never overwritten in place.
- [ ] `[DECISION]` **ADR-28** EHRFire core owns non-bypassable enforcement contracts; `ehrfire-access` provides the concrete in-process authorization backend.
- [ ] `[DECISION]` **ADR-29** `ehrfire-access` is separately packaged but shares the EHRFire process, database and transaction boundary; it is not a microservice.
- [ ] `[DECISION]` **ADR-30** `ehrfire-access` is mandatory in production and EHRFire fails closed when no approved authorization backend is loaded.
- [ ] `[DECISION]` **ADR-31** generic access logic is an intended-public component; proprietary and jurisdiction-specific rules live in private `hipercare-access-policies` packages.

## 17. Explicit non-goals for the first release

- Supporting every FHIR resource.
- Supporting every SearchParameter or operation.
- Claiming full FHIR conformance before conformance testing.
- Supporting any FHIR release other than R5 `5.0.0`.
- Adopting Marley, GNU Health or another complete EHR/ERP healthcare codebase as EHRFire's foundation.
- Treating base FHIR resources as sufficient clinical implementation profiles.
- Building a terminology server from scratch.
- Using generated Django models as public API serializers.
- Editing generated model code manually.
- Running model generation in production startup.
- Allowing arbitrary database access from pipeline plugins.
- Allowing AI to directly create prescriptions, diagnoses or orders.
- Using n8n as the clinical workflow runtime.

## 18. Primary risks and controls

| Risk | Control |
| --- | --- |
| FHIR schema creates thousands of fragile relational entities | Generate only selected resources; use hybrid mapping and explicit JSON preservation |
| Pydantic validation mistaken for full FHIR/profile validation | Separate profile, invariant and terminology validation |
| Generated schema changes unexpectedly after dependency updates | Exact pins, manifest hashes, golden tests and CI drift checks |
| Data lost in Pydantic/Django conversion | Atomic immutable snapshots and bidirectional round-trip tests |
| FHIR references bypass tenant or patient policy | Preserve references, resolve through authorized repository only |
| Search leaks cross-tenant data | Apply policy constraints in database/search query plans |
| Authorization extension is disabled or bypassed | Keep enforcement in EHRFire core, fail startup/deny all without a backend and prohibit direct clinical ORM paths |
| Core becomes coupled to one policy implementation | Define stable core contracts and load the concrete extension through configuration |
| Access extension becomes coupled to private HiPerCare rules | Keep generic engine and models in `ehrfire-access`; load private policy packs only through documented hooks |
| Core and extension migrations become inconsistent | Test the combined migration graph and write Consent/projection changes transactionally |
| RBAC role grants access to every patient | Require a valid patient/care/organization relationship or other legal authority plus ABAC evaluation |
| Patient grant to an organization becomes broad employee access | Intersect the grant with active membership, role, assignment, purpose and sensitivity policy |
| Revoked access remains usable through tokens or queued jobs | Evaluate current grants at access time, revoke sessions where feasible and reauthorize background work |
| `owner` conflates patient rights and record custody | Store subject, author, custodian, steward, source and legal authority separately |
| Fine-grained redaction produces invalid or misleading FHIR | Prefer whole-resource/category segmentation; permit element redaction only through validated profiles |
| Patient access promise conflicts with jurisdictional exceptions | Use a protected baseline plus narrowly scoped, reviewed and audited jurisdiction policies |
| Patient edits compromise clinical integrity | Separate patient-generated data and amendment requests from signed clinician assertions |
| Audit logs become a secondary PHI leak | Use restricted tamper-evident audit storage and PHI-safe operational logs |
| Pipeline becomes coupled to Django models | Versioned EHRFire API/client contracts only |
| AI draft becomes clinical fact automatically | Explicit proposal, human review and EHRFire promotion command |
| Intended-public code becomes coupled to private product packages | Enforce dependency directions and standalone builds in CI |
| Private code, data or history is exposed during extraction | Reviewed candidate repository, history inspection and secret/data scans before publishing |
| License or ownership is ambiguous at publication time | Track provenance now; complete license and contributor-policy review at the publication gate |
| Archived converter cannot receive changes | Author unarchives the upstream repository when the package is approved for publication |
| Legacy FHIR models are imported accidentally | Permit only R5 root imports and enforce the rule in CI |

## 19. Vertical-slice acceptance checkpoints

**Current MVP is not the clinical acceptance slice below.** Its purpose is a clearly labeled, synthetic demonstration of the reusable architecture and product direction for physicians/investors. Simulated or unimplemented features must be labeled honestly; do not imply diagnosis/treatment functionality, real AI execution, FHIR conformance or production readiness. The clinical/AI checkpoints remain the later roadmap, not prerequisites for generic MVP infrastructure.

**Overall status: `[BLOCKED]` for the full clinical/AI slice.** The earlier definition combined generator work, clinical storage, patient governance, production identity and live AI into a single “first milestone.” Track the non-AI and AI checkpoints separately so source reuse cannot be mistaken for clinical completion. D03 must confirm the release scope; this separation preserves the existing non-AI-first safety gate and does not remove the original acceptance requirements.

### 19.1 Non-AI technical checkpoint — M07 exit

All applicable selected-resource checks below must pass before accepting the non-AI technical slice. Production activation additionally requires M09 approval; no model execution is required or authorized here.

- [ ] `[IN_PROGRESS]` Deterministic generation, lossless persisted round trips, profiles/terminology and tested repository lifecycle for Patient, Organization, Practitioner, Encounter and Observation (M02–M05); extend to any other D03-selected resource.
- [ ] `[IN_PROGRESS]` CRUD/search/history/vread, version preconditions, replay, atomic audit/Provenance/outbox and PostgreSQL restart/concurrency/recovery evidence (M04/M06); E15/E16 record local SQLite diagnostics, not PostgreSQL acceptance.
- [ ] `[IN_PROGRESS]` Synthetic access facts/read policy, exact-version SQL predicates and default-denial tests exist (E18). Approved identity, full object/property/tenant/purpose semantics and same-transaction canonical Consent enforcement remain M01-T05/T06 and M07-T01–T14 work.
- [ ] `[IN_PROGRESS]` Same-tenant synthetic self-read, bounded grants/revocation and organization intersections exist (E18). Real self-access/export/transparency, representative/jurisdiction and emergency semantics remain M07-T05–T14; no implicit cross-tenant entitlement.
- [ ] `[TODO]` Subject/author/custodian/steward/source/authority provenance and safe patient contribution/amendment/signing behavior preserving immutable history (M04-T03/T08, M05-T07).
- [ ] `[TODO]` A complete synthetic clinician encounter and patient-governance journey in React with accessibility/human-factors and end-to-end authorization evidence (M07-T15–T17).
- [ ] `[TODO]` Standalone build/test evidence, frozen dependency inputs, safe deployment/migration procedures and reviewer acceptance for this bounded checkpoint (M01, M07-T18). Runtime approval is separate from code presence.

### 19.2 Full reviewed Pipeline/AI checkpoint — original acceptance criteria

The original 23 criteria remain tracked below. Synthetic no-model execution can prove contracts and review mechanics, but cannot close the actual clinical-analysis/model evaluation criterion. Every unchecked requirement remains open; original numbering is retained as `VS-01`–`VS-23` for traceability.

- [ ] `[IN_PROGRESS]` **VS-01** Patient, Organization, Practitioner, Encounter and Observation models are generated deterministically from pinned R5 `fhir.resources` models. M02/M03/M05; only unaccepted diagnostic Patient/Observation artifacts exist, uninstalled in both backends.
- [ ] `[TODO]` **VS-02** Representative official and approved HiPerCare-profile examples round-trip without loss through generated persistence and reconstruction. M03-T07/T08, M05-T04/T05.
- [ ] `[IN_PROGRESS]` **VS-03** EHRFire creates, reads, updates, searches, versions and audits those resources. E16 adds five synthetic repository types to the original three; REST still exposes only the original experiment. Accepted generation, policy/conformance and runtime evidence remain open.
- [ ] `[VERIFY]` **VS-04** ETags prevent stale updates. E15/E16 record bounded diagnostic tests; declared-matrix/PostgreSQL concurrency and all selected-resource acceptance remain M04-T02/M06-T02 work.
- [ ] `[IN_PROGRESS]` **VS-05** Tenant and patient authorization tests deny unauthorized reads, writes, searches and reference traversal. E18 adds synthetic object/version/tenant/grant/role/assignment/purpose checks; full clinical property and concurrency enforcement remains M07-T14.
- [ ] `[IN_PROGRESS]` **VS-06** Pipeline has an isolated version-pinned snapshot client and reference-only delegated-context helper (E17/E19), not a live authorized workload integration. Authenticator/clinical policy and the Pipeline execution path remain M06-T05, M07 and M08-T03/T04.
- [ ] `[BLOCKED]` **VS-07** Celery executes the approved clinical analysis using identifier-only messages. M08-T11/T12 and all prior activation gates; no clinical task is currently registered.
- [ ] `[IN_PROGRESS]` **VS-08** The AI result is stored as an unsigned structured draft. E19 implements a strict synthetic no-model draft with explicit null model/prompt provenance; no AI execution is claimed. M08-T06 is delivered for the synthetic scope, while T12 remains blocked.
- [ ] `[IN_PROGRESS]` **VS-09** E19 adds immutable owner-authorized synthetic accept/edit/reject API and React source. Verified clinician identity, clinical policy and browser acceptance remain M08-T07.
- [ ] `[IN_PROGRESS]` **VS-10** An accepted proposal creates a new authoritative EHRFire version only after EHRFire-side reauthorization, current-version checks and validation. M08-T08; E19 implements only blocked proposal intents, not promotion.
- [ ] `[IN_PROGRESS]` **VS-11** Audit/Provenance link input versions, pipeline, plugins, model, policy and clinician decision across services. M04-T08, M08-T09; E19 has local identifier-only events/receipts, not live cross-service provenance.
- [ ] `[IN_PROGRESS]` **VS-12** API or worker restart/retry does not corrupt clinical resources or pipeline runs, lose durable delivery, or duplicate promotion. M04-T10/T11, M08-T05/T10. E19 demonstrates local intent/lease/step replay mechanics; live recovery/promotion acceptance remains open.
- [ ] `[TODO]` **VS-13** EHRFire, `ehrfire-access` and `pydantic-djmodel` pass independent builds/tests without private imports. M01-T08/T13; current extraction smoke checks are not this evidence.
- [x] `[DONE]` **VS-14** Public repository/package publication is not required for the technical milestone. This is a scope constraint (§5.3/M10), not a completed software feature or release approval.
- [ ] `[TODO]` **VS-15** Patients can read/export supported records across the approved represented-custodian model and view comprehensible access history. D04, M07-T05/T12/T16.
- [ ] `[IN_PROGRESS]` **VS-16** Synthetic domain services implement time-/purpose-limited direct/organization grants and revocation (E18), with a disconnected illustrative UI. Authenticated patient authority and real client/API journeys remain M07-T06/T08/T16.
- [ ] `[IN_PROGRESS]` **VS-17** Synthetic organization reads intersect explicit grant, active membership/scoped role/assignment, purpose and exact version (E18). Approved workforce proofing, real resource policy and full runtime matrix remain M07-T03/T14.
- [ ] `[IN_PROGRESS]` **VS-18** Synthetic retries and final grouped reads lose authority after revocation (E18). E19 additionally denies synthetic revoked queued jobs/reviews. Actual valid-token/snapshot integration and race evidence remain M07-T08, M08-T04/T10.
- [ ] `[TODO]` **VS-19** Patient-generated information and amendment requests cannot overwrite signed clinician-authored history. M05-T07, M07-T10/T17.
- [ ] `[TODO]` **VS-20** Every supported version records subject, author/source, custodian/steward, legal authority and Provenance where applicable. M04-T03/T08.
- [ ] `[TODO]` **VS-21** Break-glass is narrow, expiring, audited and reviewable under approved policy. M07-T11/T14.
- [ ] `[TODO]` **VS-22** EHRFire serves no clinical data without `ehrfire-access` or another explicitly approved backend. M01-T05/T06, M07-T04/T14; existing tenant membership checks do not satisfy this requirement.
- [ ] `[TODO]` **VS-23** FHIR Consent and extension enforcement projections are version-linked and transactionally consistent. M04-T05, M07-T07/T14.

## 20. Reference baseline

- [`fhir.resources` repository](https://github.com/nazrulworld/fhir.resources): Pydantic v2 resource package and R5 root-model behavior.
- [`fhir.resources` package release](https://pypi.org/project/fhir.resources/): initial package pin `8.3.0`; FHIR specification version `5.0.0` remains a separate manifest field.
- [`pydantic-djmodel` repository](https://github.com/osl-incubator/pydantic-djmodel): original MIT-licensed converter and archived upstream status.
- [Local dependency policy](docs/adr/0013-latest-compatible-dependency-policy.md): selected Django 6/Python 3.14 baseline, latest-compatible evaluation and evidence-based pins; verify official release metadata during each dependency update.
- [FHIR R5 RESTful API](https://hl7.org/fhir/R5/http.html): resource interactions, versioning and concurrency semantics.
- [FHIR R5 data exchange patterns](https://hl7.org/fhir/R5/exchanging.html): version-specific reads, history, transactions and exchange patterns.
- [FHIR R5 Security](https://hl7.org/fhir/R5/security.html): authentication, authorization, RBAC/ABAC inputs, access-path coverage and audit guidance.
- [FHIR R5 Consent](https://hl7.org/fhir/R5/consent.html): patient/grantor choices, grantees, purposes, periods and computable consent provisions.
- [FHIR R5 Security Labels](https://hl7.org/fhir/R5/security-labels.html): confidentiality, sensitivity, purpose, integrity and break-glass labels.
- [FHIR R5 AuditEvent](https://hl7.org/fhir/R5/auditevent.html): security/privacy events and accounting of access and disclosure.
- [FHIR R5 Provenance](https://hl7.org/fhir/R5/provenance.html): authorship and the origin of resource versions.
- [NIST SP 800-162](https://csrc.nist.gov/pubs/sp/800/162/upd2/final): ABAC decisions over subject, object, operation and environment attributes.
- [SMART App Launch scopes](https://hl7.org/fhir/smart-app-launch/scopes-and-launch-context.html): delegated client scopes constrained by underlying user/system policy.
