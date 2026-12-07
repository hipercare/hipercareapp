# PLAN.md implementation status

Updated: 2026-09-16. Source and local diagnostics are not production acceptance.

## M00 — engineering scope settled; clinical/release choices deferred

ADRs 0012/0013 select backend-only reusable EHRFire packages, isolated private
EHRFire/Pipeline compositions, separate frontends and Django 6/Python 3.14 with
newest-compatible dependency evaluation. M00-T01/T02/T03/T09/T10 are delivered.
T04–T08 remain deliberately deferred clinical/policy/conformance/release decisions,
not approved or required before generic synthetic MVP work. The current goal is
a demonstration for physicians/investors and client/use-case discovery; US-first
market intent does not select a state or establish nationwide clinical readiness.

## M01 — source foundation implemented; acceptance incomplete

- `projects/ehrfire`: independently packaged Apache-2.0 R5/core/REST/reference
  backend. No frontend, private imports or Node build is needed for its packages.
- The standalone React shell and Apache notices are maintained in [OpenCareStack EHRFire](https://github.com/opencarestack/ehrfire).
- `extensions/ehrfire_access`: intended-public authorization app with an owned
  migration namespace and default-denied backend; M07 adds synthetic governance.
  Exact release license remains open.
- `extensions/hipercare_access_policies`: empty runtime registry and a separately
  selectable synthetic evaluation pack; no clinical/legal rules.
- `services/ehrfire`: thin private EHR composition, own database/credentials and
  session names; it does not install Pipeline/product ORM apps.
- `services/pipeline/api`: relocated product identity/organizations/capabilities,
  identity-only country packs, audit, PostgreSQL-authoritative AsyncJob and draft
  state. `hipercare` / `hipercare_core` and existing migrations/contracts persist.
- `services/pipeline/worker`: restricted non-HTTP Celery/HiperHealth runtime; no
  enabled clinical/model task, chart credentials or default provider egress.
- `publication/components.toml`: full maintained-component classification,
  validated dependency direction and no publication/mirroring permissions.
- Five Compose/Sugar profiles declare two separate PostgreSQL services, separate
  non-superuser app owners/session keys, and a dedicated worker broker user/vhost.
  The edge routes `/api/*` to Pipeline and `/fhir/*` to EHRFire. Production
  OIDC/PKCE and live authenticated snapshot/proposal integration are not implemented;
  M06 adds a default-denied snapshot adapter without a selected authenticator.
- Integration/restore scripts now require explicit disposable-test creation and
  never select existing/operator projects or inherited application credentials.
  Image publication is disabled; isolated backend wheel CI is defined, not proven.

## Retained bounded kernel and generator

The bounded synthetic R5 kernel retains immutable JSON resource versions,
content/profile hashes, hashed create idempotency, optimistic ETag updates and
logical-deletion tombstones, selected token/string/date/reference search indexes,
same-tenant/contained reference validation and payload-free audit/outbox rows.
Patient, Encounter and Observation retain experimental REST handlers; M05 adds
five synthetic repository types without exposing new REST routes. M04 adds an EHR-owned
polling dispatcher (no transport selected), internal Provenance/AuditEvent evidence
and policy-bound reference indexing. There is no conformance/production claim.

Public core now owns authorization v1.1 contracts and repository enforcement:
default denial, backend-error sanitization, mandatory context/action/tenant and
membership ceilings, constraints before search limit/count, freshness recheck
and transaction-bound access audit. No shipped backend permits clinical access.
Only an explicitly configured development/test synthetic engine can permit exact
read versions; default compositions still deny. Test seed backends are excluded
from wheels. Import checks forbid consumer
chart ORM and cross-service EHR access; this is not a sandbox for hostile Python
or raw SQL. Full obligations, Consent/grants, revocation races, policy-aware
clinical reference traversal and tamper-resistant database roles remain later work.
M04 implements bounded local-reference decision checks and unverified PostgreSQL guard SQL.

Source relocation preserves `emrfire_tenancy` / `emrfire_fhir_store`, existing
Django migrations, table/constraint/index names and stored deletion identifiers.
An additive optional-JSON-field migration fixes valid empty profiles/tombstones;
no retained database was migrated or deleted. See the migration/cutover runbook.

The generic MIT `pydantic-djmodel` retains upstream commit
`cec272907a07baf66d1341fa91fa9dd8acb9043a` and its original license/provenance.
M02 now adds recursive graph/relationship compilation, registered preservation
policies, static create/reconstruct adapters, CLI/schema, manifest v3 and review
proposals. M03 adds uninstalled diagnostic R5 projections; approved/active integration remains open. No runtime model generation or
automatic production migration is introduced.

## M02 — generator source delivered; acceptance incomplete

The generic compiler emits native scalars, protected component relationships and
ordered scalar/component child tables. Its IR retains aliases, omission,
constraints, unions/discriminators, recursion/external markers and source/core
schema provenance. Explicit registered policies select typed JSON preservation.
The optional mapper validates static bindings, writes new graphs atomically and
reconstructs them with source validation and preservation/projection checks.
It does not provide authorization, updates, cleanup or concurrent snapshots.

The CLI supports inspect/generate/check/diff/schema and review-only migration
proposals. Package-only wheel/sdist CI is defined without Docker. Local result:
**45 passed, one Hypothesis module skipped**, including generated Django checks,
initial migration/drift checks and 25 persisted synthetic round trips in disposable
SQLite. This uses Conda `hipercare`'s Python 3.14.6 with diagnostic local libraries,
not a resolved dependency environment. Hypothesis, the declared locked matrix and
clean standalone installation remain open after registry DNS failure. See
[M02 evidence](validation/m02-generator.md). Docker is explicitly skipped for now
at the user's request, not marked accepted. No retained application data changed.

## M03 — bounded hybrid experiment, not accepted/active projections

An external `fhir_hybrid/1.0.0` policy now maps selected Patient/Observation data
into static scalar/component/ordered tables and explicitly preserves unselected
wire JSON. It retains primitive metadata, exact decimal/date lexemes and reference
inventories without resolving targets. Choice fields have SQL checks; Narrative
input uses a passive subset and previews are escaped text only.

Generated models/manifest and fresh-generation checks are maintained, with actual
**diagnostic**, not accepted, fingerprints. A tenant/version-bound test adapter
checks reconstructed projections against source snapshots and rolls back any
mismatch. No backend installs the generated app and the canonical chart is unchanged.
Strict archive/cache tools exist, but registry DNS still prevents the actual
artifact/exact dependency acquisition. The official lock remains unresolved.

[M03 evidence](validation/m03-r5-hybrid.md): **47 R5 tests pass**, including eight
persisted round trips and generated SQLite migrations; retained EHR API diagnostics
pass 28 tests with two PostgreSQL skips. Official artifacts/fixtures/validator,
accepted regeneration, actual upgrade and locked/PostgreSQL/standalone evidence
remain open. M04 must integrate projections into existing authorized resource,
history, audit and outbox transactions. No FHIR conformance or clinical claim follows.

## M04 — transactional infrastructure advanced; milestone acceptance open

New version envelopes retain source assertions and explicit unassessed stewardship
fields, not invented authorship/Consent/retention policy. Internal R5 Provenance
and AuditEvent snapshots link immutable version IDs. Version and per-tenant audit
hash chains detect changes but need independent checkpoints to resist privileged
rewrites. Legacy rows are not rewritten or retrospectively attested.

The mandatory repository has transaction-local source/target policy decisions,
final freshness checks, direct-write guards and strengthened import boundaries.
Reference evidence is path/version-bound; active referring resources block target
deletion, including retained sources without indexes. Search repair requires
UPDATE permission/current ETag and commits its derived indexes/audit atomically.
The accepted-input projection bridge is fail-closed and remains uninstalled.

Resource event v1 is packaged/generated with compatibility checks. The EHR-owned
polling dispatcher supports fenced leases, bounded retries, dead letters, aggregate
health, missing-event detection and consumer-local transactional receipts. It is
not a Pipeline Celery task or an enabled network integration. A reviewed transport,
workload identity and actual end-to-end acceptance are still required.

[Evidence and limitations](validation/m04-kernel.md) distinguish local diagnostics
from unexecuted PostgreSQL guards/roles/races/recovery, official projection inputs,
clinical/Consent policy, independent retention and live delivery. M04 remains
**IN_PROGRESS**, and no retained database or Docker runtime was touched.

## M05 — synthetic resource/profile foundation; acceptance incomplete

RelatedPerson, Practitioner, PractitionerRole, Organization and Location now use
the existing authorized JSON repository with immutable versions, replay/ETags,
tombstones, selected searches and atomic audit/outbox. All five REST routes stay
disabled even under a test permit policy. Appointment, EpisodeOfCare, Condition,
AllergyIntolerance, Procedure and DocumentReference have offline positive/negative
structure fixtures only; neither repository nor REST enables them.

Versioned bounded profile rules distinguish required presence from Must Support,
reject unknown/incompatible claims and intersect constraints. Composition-owned
required profiles also apply to contained resources. Terminology provider/pin and
expiring-receipt contracts fail closed, with a final precommit freshness check;
no actual provider, licensed clinical content or official IG validator is shipped.
New version envelopes preserve validation provenance without claiming approval.

Immutable native source/path/target-version assertions record bounded relationships,
never proofed principals, patient compartments, care assignments or grants. Read-only
inspection uses authorized/audited repository reads and returns minimal version
metadata. A zero-chart-query support command and generated 28-resource matrix
record all gaps explicitly. Resource-change v1 remains unchanged; v2 covers the
five foundation types only. No delivery transport is enabled.

[M05 evidence](validation/m05-resource-profiles.md) records **99 API/core and 101 R5
tests passed**, with **11 PostgreSQL skips**, under diagnostic local libraries.
Migrations 0006–0008 were exercised only on disposable SQLite (PostgreSQL guard
SQL remains unexecuted). No retained database or Docker runtime was touched.
The matrix inventory task is done; M05 remains **IN_PROGRESS** pending accepted
generation/profile/terminology/conformance, real identity/policy workflows,
attachments and runtime evidence. Signing, amendments and client-specific clinical
work remain deferred, not implied by native FHIR `status` values.

## M06 — bounded API/snapshot/client infrastructure; acceptance incomplete

The canonical `/fhir/R5` prefix is retained with non-redirecting slash aliases.
Server response metadata does not rewrite stored JSON, stale ETags return 412,
and bounded body-only POST search avoids clinical URL filters. Signed cursors
bind request context and reauthorize each page; this custom protocol is not full
standard FHIR paging. HTTP errors/logs are sanitized and responses use no-store.

Default-disabled batch/transaction handlers call the ordinary repository for
each entry, recheck all decisions at group commit, resolve bounded create URNs
and roll back failed transactions. Batch entries are independent. Cyclic,
conditional, PATCH and dependent-batch interactions reject; create receipts do
not provide an overall Bundle replay guarantee. PostgreSQL acceptance remains open.

The private snapshot adapter requires a configured workload/delegation verifier
(none shipped), current user policy and explicit patient/encounter/category/version
selection. It returns bounded, non-persistent synthetic Bundles with exact
versions/hashes and decision/authority references. No header-only identity,
browser session fallback, clinical minimum-necessary policy or queued run exists.
The browser edge configuration explicitly denies `/internal/*`; runtime is unverified.

Versioned OpenAPI generates isolated Python and TypeScript contracts. The new
Apache-2.0 clients retain public/private dependency direction and publication
guards. Python snapshot transport is injected, not a live adapter; browser
transport supports same-origin read/search only. Grant/transparency-query,
amendment and proposed-update DTOs are design-only, not active workflows.

[M06 evidence](validation/m06-api-contracts.md) distinguishes local synthetic
tests from exact-version, PostgreSQL, official/profile and clinical-policy gates.
M06 stays **IN_PROGRESS**. No Docker, retained-data migration, model call,
publication or new clinical resource activation occurred.

## M07 — synthetic access governance and disconnected web demonstration

The extension has immutable identity/link/role/relationship/grant/policy and
decision facts, expected-version grant transitions, hash-linked evidence and
explicit revocation. The synthetic read engine intersects exact policy, identity,
membership, role, accepted direct/organization grant and scoped care assignment.
Role-only access, unknown/labeled admission and every clinical mutation deny.
Core v1.1 applies version UUID predicates in SQL before payload materialization,
including reference targets. No new version inherits a previous permit.

Current decisions expire within ten seconds and re-evaluate the graph without a
permit cache. Tenant revision changes and membership/role/relationship expiry or
revocation invalidate previous authority. Self-read is a same-tenant synthetic
path only; real proofing, cross-custodian policy and jurisdiction exceptions are
not implemented. Legal/emergency/representative evidence grants no authority.

Migrations 0002–0004 create extension tables, PostgreSQL immutability guards and
an explicit selected-policy pointer. No retained chart or application identity
changes. Default settings and the runtime pack registry remain disabled/empty.
Trusted provisioning is not an authenticated HTTP endpoint. Denied decisions
inside rolled-back transactions are not durable audit; that gap remains explicit.

React `/demo/governance` is a fixed-data, non-network simulation of grant terms,
acceptance/revocation, expiry and stale-state conflict. It uses generated draft
contract types but has no clinical/server authority, persistent data or real
patient input. Semantic controls and tests do not establish accessibility or
clinical human-factors acceptance without actual browser/reviewer evidence.

[M07 evidence](validation/m07-access-governance.md) records local diagnostics and
the remaining identity/Consent, clinical governance, PostgreSQL, official and
declared-frontend gates. M07 stays **IN_PROGRESS**, not a completed non-AI checkpoint.

## M08 — synthetic no-model lifecycle, review and durable delivery

`packages/pipeline-sdk` isolates exact definition/safety/input/draft contracts and
one deterministic no-I/O plugin; no Django/chart/model dependency or publication.
Private Pipeline persists definition versions, job-bound runs, restartable steps,
strict `needs_review` drafts, immutable actor/revision/hash-bound decisions and
blocked proposal intents. The existing `AsyncJob` remains execution authority.
No competing chart, HiperHealth task, dynamic plugin or clinical input is added.

`JobDelivery` commits with jobs/retries (including existing synthetic document
jobs), closing the source-level post-commit intent gap. Bounded leased dispatch,
worker acknowledgment, single queued claims, execution recovery and rotated
identities handle duplicate/delayed delivery. Operator reconciliation and an
explicit historical-job adoption flag replace destructive reset workarounds.
No scheduler, real broker health or process-restart acceptance is implied.

Default-disabled synthetic API routes reauthorize active local physician/run
ownership, enforce tenant/property/revision/idempotency and session CSRF, and
reject free content/ambiguous JSON. Accept/edit/reject never equals clinical
promotion. Both the disconnected `/demo/pipeline` and the separate session-bound
React review route label this limitation. Generated DTOs and freshness checks
are maintained; actual browser/toolchain acceptance is still open.

The generated EHRFire snapshot client now has a short-lived delegated-context,
reference-only consumer helper with fresh resolution on retry. It is **not**
connected to the demo run and stores no Bundle. Trusted-only invalidation
receipts and identifier event/audit chains do not implement live subscriptions,
Consent semantics, official Provenance or clinical promotion.

[M08 evidence](validation/m08-synthetic-pipelines.md) distinguishes local
fault/replay/revocation diagnostics from unexecuted PostgreSQL/broker/browser
acceptance. M08 is **IN_PROGRESS**; clinical/model activation is still blocked by
M07, intended use/mapping/provider/privacy decisions and independent evaluation.

## M09 — synthetic MVP hardening and offline operations evidence

The independent Apache-2.0 `ehrfire-security` package adds generic Django
request-body/target/rate bounds, service-bound absolute session lifetime and
DB-backed termination evidence, no-store responses, sanitized framework HTTP
logs and deployment configuration checks. EHRFire and Pipeline consume it with
their own credentials/databases; neither acquires the other's chart or product
ORM. New additive migrations have only run in disposable SQLite diagnostics.
Pre-M09 sessions need reauthentication after a coordinated operator cutover.

The defaults are provisional engineering limits, not clinical policy or SLOs.
LocMem only counts within one process; upstream TLS/streaming/concurrency and
shared verified cache topology remain open. The supplied compositions have no
production identity/workload deployment verifiers. Session controls are not
OIDC, workforce proofing, workload tokens or clinical authority.

Pipeline enforces tenant-locked pending-job admission on new work/manual retry
without disrupting exact idempotent replay. A private read-only command reports
fixed-vocabulary counts and delivery/lease age, not IDs, payloads or broker health.
M08 reconciliation remains explicitly operator-scheduled; no monitoring service,
production RabbitMQ topology or automatic job adoption is enabled.

Private stdlib-only `operations-kit` inventories source metadata/lock and digest
gaps, and checks complete synthetic recovery inventories plus artifact hashes.
It never performs backup/restore/decryption/deployment; successful comparison is
not crypto, quiescence or database restore evidence. Readiness always returns an
unapproved exit. The capacity tool uses bounded in-process SQLite/eager synthetic
runs and a body-guard microbenchmark, not real clinical or multi-worker load.

[M09 evidence](validation/m09-mvp-hardening.md) and the
[operations guide](runbooks/mvp-operations.md) record executed diagnostics and
remaining declared-runtime/identity/TLS, encrypted recovery, SLO/RPO/RTO, supply
chain, accessibility and reviewer gates. M09 remains **IN_PROGRESS**. Optional
resource/search/import/prescribing expansion is deferred until a real use case
is selected; no clinical workflow, patient data or model call is enabled.

## M01 follow-up — explicit Docker-optional developer workflow

The private bootstrap now defaults to read-only tool/lock diagnosis. Python/web
dependency scopes, lock resolution, locked installation, new-only protected env
creation and local Compose startup are explicit separate operations. Backend
dependency work no longer needs Node/pnpm or Docker. The start path no longer
runs database migrations or labels command success as service health. Existing
env values, active Conda and retained databases are not overwritten/reset.

The source/safety tasks M01-T14/T15 are delivered; M01 remains in progress.
The initial missing-tool snapshot is historical: the 2026-09-18 check accepts
Python 3.14.6, Node 24.21.0, pnpm 11.22.0 and uv 0.12.15, with both locks present.
[ADR 0016](adr/0016-conda-native-local-development.md) now selects direct Conda
`hipercare`, not `.venv`. Bootstrap uses explicit locked/inexact installation;
local checks pin the same runtime without implicit synchronization. Conda still
lacks Django/pytest/Pydantic/Ruff; no installation or lock refresh was performed.
The user's manifest edit is preserved. Frozen CI/images, clean installations
and container/database acceptance remain open. See [Conda validation](validation/m01-conda-runtime.md).
Earlier formatting validation also identified outstanding ESLint configuration,
API-client test isolation and R5 generated-artifact version drift.

[ADR 0015](adr/0015-explicit-developer-bootstrap.md) records the delegated defaults
and alternatives; [validation](validation/m01-developer-bootstrap.md) distinguishes
stdlib/fake-tool orchestration tests from unexecuted package/container acceptance.
This orchestration stays private. EHRFire/converter/client standalone source,
licenses, publication-denial controls and the earlier operator-retry changes are
preserved; no public package gains a dependency on the private helper.

## M04 follow-up — operator retry evidence

The event-only dead-letter reset is replaced by a default-disabled, versioned
tenant-administrator control in reusable EHRFire. Each new reset commits an
immutable receipt with the original local actor key, tenant/membership/event,
reason code, observed episode, prior attempts/error code and idempotency UUID.
Every replay rechecks current authority and leaves delivery state untouched;
changed intent or stale episodes conflict. Unknown policy, revoked actors,
cross-tenant targets and free-text reasons fail closed.

Additive migrations preserve retained labels and historical rows. PostgreSQL
guards require matching reset evidence and protect receipts from ordinary
updates/deletes; their runtime/concurrency acceptance remains open. No retained
database was migrated. The shell actor remains a trusted assertion, not verified
terminal identity; no transport, administrative HTTP route or clinical authority
is enabled. [ADR 0014](adr/0014-audited-outbox-operator-retry.md) records the
assumptions and replaceable defaults requested by the user.
[Validation](validation/m04-operator-retry.md) distinguishes source diagnostics
from still-open declared-matrix/PostgreSQL/deployment gates. M04 remains in progress.

## M10 — local extraction and release preparation, publication still deferred

Explicit file allowlists and four local evaluation profiles replace recursive
source-tree copying. The private operations kit checks most-specific component
ownership, notices, source/dependency patterns and bounded paths/bytes, then
creates only a new private owned directory. Exact copy verification detects
manifest/source drift, extra/missing bytes, mode changes and links. No history,
commit messages, remote repository, tag, publish or canonical-source transfer is
performed. Reports always deny publication; the access license stays pending.

Read-only wheel inspection checks package/version/license identity, source notice
bytes and `RECORD` integrity, rejecting test-only permit/private code and unsafe
archives. It is not signature verification, an sdist/image/dependency scan or proof
of secret/PHI absence. Local source reviews cannot certify omitted Git history.

Component changelogs and release/ownership/security/support/contribution docs,
public standalone/migration guidance and a conditional cutover worksheet are
maintained. The browser client no longer extends private root TypeScript config.
Backend, compiler and browser standalone runners use isolated copies/public
registries and reject inherited service/index coordinates; their declared
installed-artifact acceptance remains open.

[M10 evidence](validation/m10-local-extraction.md) records copied public-only
source diagnostics, no private Python imports, schema/copy checks and the failed
offline build-backend resolution. Docker is skipped; no retained data changed.
The private monorepo remains canonical. M10 preparation is **IN_PROGRESS**;
actual publication, current remote-state/ownership verification, independent scans,
clean declared-matrix artifacts and signed releases remain deferred/unverified.

## Earlier executed validation and unresolved baseline blockers

The following is the M01 historical snapshot; M02–M10 records above contain later
suite counts. See [M01 evidence](validation/m01-foundation.md) for exact commands/scope.
29 standard-library tests and publication/import/extraction/FHIR-metadata checks
pass. All five example Compose renders and overlay-isolation checks pass. Local
Ruff lint/format passes. Diagnostic results: 28 EHR API/upgrade tests pass with two
PostgreSQL concurrency skips, four extension/composition tests, four R5 registry
tests, seven generator tests, 26 Pipeline API tests and five worker tests pass.
Reference/Pipeline migration drift reports no changes. Pipeline OpenAPI generation
updates only the session-cookie scheme, leaving request/response types unchanged.

Those diagnostics use available **Django 6.0.5 / FHIR 8.2.0**, not declared
**Django >=6.0.8 / FHIR 8.3.0**. The pins were not downgraded. Registry DNS and exact
cache inputs are unavailable, lockfiles are absent, Node is 26 instead of 24 and
pnpm is absent. Docker socket access is denied. Exact-matrix Pipeline and
frontend/client-generation suites, wheel install, PostgreSQL/broker/Caddy
runtime, independent service health and restore acceptance remain open. **M01
must not be marked complete based on these diagnostics.**

## Deferred and required later

OpenEMR/R4 adapters remain synthetic transitional source with no compatibility
promise; FastAPI is removed, not the new Pipeline API. n8n is optional/inactive.
Mobile clinical/offline PHI, SMART/external adapters, prescribing, inpatient and
AI-assisted workflows are deferred or separately gated.

Before clinical use: select a real workflow and approved profiles/terminology;
resolve official R5 integrity and conformance; implement full authorization,
consent/retention, OIDC/workload identity, clinical snapshots/proposals and reliable
outbox/reconciliation; pass all pinned tests, concurrency/security/restore cases;
and obtain actual clinical/privacy/security/hosting/release approvals. Public
extraction/name/license clearance is a separate future approval. None of these
clinical/release choices blocks continued generic synthetic MVP engineering.
