# ADR 0009: Celery owns application-internal asynchronous execution

- Status: Accepted and implemented as a synthetic-only first milestone
- Date: 2026-08-27
- M08 implementation update: 2026-09-16 (delivery/recovery source; runtime acceptance open)

## Context

n8n was selected before the application distinguished internal computation
from external integration choreography. Letting n8n route HiperHealth,
document processing, or application jobs would duplicate authorization and job
state outside Django and increase the amount of clinical data retained in a
low-code system. The updated architecture proposal instead puts Celery between
Django and private application services and restricts n8n to external
integrations.

Celery 5.6.3 is the first release line used here because its release notes
include initial Python 3.14 support. Celery documents Django post-commit task
publication and requires publisher confirms for RabbitMQ quorum queues.
RabbitMQ documents that quorum queues require publisher confirms and a majority
of members for their intended data-safety guarantees.

## Decision

- `AsyncJob` in PostgreSQL is authoritative for tenant, requester, type, state,
  progress, idempotency, correlation, dispatch attempt, opaque input/output
  references, sanitized failure classification, cancellation, and review
  state. Celery has no result backend.
- One centralized Django service authorizes and creates a job in a transaction,
  then publishes from `transaction.on_commit()`. Broker messages contain only
  `job_id`, `tenant_id`, and `correlation_id`; Celery's task ID matches the
  persisted dispatch ID. Clinical content, object contents, prompts, model
  results, credentials, and tokens are prohibited from broker messages.
- Celery 5.6.3 is a direct BSD-3-Clause dependency in the Django image.
  RabbitMQ 4.3.5 is an unmodified private MPL-2.0 service. The `documents`
  queue is durable and quorum-backed, publisher confirms are enabled, worker
  acknowledgements are late, task results are ignored, and PostgreSQL records
  terminal failure.
- Celery's connection-scoped control and event queues are explicitly
  non-durable and exclusive. RabbitMQ 4.3 rejects Celery 5.6's default
  non-durable, non-exclusive temporary queue shape; HiPerCare does not enable
  RabbitMQ's deprecated `transient_nonexcl_queues` compatibility switch.
- A general worker consumes only `documents`. It has no external egress and
  receives no model/provider credential or Redis credential. ADR 0010 adds a
  separate restricted `ai` worker/queue without registering a clinical AI
  task. The document task uses bounded retries, backoff with jitter, a 45-second
  soft limit, a 60-second hard limit, tenant/correlation/dispatch validation,
  cooperative cancellation, safe error codes, and deterministic idempotent
  synthetic output.
- The first API slice accepts only
  `urn:hipercare:synthetic-document:*` references and is enabled only in local,
  test, and CI templates. It never loads a document. Completion produces an
  opaque synthetic result and enters `needs_review`; it cannot mutate a chart.
- Flower is an optional loopback-only development diagnostic with no persistent
  volume. Celery Beat is in a disabled-by-default Compose profile with an empty
  schedule. Neither is a production control plane.
- AI recommendation provenance now references `AsyncJob`, not an n8n
  `WorkflowJob`. The HiperHealth stage-envelope contract is v2 and identifies
  a Celery-originated job, tenant, and correlation ID without an n8n callback.
  No AI task or stage execution is enabled.
- `WorkflowJob`, its outbox, and n8n callbacks remain exclusively for approved
  external EHR/partner/import/export coordination. The only registered n8n
  skeleton is an inactive external-integration router.

## M08 delivery and review implementation update

M08 supersedes the post-commit-only delivery implementation: `JobDelivery`
intent now commits with `AsyncJob` creation/retry. Post-commit publishing is a
fast path; an operator-scheduled bounded reconciler handles lost callbacks,
broker failures, unacknowledged delivery and expired execution leases. Single
queued claims and rotated dispatch identities fence duplicate/stale workers;
manual retries and poison delivery exhaustion remain bounded. This is source
and synthetic diagnostic evidence, not proof of operational crash safety.

The application worker also supports one explicitly enabled fixed no-model
checklist pipeline. Its private SDK has no I/O or chart entities; results need
an explicit authorized synthetic account review. Accept/edit/reject APIs create
immutable decisions and blocked proposal intents, never EHRFire writes. The
restricted HiperHealth worker still has no registered clinical/model task.

See [the Pipeline operational guide](../../services/pipeline/api/docs/synthetic-pipelines.md)
for lease bounds, scheduler/adoption requirements and coordinated migration.
No retained migration, broker/process recovery or production verification was
performed. The two-backend isolation and identifier-only message decision is
unchanged. All clinical/provider approvals remain separate gates.

## Reliability limits and production gates

`transaction.on_commit()` prevents a worker from observing uncommitted rows,
but it is not a transactional broker outbox. A process failure after database
commit and before confirmed publication can leave a queued job undispatched.
M08 implements durable intents/reconciliation in source. Before production,
operate and verify that dispatcher with PostgreSQL and exercise actual
process-crash, broker-redelivery, duplicate-delivery and stuck-job recovery
tests; local eager/mocked tests do not close this gate.

The single RabbitMQ container in Compose can validate protocol behavior but
cannot provide quorum fault tolerance. A production design needs an odd-sized
cluster (normally three nodes), independent failure domains, encrypted
transport, restricted management access, tested backup/recovery, queue limits,
dead-letter policy, alerts, and load/security review. Python 3.14 support in
Celery is still described upstream as initial, so the exact dependency set must
pass worker-crash and load testing before clinical activation.

No live OCR, object-store fetch, notification, embedding, AI execution, model
provider call, or external EHR write is approved by this decision.

## References

- [Celery: First steps with Django](https://docs.celeryq.dev/en/stable/django/first-steps-with-django.html)
- [Celery configuration and quorum queues](https://docs.celeryq.dev/en/stable/userguide/configuration.html#task-default-queue-type)
- [Celery control and event queue configuration](https://docs.celeryq.dev/en/stable/userguide/configuration.html#remote-control-commands)
- [Celery 5.6 change history](https://docs.celeryq.dev/en/stable/changelog.html)
- [RabbitMQ queue durability and exclusivity](https://www.rabbitmq.com/docs/queues#durability)
- [RabbitMQ quorum queues](https://www.rabbitmq.com/docs/quorum-queues)
- [RabbitMQ acknowledgements and publisher confirms](https://www.rabbitmq.com/docs/confirms)
