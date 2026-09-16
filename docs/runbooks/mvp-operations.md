# M09 synthetic MVP operations

This runbook covers generic, non-production infrastructure only. No clinical
workflow, provider, state/country policy, identity provider, region, RPO/RTO or
SLO is selected. Production use, real patient data and model calls remain denied.
Use Conda `hipercare`; Docker remains skipped in this implementation environment.

## Request and identity boundaries

Both Django backends install the independently reusable Apache-2.0
`ehrfire-security` package, with separate databases, keys, cookie names and
service IDs. It has no chart ORM, private imports or clinical authorization.
Pipeline consumes this public interface, never EHRFire's chart database.

The default engineering ceilings are 1 MiB bodies, 4 KiB request targets and
300 requests per 60-second fixed window per service/account (or actual server
peer if anonymous). These are configurable reviewed Python composition values,
not approved production capacity or clinical policy. Forged tenant/forwarded
headers cannot create rate buckets. Private shared cache failure denies with
503; excess returns 429/Retry-After. Test compositions disable rate counting
for fixtures that share IP/process state, while dedicated tests exercise it.

LocMem protects one process only. Distributed enforcement needs a privately
reachable atomic shared cache with certificate/hostname-verified TLS; neither
Redis topology nor certificates are selected here. Reverse proxies must sanitize
forwarded headers and enforce TLS, streaming bytes, timeouts and connection
limits. Django middleware cannot prevent ASGI/server body spooling or provide a
WAF/global denial-of-service boundary. Fixed windows permit boundary bursts.
No content logging or clinical resource search expansion is authorized.

HTTP responses through the guard are no-store, no-referrer and nosniff; failures
use generic JSON for Pipeline and API-owned OperationOutcome for EHRFire.
Versioned OpenAPI documents infrastructure/session/capacity errors. Framework
HTTP logging removes exception traces, requests, URLs, headers and arbitrary
extras, retaining only safe status/correlation metadata. This is not a sanitizer
for arbitrary custom, model, proxy or library logs; independently review them.

## Session cutover and termination

New logins bind an absolute issue time, service ID and DB-backed generation.
The default maximum is 15 minutes with browser-session cookies in both supplied
compositions; the server enforces absolute lifetime independently of browser
behavior. Unknown/missing/foreign binding, expired time, disabled authentication
or a terminated generation grants no session access. New login creates no tenant,
physician or clinical grant. Existing pre-M09 sessions need reauthentication.

After reviewing backups and coordinating API upgrades, explicitly apply the new
`ehrfire_security.0001/0002` migrations to **each** service database with that
service's operator credentials. These add only session fences/termination
metadata. Do not migrate at container startup, rewrite legacy chart labels or
recreate volumes. No retained migration has been run for this milestone.

Trusted operators can terminate an account's sessions in one service:

```bash
conda activate hipercare
uv run --package hipercare-core python services/pipeline/api/manage.py \
  terminate_service_sessions --user-id ACCOUNT_ID --reason incident
# With the separate EHRFire composition/environment, use its manage.py instead.
```

Never use a username, patient identifier or credential as `ACCOUNT_ID`. The
command emits only a generic completion message and stores immutable termination
metadata. It does not grant administrative access. Review operator access and
reason codes; there is no public termination HTTP endpoint. Coordinate EHRFire,
Pipeline and the future IdP for a global incident. Password/account/workforce
changes must use the reviewed termination workflow; direct SQL changes are not
an identity lifecycle. In-flight authorized requests and bearer/workload tokens
are not retroactively terminated by a session fence. OIDC/PKCE, workforce
proofing, delegated tokens and workload rotation remain unimplemented.

`manage.py check --deploy` checks hosts, secure host-only cookies, key length,
no unreviewed key fallback, PostgreSQL verified TLS, Redis certificate/hostname
options and other configuration. The supplied compositions have no
`EHRFIRE_SECURITY_DEPLOYMENT_CHECKS` identity/workload verifiers and fail that
production gate. Another reviewed consumer may inject its own Django Error-list
checks without modifying the reusable package. Configuration checks do not
verify actual identity, trust chains, roles, live networks or release approval.

## Pipeline backpressure and reconciliation

Pending queued/running/needs-review jobs share a provisional ceiling of 100 per
tenant. Creation and manual retry enforce it under the existing tenant lock;
denial rolls back new job/retry/dispatch state, while exact idempotent replay is
still available. This is not a throughput or retention policy. Review backlog
counts too. Do not raise limits or delete jobs merely to clear an incident.

```bash
uv run --package hipercare-core python services/pipeline/api/manage.py job_operations_snapshot
uv run --package hipercare-core python services/pipeline/api/manage.py reconcile_async_jobs --limit 100
```

The first command is read-only, private operator tooling: fixed-vocabulary counts,
due intents, expired leases, exhaustion and oldest-intent age, with no account,
tenant, job, chart or output identifiers. It explicitly does not prove broker
health or an SLO. Restrict access to aggregate operational reports too. The second
command is M08's bounded mutating reconciliation, requiring a reviewed operator
schedule. Legacy adoption remains explicit; follow the
[Pipeline guide](../../services/pipeline/api/docs/synthetic-pipelines.md).

Before any production RabbitMQ activation: select reviewed TLS credentials,
vhosts/ACLs, odd-sized failure-domain topology or equivalent, queue limits,
dead-letter/replay retention, poison-message handling and safe identifiers-only
routing. Test confirmed publication, redelivery, node/process loss, bounded
retries, cancellation, reconciliation and concurrency. Do not enable deprecated
nonexclusive temporary queues or expose management/Beat/Flower. None of that
runtime verification ran here; no topology/credentials were selected.

## Capacity, recovery and supply-chain evidence

```bash
uv run --package hipercare-core python scripts/measure-synthetic-capacity.py --samples 20
uv run --package hipercare-operations-kit python -m operations_kit readiness --root .
```

Capacity diagnostics refuse inherited database/broker/cache/secret coordinates,
assert SQLite `:memory:` and memory broker configuration before migrations, and
create only fixed synthetic runs/reviews in a throwaway process. Samples are
bounded to 1–100. They measure sequential SQLite/eager/mocked lifecycle and a
body-guard microbenchmark, not FHIR searches/snapshots or real network capacity.
Records include actual timings, runtime and script hash; no production SLO follows.
Clinical policy-filtered load, projection growth, event/audit pressure, hostile
concurrency and actual production limits need separate measured evidence.

Readiness inventories local metadata, absent/unverified locks and Docker base
image digests. Exit **2** is intentional: all release controls remain unverified.
It does not run a vulnerability/license scan, resolve newest compatible releases,
generate a resolved SBOM, sign images or authorize publication. Resolve exact
locks/builds, scan dependencies/images, verify provenance/signatures/licenses and
complete independent review in an approved environment. Never downgrade versions
because registry access or a runtime is unavailable.

The private `operations-kit` also compares complete, bounded synthetic recovery
inventories: chart versions; authority/audit/outboxes; Pipeline jobs/reviews/
outboxes; object inventory; configuration. It requires one recorded barrier and
compares counts/logical hashes plus actual artifact byte hashes, rejecting drift,
missing components, corruption and unsafe paths. It never executes a backup,
restore, deletion, decryption or migration. An asserted hash/barrier cannot prove
collector honesty, actual quiescence, restore correctness or encryption.

Before a real drill, accountable operators must select and verify encryption/KMS,
rotation, isolated targets/credentials, cross-service writer barriers, complete
logical verification, legal retention/holds and approved RPO/RTO. Restore to new
isolated targets, verify immutable versions/history/audit/authority/jobs/outboxes
and object references, then rehearse reconnect/replay/rollback without deleting
source data. Never place real backups, keys or clinical content in source or CI.
No encrypted/database restore or recovery objective is proven by current fixtures.

## Incidents, accessibility and release decisions

For the MVP, label simulations, use invented data and record issues without raw
clinical content. For future production, assign actual incident command,
privacy/security/clinical/release owners and independent escalation paths; rehearse
identity termination, safe audit preservation, broker containment, restore and
reopening access. Notification, retention, patient-rights and clinical response
requirements belong to the selected jurisdiction/client review—none are invented
in identity-only country packs. Obtain real accessibility/human-factors/training
review and signed release decisions for the chosen workflow, not a blanket US
clinical-readiness claim. See [incident response](incident-response.md).

M09's production exit is not met. See
[validation evidence](../validation/m09-mvp-hardening.md) and task-level `PLAN.md`
labels. Optional clinical resource/search/import/prescribing/integration expansion
is deliberately deferred rather than silently enabled for this infrastructure.
