# HiPerCare n8n workflows

n8n is private integration infrastructure, not a public API or system of record.

- Canonical exports belong in `workflows/`, remain inactive, and contain no credentials.
- New workflows require a threat review, minimum-necessary data review, bounded retries,
  idempotency, sanitized failures, and an owning core-API job/outbox contract.
- Browser and mobile clients never invoke n8n directly.
- Prefer opaque identifiers and short-lived object references over patient payloads or binaries.
- HiperHealth and application-internal AI/document processing run through the private AI service
  and Celery respectively. n8n must not pass AI stage envelopes, import HiperHealth, execute model
  pipelines in a Code node, or receive a clinical snapshot.
- Do not use command execution or filesystem nodes. Any exception requires isolation and a recorded
  security decision.
- Promote reviewed exports through CI; never edit production workflows ad hoc.
- `hipercare-external-integration-router-v1.json` is an inactive, credential-free skeleton for
  future EHR/partner coordination. It retains no success/failure execution payloads and always
  fails closed. It is not an executable integration.
- Lifecycle callbacks use their own sanitized contract and cannot carry clinical results. No
  callback ingress endpoint exists until workload authentication, request signing, replay-window,
  and rate-limit controls are implemented and tested.

The n8n license and commercial/OEM terms must be reviewed before n8n is embedded in or exposed as
part of a commercial customer product. An isolated, unmodified internal service is operationally
acceptable only after the service-boundary review in `docs/adr/0005-service-license-boundaries.md`.
