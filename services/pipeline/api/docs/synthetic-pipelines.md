# Synthetic Pipeline lifecycle v1

Non-production MVP infrastructure only. This is **not** AI execution, clinician
credentialing, an EHR integration, clinical reasoning or a chart update.

## Ownership and activation

- `packages/pipeline-sdk` is an isolated no-I/O, dependency-free contract/plugin
  package. Private and unpublished; no licensing/publishing decision is implied.
- `hipercare.pipelines` owns immutable definition/safety manifests, runs,
  restartable steps, drafts, review decisions and blocked proposal intents.
  PostgreSQL `AsyncJob` is the authoritative execution state, not Celery results.
- The sole compiled allowlist is `synthetic-review/1.0.0`, plugin
  `synthetic-checklist/1.0.0`, safety `synthetic-no-model/1.0.0`. Exact hashes,
  versions, capabilities and input/output contracts are checked before execution.
  No arbitrary plugin import string, model/provider, chart writer, network or
  untrusted Python plugin is supported. Capability declarations are not a sandbox.
- `HIPERCARE_ALLOW_SYNTHETIC_PIPELINES` defaults false. It must be explicitly
  enabled in development/test/CI; staging and production deny even if set true.
  No deployment example silently enables it. No clinical policy is invented.
- The application worker uses the existing private `documents` queue. The
  **separate restricted HiperHealth worker** still registers no clinical/model
  task and does not install this SDK or chart ORM. Both remain non-public.

## Run and review contracts

`POST /api/v1/synthetic-pipeline-runs/` accepts only organization UUID and
idempotency UUID. The input is a fixed invented checklist; no patient, snapshot,
model, prompt, definition override or clinical content is accepted from HTTP.
The principal is the authenticated local session, never a request property.

`GET /api/v1/synthetic-pipeline-runs/{uuid}/` returns synthetic execution/review
state and a versioned fixed draft, not dispatch IDs, input references or chart
content. The authenticated GET establishes the normal session CSRF cookie.

`POST .../{uuid}/review/` accepts an idempotency UUID, exact expected run revision,
`accept`/`edit`/`reject`, and the corresponding fixed code `demo_unchecked` /
`demo_checked` / `demo_rejected`. Editing is intentionally a coded checklist
change, not free-text clinical drafting. Unknown properties, duplicate JSON
keys, non-finite constants and bodies over 8 KiB deny. Session CSRF is required;
all synthetic responses, including errors, are `no-store`.

Current active organization, account and physician-role membership are reloaded
at enqueue, claim, step read/commit, result completion, status/retry and review.
Only the requesting account can access/review its run; an administrator or worker
is not a review authority. These are **synthetic local-account roles**, not proof
of a clinician license or M07 chart permission. Tenant-first transaction locks
serialize local changes, followed by job/run/identity locks. No permit token or
cached decision rides the queue. Cross-tenant/run/property access tests deny.

A computation becomes `needs_review`; execution never creates a review.
Explicit review is append-only, binds actor/revision/draft hash and has exact
replay semantics: same request returns the same decision after reauthorization;
changed request/key or stale revision conflicts. Rejected drafts create no
proposal. Accepted/edited drafts create an immutable **blocked intent** only.
`AsyncJob.succeeded` means the synthetic computation was reviewed, not promotion.

`POST .../{uuid}/promote/` always returns conflict for authorized callers, hidden
not-found for unauthorized callers. It does not call EHRFire. The internal
`ProposedClinicalUpdate` record is NOT the generated EHRFire wire submission
contract: it has no approved clinical resource mapping or promotion route.
Approved clinician identity, current authority, input/current-version checks,
FHIR/profile/terminology validation and EHRFire-owned transactional promotion
are all still required. Do not implement chart ORM writes in Pipeline to bypass
these gates. No model or hidden reasoning is persisted; model/prompt provenance
is explicitly null in the no-model draft.

## Crash recovery and operator workflow

`JobDelivery` is committed atomically with job creation/manual retry, including
existing synthetic document jobs. The post-commit publish is just a fast path.
Broker failure leaves a queued job and sanitized delivery error, not an immediate
failed result. A confirmation is not worker acknowledgment. Unclaimed intents
are retried at least once with a 60-second publish lease, at most five attempts
per dispatch. Exhaustion becomes a retryable, sanitized authoritative failure.

A worker claims a queued job once, matching job/tenant/correlation/dispatch and
task type. A second live delivery cannot also claim it. The 90-second execution
lease exceeds the registered task's 60-second hard limit. Cooperative progress
renews a current lease, never an expired one. Recovery rotates dispatch ID;
old messages/completions are fenced. Each manual retry cycle has at most four
claims, with at most three manual retries. Recovery needs no prompt or result
on the broker. Completed steps/draft commits are reused only with matching
input/output/definition hashes. Partial uncommitted steps roll back; job claims
bound crash attempts even when a step's transaction never commits.

After reviewing/applying the additive migrations **and coordinating all API and
worker versions**, an operator must schedule a bounded periodic pass, for example
once every 15–30 seconds via its process supervisor (no scheduler is enabled here):

```bash
conda activate hipercare
uv run --package hipercare-core python services/pipeline/api/manage.py \
  reconcile_async_jobs --limit 100
```

Monitor oldest queued intent, delivery/claim attempts, expired leases and safe
failure codes without logging clinical context. Scale batch frequency/limits to
avoid backlog exhausting delivery bounds. These are source mechanisms, not
broker durability, service health or recovery acceptance evidence.

Pre-M08 queued jobs lack delivery intents: inventory/drain old workers and review
the jobs before an explicit bounded `--adopt-legacy` pass. That flag records missing
intents without deleting/changing input data. Re-run bounded passes as needed;
ordinary reconciliation does not infer intents for historical queued rows.
Legacy running rows with no lease are eligible for fenced recovery. Never run
mixed old/new workers, truncate jobs or delete volumes as an upgrade workaround.
No retained database migration or adoption was run during implementation.

## Snapshots, invalidation and audit

`snapshots.capture_references` uses the isolated generated EHRFire Python client.
A reviewed resolver must reauthenticate delegated context on **every call**;
there is no shipped resolver/transport or live snapshot pipeline. It binds
requesting actor, tenant, purpose, delegation, short expiry and recent capture;
it returns only exact resource versions/hashes and decision/policy/authority
references. The in-memory Bundle is discarded, not stored in Pipeline.
This adapter is tested with synthetic transport and is **not** wired into the
fixed-data run. Real retained snapshots need approved encryption/retention.

Pipeline events carry IDs, versions, classification and hash-linked sequence
only, and correlate via the job with append-only audit. A trusted-only
invalidation adapter can record idempotent tenant-bound event receipts and
invalidate runs on `authority_revoked`/`input_changed`; conflicting replay and
cross-tenant batches deny. Invalidation stops pending execution, retry, read and
review; it does not delete previous disclosures or immutable review evidence.
It is not an authenticated subscriber, Consent parser or newly enabled EHRFire
event. Actual two-service dependency mapping, revocation subscriptions, outbox
transport, official Provenance mapping and durable denial audit remain open.

ORM and PostgreSQL UPDATE/DELETE guards protect definition/draft/review/proposal/
event/receipt rows. Hash linking is not an independent checkpoint or protection
from database owners, TRUNCATE, trigger removal or hostile in-process Python.
PostgreSQL role separation/concurrency and broker/process-failure acceptance are
unverified locally; migration SQL is not proof of protection.

## Frontend and validation

- `/demo/pipeline`: no-network in-memory illustration, visibly marked simulation.
- `/synthetic-runs/{uuid}/review`: separate React client for the synthetic API,
  requires an authorized session/run and CSRF, preserves review idempotency on
  uncertain responses. It never creates authentication or clinical authority.
- DTOs are generated from versioned Pipeline OpenAPI by
  `scripts/generate-pipeline-client.py` (schemas-only, fail on unsupported shapes).
  CI checks canonical output; generated formatting is owned by the generator.
  This replaces the former minimal checked-in DTO generation command, not the
  accepted pnpm/uv toolchain. It does not claim runtime schema validation.

See `docs/validation/m08-synthetic-pipelines.md` for actual diagnostic evidence
and unexecuted acceptance gates. Continue activating Conda `hipercare` and
skipping Docker; no real patient data or provider calls are authorized.
