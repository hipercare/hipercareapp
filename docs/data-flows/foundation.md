# Foundation data flows

## Browser

The browser loads static assets and calls `/api/v1` through the same edge origin. The core API owns
session, CSRF, authorization, validation, and audit. The browser never calls data stores, n8n, or
the AI service.

## Mobile

The mobile scaffold contains no authentication or offline PHI. A future implementation must use
OIDC Authorization Code with PKCE in the system browser and store refresh credentials only in the
iOS Keychain or Android Keystore.

## Asynchronous work

Application-internal work and external integrations use different paths.

For application work, the core transaction creates authoritative `AsyncJob` state in PostgreSQL
and schedules Celery publication after commit. RabbitMQ receives only job, tenant, and correlation
identifiers; its result backend is disabled. A private Celery worker validates those identifiers,
updates progress and sanitized terminal state in PostgreSQL, and cooperatively checks
cancellation. The implemented document task accepts only a synthetic opaque reference, does not
load content, and produces an opaque review-gated result. Post-commit publication still has a
crash gap; reconciliation/transactional dispatch is required before production.

For external EHR/partner work, the core transaction creates a `WorkflowJob` and outbox event
containing opaque identifiers and exact integration-workflow versions. Versioned n8n callbacks
carry lifecycle state and sanitized error metadata only; replay-safe receipts own the transition.
No dispatcher or callback HTTP endpoint exists. n8n does not execute HiperHealth, AI, or internal
document processing.

## Deployment and repository context

An authenticated client receives only its active organization memberships, deployment mode, care
setting profile, repository key, and role-filtered capability keys. An absent or inactive
configuration yields no capabilities. The context now also identifies the exact `us` or `bo`
foundation pack; an unknown or unversioned pack fails closed. These keys control presentation only;
Django must still authorize the purpose, relationship, consent, resource, and state of every
future operation.

Native mode resolves clinical context from tenant-scoped Django models. Connected mode resolves it
through one selected external adapter without copying a shadow chart. The OpenEMR 8.2 boundary has
non-secret configuration, explicit external-resource links, FHIR R4 reference/version checks, and
a network-free synthetic transport for conformance tests. No authenticated external transport is
implemented, the deployment flag defaults off, and an unknown or unapproved adapter fails closed.

## AI drafts

The private AI service accepts an authenticated structured draft for deterministic validation. It
also validates the v2 Celery-originated opaque HiperHealth stage envelope and verifies the pinned
0.7.0 runtime. The clinical snapshot never enters RabbitMQ or n8n workflow data. HiperHealth stage
execution, the Celery AI task, and every model provider remain disabled in the foundation.

A future execution flow must have Django authorize and freeze a minimum-data manifest, issue a
short-lived service grant directly to the AI service, validate the versioned result, and persist it
as a reviewable draft. HiperHealth cannot write the native or external clinical repository.
