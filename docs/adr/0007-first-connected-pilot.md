# ADR 0007: First connected clinical pilot

- Status: Accepted product direction; production approval pending
- Date: 2026-08-18

## Context

HiPerCare must serve solo clinicians, clinics, and hospitals without presenting
every setting with the same complexity or becoming a replacement hospital
information system. The first clinical increment also needs a bounded intended
use before patient, encounter, external-EHR, or AI execution APIs are enabled.

The product owner selected the United States and Bolivia as the first country
implementations, a connected-EHR pilot, simultaneous web and mobile delivery,
and a dyspepsia/suspected-gastritis encounter as the first workflow. n8n was
selected for private asynchronous orchestration.

## Decision

### Product and tenancy

- Maintain a country-neutral clinical core with explicit, versioned `us` and
  `bo` policy/configuration packs. A country pack may define terminology,
  forms, consent, retention, reporting, and integration profiles; it may not
  fork the authorization, audit, job, or AI-review invariants.
- Start with one clinic organization per country deployment. Each deployment
  has independent databases, object storage, encryption keys, backups,
  credentials, audit boundaries, and release approval. Cross-country patient
  or clinical-data replication is not part of the pilot.
- Preserve the adaptive capability model. A solo clinician, clinic, or
  hospital-connected tenant sees only capabilities enabled for its deployment
  profile and role. Hospital-native functionality remains out of scope.

### Clinical scope

The pilot intended use is:

> HiPerCare assists licensed clinicians during adult outpatient encounters for
> dyspepsia or suspected gastritis by collecting structured history, presenting
> a clinician-authored alarm-feature checklist, identifying missing
> information, and producing a source-linked draft encounter note. It does not
> establish a diagnosis, perform emergency triage, prescribe, determine
> treatment, or replace professional judgment.

Pediatric, pregnancy-related, emergency, unstable, and clinician-identified
alarm-feature cases are excluded from AI-assisted pilot completion and follow
the clinic's existing escalation process. The pilot does not autonomously
recommend testing, treatment, medication, or disposition. The detailed safety
scope is maintained in
[`../clinical-safety/intended-use-dyspepsia-pilot.md`](../clinical-safety/intended-use-dyspepsia-pilot.md).

### Connected repository

- Target OpenEMR 8.2.0 as the first external clinical repository. Integrate
  through a versioned FHIR R4/SMART or documented OpenEMR API adapter; do not
  query or mutate its database directly.
- OpenEMR remains a separately deployed, unmodified service and the clinical
  system of record. HiPerCare stores only the product state, immutable input
  manifests, provenance, review state, and reconciliation links required by
  the approved workflow. A production adapter still requires a conformance
  matrix, conflict behavior, least-privilege identity, and reconciliation
  tests.
- Odoo is not the pilot EHR. It may later be evaluated as an operational ERP
  for non-clinical billing, inventory, or accounting integrations.

### Clients and orchestration

- Deliver the pilot to web and mobile together, using the same versioned API
  and capability policy. Offline storage of clinical data remains disabled for
  the initial mobile pilot.
- Use Celery over private RabbitMQ for application-internal AI and document
  execution, with PostgreSQL as authoritative job state. Use self-hosted n8n
  only for external EHR/partner/import/export coordination. Both receive only
  approved opaque lifecycle identifiers; neither may receive unnecessary
  snapshots, raw documents, or credentials or make autonomous health
  decisions. ADR 0009 supersedes the earlier internal-n8n orchestration
  direction.
- Django owns durable job/outbox state and authorization. The private AI
  service retrieves a minimum authorized snapshot with a short-lived grant,
  runs pinned HiperHealth stages, and returns a validated draft to Django.
  Celery, n8n, HiperHealth, and model output never write the EHR directly.
- Canonical n8n workflows remain inactive, credential-free, reviewable, and
  promoted by exact version. Written confirmation of the applicable n8n
  license/commercial terms and acceptable-use fit is a production-release
  gate, not an architecture assumption.

### Hosting and provider data

- Hetzner remains the desired infrastructure provider, but the exact regions
  are not yet approved. No United States ePHI may be placed on Hetzner unless
  the operating entity obtains the required written agreement, including an
  applicable BAA, and completes privacy/security review; otherwise the US
  deployment must use an approved provider that will sign the required terms.
- Identifiable health data is prohibited from external model-provider requests
  by default. Any de-identification must occur locally using an approved,
  deterministic process before disclosure. Ordinary consumer ChatGPT is not a
  de-identification boundary.
- Sending identifiable health data to an external model is a separate future
  decision requiring the operator's applicable contract/BAA, eligible service
  and retention configuration, data-flow update, threat and privacy review,
  clinical approval, and explicit deployment configuration.

## Consequences

- The accepted direction is specific enough to design the next adapter and
  encounter contracts, but it does not activate clinical or AI behavior.
- United States and Bolivia deployments share maintained product code while
  country differences stay explicit and testable.
- OpenEMR's service and license boundary does not make its API automatically
  conformant or production-ready; HiPerCare must verify the exact operations it
  consumes.
- The product owner has selected n8n, but the release owner still needs written
  terms confirmation for HiPerCare's delivery model.
