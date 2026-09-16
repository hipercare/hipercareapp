# Deployment contract

## M01 executable source and acceptance boundary

ADRs 0012/0013 select backend-only EHRFire packages and separate private EHRFire
and Pipeline Django services/databases. M01 has migrated source and Compose
configuration; full pinned-dependency, PostgreSQL, broker, Caddy, image and restore
acceptance has not run successfully. See `docs/validation/m01-foundation.md`.
The public reference project is an alternative standalone composition, not a
third mandatory backend. No clinical access or model execution is enabled.

### Edge, authentication and health

Caddy only terminates same-origin traffic and routes `/api/*` to `pipeline-api`
and `/fhir/*` to `ehrfire-api`. `/ehrfire/healthz` and `/ehrfire/readyz` proxy the
EHR backend's allowlisted health/schema-readiness endpoints. Pipeline keeps its
versioned `/api/v1/health/` and `/api/v1/ready/` contracts. Readiness is not clinical
activation. There is no custom BFF, edge chart store or authorization authority.

Each Django backend validates its own session/CSRF token. Session keys and
session/CSRF cookie names are separate; sharing an origin does not share trust.
Secure cookies/HTTPS remain required in staging/production. OIDC/PKCE, provider
selection and account/workload binding are future integration gates, not existing
functionality. Clients cannot contact databases, broker, workers, n8n or providers.
Default EHRFire authorization denies; only test source contains a permit backend.

### Local fresh-data setup and retained-data cutover

`env/*.env.example` files use distinct EHR/Pipeline DB users and session keys.
Bootstrap credentials go only to database initialization; APIs receive their
non-superuser application identity. PostgreSQL remains private even in development.
The worker sees only its own broker identity/vhost/network, never chart/product
DB credentials. Ordinary Sugar volumes are retained and never test-cleaned.

Fresh-volume init scripts create new isolated application databases. They do not
migrate an existing operator database or rerun on reused volumes. Merge required
new environment fields deliberately; do not delete old volumes to make init rerun.
For retained data, follow `docs/architecture/ehrfire-migration.md`: reviewed backup/
restore, writer drain, ownership/database mapping, isolated credential provisioning,
forward migrations and retained-history/audit/job checks before cutover.

Operator commands after the appropriate backup/provisioning review:

```bash
sugar --profile development compose exec --services ehrfire-api --options="python manage.py showmigrations --plan"
sugar --profile development compose exec --services pipeline-api --options="python manage.py showmigrations --plan"
sugar --profile development compose exec --services ehrfire-api --options="python manage.py migrate --noinput"
sugar --profile development compose exec --services pipeline-api --options="python manage.py migrate --noinput"
```

Production migrations remain explicit operator jobs, never container startup.
There is no automatic retained-data mover, safe job-drain/replay or rollback engine.
The `emrfire_tenancy` / `emrfire_fhir_store` migration identities stay unchanged;
do not rename applied tables/content types just to match new Python imports.

### Disposable tests only

```bash
scripts/test-integration.sh --disposable
scripts/restore-smoke-test.sh --disposable
```

The flag explicitly creates and removes only this run's fresh synthetic resources.
The harness generates a random project, rejects existing resources, external or
retained volumes/fixed names/writable host mounts, and discards inherited
application/DB secrets. It accepts no operator project or environment-file override.
No `down --volumes` is permitted for an ordinary Sugar project. Docker verification
is still blocked locally; guarded source is not successful restore evidence.

### Dependency and release gates

`check-m00-readiness.py --require-complete` rejects deferred original-scope
approvals; it is not an MVP engineering prerequisite. Clinical and public release
remain unapproved. `publication/components.toml` denies publication of every
component, and the image workflow builds without pushing/signing registry images.

Registry access and supported tools are needed to resolve real `uv.lock` and
`pnpm-lock.yaml`. Commit those locks, verify frozen installs and then make image/
CI installs frozen; current unlocked build definitions are provisional, not
reproducible release inputs. Do not downgrade declared pins to match the local
diagnostic libraries or infer incompatibility from missing DNS/cache artifacts.

## M09 shared controls and operational preparation

Both backends now install `ehrfire-security` for bounded requests, service-bound
absolute sessions, generation termination and safe framework HTTP logging.
Existing sessions require reauthentication after reviewed additive migrations.
Pipeline also enforces tenant pending-job limits and exposes private aggregate
operator snapshots. Offline inventory/recovery tools and a bounded synthetic
capacity probe add diagnostics, not a production pass. See
[MVP operations](mvp-operations.md) for limits, cutover and remaining gates.

## Production release contract

Staging and production require an environment-specific implementation that:

1. verifies signed source and digest-pinned SBOM-producing images;
2. injects secrets through short-lived platform identity, never committed files;
3. creates an encrypted backup and confirms restore metadata;
4. runs expand-compatible database migrations as a dedicated job;
5. deploys Django and worker processes on private networks with restricted egress;
6. verifies liveness, readiness, authorization denial, audit delivery, job reconciliation,
   confirmed RabbitMQ publication, worker readiness, duplicate/redelivery behavior,
   cancellation, terminal failure, queue latency/depth, and stuck-job alerts;
7. promotes only reviewed inactive workflow exports;
8. records release, approver, schema, model, workflow, and rollback versions;
9. verifies the exact third-party service register and required license/commercial approvals;
10. verifies the exact R5 core-package digest, selected profiles, generated
    manifest, schema migrations, and only approved capability, HiperHealth
    stage, pipeline, model, and country-pack versions;
11. rolls back application images or rolls forward data changes without destructive resets.

`HIPERCARE_ENABLE_EXTERNAL_EHR` and
`HIPERCARE_ALLOW_SYNTHETIC_WORKFLOW_ENQUEUE` remain `false` in staging and
production templates while superseded adapter/workflow code is retired. They
are not v2 activation flags. Selecting any future external EHR or n8n workflow
requires a new ADR, exact protocol/profile and license review, workload
identity, reconciliation, and deployment approval.

Do not deploy EHRFire clinically while the official FHIR package integrity
in `projects/ehrfire/packages/fhir-r5/fhir-package-lock.json` is unresolved. The
minimal R5 API is an implementation slice, not a production-ready FHIR server.

The Compose production profile is a topology reference for small controlled deployments, not a
claim of an approved production platform. WAF, rate limits, KMS, managed backups, workload identity,
network policy, observability redaction, and high availability must be supplied by the selected
platform.

The single Compose RabbitMQ service is not a production quorum architecture. Production must use
the reviewed odd-sized cluster or approved managed equivalent, TLS and rotated workload
credentials, private management access, explicit queue/dead-letter/retention
limits, and tested node-loss recovery. M08 implements durable intent/reconciliation source; M09 adds capacity guards
and aggregate diagnostics. Verify their actual runtime behavior before clinical work. The restricted AI
worker has no public listener and must keep model calls and HiperHealth
execution disabled until their gates are approved. Flower remains disabled in
production, and Beat must not be enabled until an exact schedule and owner are
approved.
