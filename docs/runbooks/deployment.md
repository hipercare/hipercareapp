# Deployment contract

Staging and production require an environment-specific implementation that:

1. verifies signed source and digest-pinned SBOM-producing images;
2. injects secrets through short-lived platform identity, never committed files;
3. creates an encrypted backup and confirms restore metadata;
4. runs expand-compatible database migrations as a dedicated job;
5. deploys core and worker services on private networks with restricted egress;
6. verifies liveness, readiness, authorization denial, audit delivery, job reconciliation,
   confirmed RabbitMQ publication, worker readiness, duplicate/redelivery behavior,
   cancellation, terminal failure, queue latency/depth, and stuck-job alerts;
7. promotes only reviewed inactive workflow exports;
8. records release, approver, schema, model, workflow, and rollback versions;
9. verifies the exact third-party service register and required license/commercial approvals;
10. verifies that one active repository and only approved capability, HiperHealth stage, pipeline,
    skill, model, and exact country-pack versions are configured for each organization;
11. rolls back application images or rolls forward data changes without destructive resets.

`HIPERCARE_ENABLE_EXTERNAL_EHR` and `HIPERCARE_ALLOW_SYNTHETIC_WORKFLOW_ENQUEUE` remain `false` in
staging and production templates. Do not change them merely because the OpenEMR model or workflow
registry exists: the repository has no authenticated HTTP/SMART transport or callback ingress. A
future activation requires the approved adapter conformance record, secret-manager service
identity, signed callback ingress, reconciliation runbook, and a new deployment review.

The Compose production profile is a topology reference for small controlled deployments, not a
claim of an approved production platform. WAF, rate limits, KMS, managed backups, workload identity,
network policy, observability redaction, and high availability must be supplied by the selected
platform.

The single Compose RabbitMQ service is not a production quorum architecture. Production must use
the reviewed odd-sized cluster or approved managed equivalent, TLS and rotated workload
credentials, private management access, explicit queue/dead-letter/retention limits, and tested
node-loss recovery. Implement the transactional dispatch reconciler before relying on Celery for
clinical work. Flower remains disabled in production, and Beat must not be enabled until an exact
schedule and owner are approved.
