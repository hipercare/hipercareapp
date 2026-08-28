# PLAN.md implementation status

Updated: 2026-08-27

## Implemented foundation

- HiPerCare proprietary-product naming and the separate HiperHealth library boundary.
- Native/Connected deployment configuration with fail-closed mode/repository constraints.
- Solo, clinic, hospital-connected, and disabled future hospital-native profiles.
- Persisted capability registry intersected with role policy; inactive organizations receive none.
- Facility, department, nested care-location models and an idempotent implicit solo hierarchy.
- Narrow clinical repository contract, Native Django adapter, and tenant-aware synthetic FHIR R4
  adapter used by contract tests.
- External-resource reconciliation links and per-adapter conformance records.
- Authenticated current-user API context containing only active deployment/capability context.
- Pinned `hiperhealth==0.7.0` private-service dependency, native extraction tools, runtime inspection,
  opaque stage-envelope validation, and provenance fields. Execution remains disabled.
- n8n SSRF protection, unsafe-node restrictions, and explicit prohibition on running HiperHealth in
  workflow Code nodes.
- Service-license boundary ADR and third-party service register for the proprietary product.
- Accepted first-pilot direction: one clinic deployment in each of Bolivia and the United States,
  HiPerCare Connected targeting OpenEMR 8.2.0, simultaneous web/mobile delivery, a bounded adult
  dyspepsia documentation workflow, external-provider PHI denied by default, and private n8n
  orchestration. ADR 0007 records the boundary.
- Exact fail-closed `us/foundation-1` and `bo/foundation-1` deployment pins. These packs contain no
  invented legal or clinical rules; unversioned active configurations are deactivated on upgrade.
- A disabled OpenEMR 8.2/FHIR R4 adapter boundary with non-secret HTTPS configuration, explicit
  organization/resource mapping, source-version and reconciliation checks, approved-operation
  gating, a documented synthetic conformance target, and a deterministic network-free transport
  used only by tests.
- Versioned opaque n8n job/callback schemas, test/CI-gated transactional job/outbox creation,
  replay-safe callback receipts and state transitions, an exact workflow registry, and an inactive
  fail-closed workflow skeleton with execution-data retention disabled. No callback endpoint exists.
  ADR 0008 records these boundaries.
- Celery 5.6.3 application execution over private RabbitMQ 4.3.5, with PostgreSQL `AsyncJob` as
  authoritative state, publisher-confirmed quorum queue publication, identifier-only task
  envelopes, centralized post-commit dispatch, cooperative cancellation, bounded manual/task
  retries, progress and sanitized failure state, and tenant/correlation/dispatch validation.
  Connection-scoped Celery control/event queues are exclusive rather than relying on RabbitMQ's
  rejected deprecated transient non-exclusive queue mode.
- Authenticated create/status/cancel/retry API operations for a synthetic-only document extraction
  task. The worker never loads a document, emits a deterministic opaque result reference, and
  finishes at `needs_review`. A real RabbitMQ smoke command and integration-script path are present.
- Optional development-only Flower and disabled-by-default empty Celery Beat profiles. n8n is now
  restricted to inactive external-integration choreography; AI recommendation provenance points to
  `AsyncJob`, and the disabled HiperHealth stage envelope is Celery-originated v2. ADR 0009 records
  the boundary and its reliability limits.

## Deliberately not enabled

- Patient, encounter, clinical-document, order, prescription, or result APIs.
- HiperHealth stage execution, model-provider calls, dynamic skills, or clinical write-back.
- Authenticated OpenEMR/FHIR transport, SMART launch, production adapter activation, or clinical
  write operation.
- A complete native hospital information system.
- Active n8n clinical workflows.
- Live OCR/document retrieval, Celery AI execution, embeddings, notifications, application
  schedules, or separate production worker pools.
- A transactional Celery outbox/reconciler, stuck-job watchdog, dead-letter operations, production
  RabbitMQ cluster, queue metrics/alerts, worker-crash/redelivery evidence, or production Flower.
- An authenticated/signed n8n callback HTTP endpoint or outbox dispatcher.

These are safety gates, not missing defaults. The product owner has answered the pilot-direction
questions, but `docs/clinical-safety/open-decisions.md` lists the owner and reviewer actions still
required. Do not activate clinical behavior until the intended use, authorization policy, hazard
analysis, adapter conformance, data map, privacy assessment, retention, hosting agreements,
evaluation, and third-party terms are approved.
