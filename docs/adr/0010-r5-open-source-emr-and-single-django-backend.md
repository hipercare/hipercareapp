# ADR 0010: R5 open-source EMR and single Django backend

- Status: Accepted historical decision; superseded in part by ADR 0012 for the single-HTTP-deployment requirement and project identity/path direction
- Date: 2026-09-04
- Supersedes: ADR 0004 in part, ADR 0006, ADR 0007, and ADR 0008 in part


See [ADR 0012](0012-ehrfire-packages-and-two-backend-composition.md) and
[ADR 0013](0013-latest-compatible-dependency-policy.md) for the current accepted
direction. Original decision text below is retained as history; runtime source
has not yet been migrated. Clinical, FHIR, licensing and safety gates remain.

## Context

The earlier pilot selected a separately deployed OpenEMR service, FHIR R4, and
a private FastAPI wrapper around HiperHealth. Before any clinical workflow or
production data existed, the product owner chose to replace that direction with
a greenfield open-source EMR. There is no requirement to preserve the unreleased
v1 API, prototype database structure, OpenEMR adapter contract, or FHIR R4
compatibility.

The clinical model and Django persistence must not evolve independently. The
project also should not operate two Python HTTP frameworks without a concrete
service boundary that justifies the additional authentication, contracts,
deployment, and failure modes.

## Decision

### Open-source EMR boundary

- Develop an extraction-ready open-source EMR under `projects/ehrfire` before
  moving it to an independent repository.
- The EMR must build, run, and test without proprietary HiPerCare imports,
  credentials, or services. HiPerCare may depend on its public extension
  points; the dependency must never reverse.
- Use Apache-2.0 for the initial EMR source. Preserve third-party licenses and
  notices separately and re-review the public release package before release.
- Keep HiPerCare proprietary and keep HiperHealth a distinct open-source
  library. The new EMR is not named HiperHealth.

The project was subsequently named EMRFire. ADR 0011 defines its canonical
identifiers, downstream relationship to HiPerCare, and white-label boundary.

### FHIR and persistence

- Use FHIR R5 `5.0.0` as the first canonical clinical-resource version.
- Pin the official `hl7.fhir.r5.core#5.0.0` package and selected profiles by
  exact version and integrity. The official definitions are authoritative;
  Python models are replaceable implementation inputs.
- Store lossless accepted FHIR JSON with immutable history in PostgreSQL JSONB.
  Generate only approved search indexes and useful relational projections.
  Do not create a relational table for every nested FHIR datatype by default.
- Expose only the interactions and search parameters declared by the active
  `CapabilityStatement`. Generated classes do not activate endpoints.
- Do not implement R4 compatibility initially. Future version conversion must
  be explicit, preserve the source representation and provenance, and reject
  ambiguous loss.

### Model generation

- Initialize `packages/pydantic-djmodel` from the OSL Incubator repository and
  develop it locally until its generic API stabilizes, then return it to its
  original repository.
- Keep its core generic and MIT-licensed. FHIR-specific policy belongs in the
  EMR package.
- Generate deterministic, checked-in Django source and manifests during
  development/CI. Runtime model generation and automatic production migration
  execution are prohibited.

### Runtime

- Django 6 and Django REST Framework are the only HTTP backend framework.
- Remove the private FastAPI service. Put reusable Pydantic schemas,
  HiperHealth validation, and execution wrappers in a restricted Celery worker
  package with no inbound HTTP port.
- Isolate the AI worker with its own image, dependencies, queue, credentials,
  database privileges, concurrency, and controlled egress. It may create only
  validated, reviewable drafts and authoritative job state; it may not mutate
  the clinical chart or approve its output.
- Keep PostgreSQL authoritative for job state and RabbitMQ as private delivery.
  Identifier-only Celery message rules from ADR 0009 remain active.
- Make n8n optional for a selected external workflow rather than a dependency
  of the core EMR.

### Delivery scope

- Build and validate the non-AI professional React web workflow before mobile
  clinical delivery.
- External EHRs, OpenEMR, R4, SMART, mobile/offline clinical storage,
  prescribing, inpatient workflows, and model-backed features require separate
  scope and approval.
- Earlier privacy, tenant isolation, append-only audit, minimum-necessary data,
  provider-PHI denial, clinician review, and production release gates remain
  in force.

## Consequences

- ADR 0007's OpenEMR Connected pilot is no longer the selected direction.
  Existing synthetic adapter code is transitional and carries no compatibility
  promise.
- ADR 0006's FastAPI deployment boundary is replaced by a process/container and
  queue boundary around the AI worker.
- The repository initially contains both the proprietary product and
  extraction-ready open-source projects; automated dependency checks are
  required to prevent boundary inversion.
- The generator and JSONB/search strategy must pass a bounded R5 spike before
  broad clinical workflow implementation.
- Lack of backward compatibility allows prototype replacement but never
  permits destructive handling of retained clinical records after activation.
