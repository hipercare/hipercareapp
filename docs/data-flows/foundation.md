# Foundation data flows

Status: current-source inventory plus accepted target design, updated 2026-09-14.
No clinical, model or new inter-service endpoint is activated. ADR 0012 and
`docs/architecture/ehrfire-migration.md` define the M01 source migration; runtime acceptance remains incomplete.

## Current local source

The HiPerCare React shell calls `/api/v1` through the edge; the EHRFire
reference/private API defines `/fhir/R5` and its separate React shell is under
`apps/ehrfire-web`. The core API retains private organization,
capability, audit and AsyncJob code. The AI worker is non-HTTP, has no registered
clinical task and no chart/object credentials. The two-backend layout and isolated DB/broker networks now have maintained Compose
source and static checks; runtime acceptance is unverified. Authenticated snapshot/
proposal paths do not exist yet. All shipped EHR authorization backends deny.

## Target browser and mobile

Separate frontend deployments reach private EHRFire and Pipeline Django
compositions through the same-origin edge. Each backend authenticates and
independently authorizes its own data. EHRFire composes reusable backend-only
models/domain/REST and selected access/private-policy packages; frontend assets
or builds are never required to install/import/migrate those packages.

The browser never calls a database, broker, worker, n8n, model provider or object
store directly. Backend-mediated attachments/exports require the same current
patient/tenant/purpose policy, minimum-necessary selection and audit. Clinical
content must not enter URL queries, routine logs, analytics or crash reports.

Mobile remains a scaffold with offline PHI disabled. Authentication requires
system-browser OIDC Authorization Code with PKCE and approved secure credential
storage; no clinical mobile workflow is implied by a shared contract package.

## Identity, grants and clinical mutation

The EHRFire backend verifies the caller and tenant/principal mapping, loads
current policy/authority and obtains a constrained decision through its public
core protocol. The in-process access extension compiles typed predicates before
query evaluation. A private policy extension cannot bypass this enforcement or
supply trusted identity/authority through client claims.

Accepted mutations validate FHIR/profile/terminology, current authority and
ETag/input versions before the same EHR transaction appends immutable JSON,
updates approved projections/indexes, and records Provenance, audit and outbox.
Consent changes additionally commit exact-version enforcement projections and
authority revision atomically. These are required target controls; the current
bounded JSON kernel does not implement the complete transaction or policy engine.

Patient grant/transparency/representative/emergency paths require the same policy
boundary and explicit jurisdiction rules. No global patient lookup or implicit
cross-tenant self-access is selected. Denials must retain protected audit even
when a clinical transaction rolls back; errors/transparency must not disclose
another person's protected information or unnecessary policy internals.

## Target Pipeline and workers

1. Pipeline authenticates the request and checks its private product capability.
2. It requests a minimum-necessary EHR snapshot using authenticated workload and
   initiating-principal context, patient/encounter, purpose and data categories.
   EHRFire independently authorizes and returns exact resource/version references
   and a snapshot hash; Pipeline has no chart ORM models or DB credentials.
3. Pipeline commits authoritative run/job state to its own database. Private
   RabbitMQ delivers only opaque job, tenant and correlation IDs. Durable
   dispatch/outbox reconciliation is still required; post-commit delivery alone
   is not crash-safe publication.
4. Approved workers resolve the job/current authority through narrow interfaces,
   reauthorize every new snapshot/retry, and create validated reviewable drafts.
   The current AI worker does none of this clinical execution yet. If retained
   snapshots are necessary, encryption/minimization/retention need approval.
5. An explicit clinician action accepts/edits/rejects a draft. Pipeline submits
   a versioned idempotent proposal with review/input provenance; EHRFire checks
   current clinician authority, stale inputs and clinical validity before its
   own transaction writes a new authoritative chart version.
6. Both backends retain correlation, decision and version references. Events are
   payload-free where possible; outbox rows need authenticated delivery,
   reconciliation, consumer deduplication and revocation-freshness tests.

A valid identity token or a delayed consent event cannot preserve revoked
clinical authority. Pipeline policy and frontend visibility cannot substitute
for EHRFire-side authorization. No AI task, model provider or provider PHI use
is enabled before the separate safety/privacy/evaluation gates pass.

## External integration and protected storage

Optional n8n runs only a selected approved external workflow, never the internal
clinical/AI pipeline or an authorization authority. It has no direct access to
EHRFire/Pipeline databases. Any future webhook requires authenticated signed
replay-safe idempotent ingress and minimum-necessary reference-based payloads.

Private encrypted object storage and backups have deployment-specific
credentials, access audit, retention/hold and restore policies. Independent
service databases and object/version/job references require coordinated recovery
without copying clinical content into routine operational diagnostics. Runtime
verification and accountable hosting/security/privacy decisions remain open.
