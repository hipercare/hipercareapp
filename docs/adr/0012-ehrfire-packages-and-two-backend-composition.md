# ADR 0012: EHRFire packages and two-backend composition

- Status: Accepted direction; implementation pending
- Date: 2026-09-14
- Supersedes: ADR 0010's single-HTTP-deployment requirement; ADR 0011's
  EMRFire name/namespaces and bundled frontend direction
- Preserves: FHIR R5 authority, immutable history, permissive source boundaries,
  backend enforcement, clinician review, worker isolation and release gates

## Context and confirmation

The product owner selected EHRFire as the broader clinical-record project name,
backend-only Django components, separately deployed interfaces, and independently
reusable packages incubated in the same private monorepo. The latest explicit
topology confirmation selects EHRFire and Pipeline as two backend services.

Reusable packages and separate deployments are different boundaries. An EHRFire
deployment can be a thin private Django project composing public-ready packages
without making those packages depend on HiPerCare. This accommodates the private
composition requirement without combining the EHRFire and Pipeline databases.

## Decision

### Project and publication boundaries

- Canonical new project prose is `EHRFire`, machine identifiers are `ehrfire`,
  Python namespaces are `ehrfire_core`, `ehrfire_fhir_r5`, `ehrfire_api` and
  `ehrfire_access`, and project environment variables use `EHRFIRE_`.
- Keep the reusable backend at target `projects/ehrfire`, with independently
  packaged core models/domain services, R5 validation and REST APIs, and a
  minimal independently runnable Django reference project. It has no product
  frontend or dependency on private packages, services, credentials or indexes.
- `extensions/ehrfire_access` is an independently packaged in-process backend
  selected through core authorization contracts. Core never imports the concrete
  extension. Its future policy implementation is not approved by this ADR.
- `services/ehrfire` is the private Django deployment/composition project. It
  installs EHRFire packages and explicitly selected private business/policy
  extensions. `extensions/hipercare_access_policies` is private. Product-specific
  EHR behavior must stay behind public extension points, not forks of core.
- `services/pipeline` is the private Django Pipeline/product-state deployment.
  Its application modules and restricted worker package remain independently
  buildable/reusable within their declared private dependency boundaries.
- React web and Expo mobile are separate client components. Django still owns
  authorization, validation, transactions, persistence and REST contracts;
  “backend only” does not mean database CRUD without domain controls.
- All pieces remain in this private canonical monorepo for now. Each meaningful
  package has its own metadata, declared dependencies, tests, documentation,
  ownership and extraction manifest entry. A directory is not automatically a
  new network service; do not make every model or module a separate distribution.
- Preserve existing Apache-2.0 and MIT LICENSE/NOTICE/provenance obligations.
  Intended-public components are release candidates, not permission to publish.
  Public license/ownership/name/trademark and full-history review remain gates.

### Runtime and clinical ownership

- Deploy two Django backends behind the same-origin edge: EHRFire and Pipeline.
  Each owns a separate PostgreSQL database and workload credentials. A shared
  local PostgreSQL server does not grant cross-database privileges.
- EHRFire alone owns the clinical chart, clinical identities, record versions,
  clinical authorization and canonical Consent/Provenance/AuditEvent resources.
- Pipeline owns private product capability configuration, pipeline definitions,
  run/step/job state, AI drafts and clinician review. Product organization and
  account records are not FHIR Practitioner/Organization/Patient truth.
- Map service tenant/principal identities explicitly using opaque references.
  Neither matching UUIDs nor membership in one service grants access in another.
  Do not share clinical ORM models, foreign keys or database credentials between
  the deployed backends. Calls use authenticated, versioned API/client contracts.
- A Pipeline proposal never directly writes the chart. EHRFire checks current
  clinician authority, source/current versions, validation and explicit review
  before its own authoritative transaction commits.
- Private EHRFire extensions share the EHRFire Django process/database and may
  participate in its documented transactions, but must not bypass the clinical
  repository. Loading reusable models into that composition is not permission
  for unrestricted model queries or direct table mutation.
- Celery workers and RabbitMQ remain private. PostgreSQL job/outbox state is
  authoritative; messages contain only job, tenant and correlation identifiers.
  The AI worker remains non-HTTP with no chart credentials or clinical task.
- Keep the existing edge as routing/session transport infrastructure. A custom
  BFF is deferred until needed and cannot become an authorization authority.

## Migration and evidence

The current worktree still uses `projects/ehrfire`, `emrfire_*`, `EMRFIRE_`,
`services/pipeline/api` and the old Compose topology. This ADR does not claim a code,
schema, environment or deployment migration. Existing commands must continue to
use actual paths until the reviewed migration is implemented.

The ordered source/schema/credential migration and component ownership map are
in [the M00 migration specification](../architecture/ehrfire-migration.md).
Do not rename applied migration history or stored tables blindly, duplicate
the chart, remove attribution, delete retained volumes, or activate endpoints.

## Consequences

The prior proposed single private composition is not the selected combined
EHRFire/Pipeline runtime; private composition occurs within each deployment.
Packages can later move repositories without changing runtime ownership.
Two backends require API/workload-identity, snapshot, event-delivery and recovery
tests. No clinical scope, jurisdiction rule, production provider, access-policy
approval, FHIR conformance claim or publication permission is established here.
