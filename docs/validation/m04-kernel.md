# M04 — synthetic transaction and delivery infrastructure

Date: 2026-09-15. **Milestone remains IN_PROGRESS.** Local source and diagnostic
tests do not establish PostgreSQL, official FHIR, live delivery or clinical use.

## Scope delivered

- Core policy scope binds source/target decisions to the repository transaction;
  direct model writes and consumer imports of new internals are guarded.
- Immutable version envelopes retain explicit unassessed stewardship fields,
  asserting-principal/native-source evidence, policy revision and R5 Provenance.
  Internal R5 AuditEvent snapshots, version hashes and per-tenant audit chains
  link evidence without clinical payloads or search terms in delivery/audit.
- Reference inventories retain original values, paths and acceptance-time target
  versions. Target permission is checked before lookup and before commit. Active
  incoming references prevent deletion, including sources with legacy indexes.
- Current-index repair is policy/ETag-bound and atomic with audit. Bounded search
  semantics are versioned; full FHIR date/range/quantity semantics are not claimed.
- A gated bridge writes/compares static projections inside the kernel transaction.
  Missing/unaccepted artifacts fail closed; neither backend installs projections.
- Packaged/generated resource-event v1 schema and strict validator; EHR-owned
  polling dispatcher with fenced leases, backoff, dead letters, aggregate health,
  missing-event detection and consumer-local atomic receipts. No live transport
  is selected and no Pipeline task/chart database sharing was introduced.
- Additive migrations 0003–0005 preserve retained identities/history and never
  fabricate legacy evidence. PostgreSQL trigger/role-check source and tests are
  included, **not executed locally**. No retained database was migrated.

See the portable [EHRFire operations guide](../../projects/ehrfire/docs/kernel-operations.md)
for exact contracts, legacy semantics, selected polling mechanism and limitations.

## Executed diagnostics

Every shell command activated Conda `hipercare`. Its Python is **3.14.6**.
The environment still lacks the declared installed matrix. Tests explicitly used
the existing ignored diagnostic `PYTHONPATH` helper, with **Django 6.0.5,
fhir.resources 8.2.0, Pydantic 2.13.4 and pytest 9.0.3**, not declared
Django >=6.0.8/FHIR 8.3.0/pytest <9. No dependency pin was downgraded and no new
locked/clean install was established in this milestone.

Commands (after activating `hipercare`, sourcing `.cache/m01-diagnostic-env.sh`
and setting `TMPDIR="$PWD/.cache"`):

```bash
python -m pytest -p django -c projects/ehrfire/apps/api/pyproject.toml \
  projects/ehrfire/apps/api/tests -q
python -m pytest -c projects/ehrfire/packages/fhir-r5/pyproject.toml \
  projects/ehrfire/packages/fhir-r5/tests -q
python -m pytest -c packages/pydantic-djmodel/pyproject.toml \
  packages/pydantic-djmodel/tests -q
python -m pytest -p django -c projects/ehrfire/apps/api/pyproject.toml \
  services/ehrfire/tests extensions/ehrfire_access/tests \
  extensions/hipercare_access_policies/tests -q
python -m unittest discover -s scripts/tests -p 'test_*.py'
DJANGO_SETTINGS_MODULE=ehrfire_api.settings_test python -m django check
DJANGO_SETTINGS_MODULE=ehrfire_api.settings_test python -m django makemigrations --check --dry-run
python projects/ehrfire/scripts/generate-event-schema.py --check
python projects/ehrfire/packages/fhir-r5/scripts/generate_django_spike.py --diagnostic --check
python scripts/check-open-source-boundaries.py
python scripts/check-ehrfire-extraction.py
python scripts/validate-publication.py
python scripts/check-m00-readiness.py
git diff --check
```

Results:

- **64 EHR API/kernel/outbox tests passed; 10 PostgreSQL tests skipped.** Coverage
  includes retained history, create replay, stale ETags, delete/restore denial,
  all newly introduced create steps (including partial reference/search writes),
  update/delete/reindex rollback, hidden-target/decision revocation, historical
  references, target deletion, index tampering and unaccepted projection denial.
- Receipt handler failure, conflicting envelopes, independently bound tenant,
  lost-ACK redelivery, stale lease fencing, retry/dead letters and final-attempt
  crash handling pass as **state-machine diagnostics**, not process/network tests.
- **47 R5 tests passed**; diagnostic generation matches unchanged inputs.
- **45 generic compiler tests passed; one Hypothesis module skipped** (unavailable).
- **4 private composition/access-extension tests passed**.
- **32 standard-library repository checks passed**.
- Django checks and migration drift: no issues/changes. Disposable SQLite migration
  upgrade retains old payload/hash/identities and explicitly empty old evidence.
- Local Ruff 0.16.1 lint/format, schema freshness, import/extraction/publication
  checks and diff whitespace pass. M00 checker continues to report its deliberately
  deferred approval gates, not approval or clinical readiness.

## Unexecuted or incomplete acceptance

1. **PostgreSQL/Docker:** no PostgreSQL executable was found in the inspected local
   paths; Docker was skipped as requested. Ten PostgreSQL cases (create/update,
   reference-delete and claim races, direct evidence deletion guards and deferred
   event requirement) are skipped, not passed. SQL compilation/guard behavior,
   actual backup/restore, table-owner/runtime separation, constraints under load
   and real process crash/recovery remain unverified.
2. **Dependency/artifact gates:** previous unresolved installs/locks remain open;
   no new exact-matrix install was attempted. Official archive integrity is still
   unresolved, checked-in projections still declare diagnostic inputs, and no
   official validator or approved projection migration/rebuild was run.
3. **Clinical/policy:** no clinical workflow, Consent projection, terminology,
   signed/amended/restore policy or jurisdictional retention is enabled. Unassessed
   metadata does not solve these decisions. External policy changes still need a
   reviewed atomic revocation protocol; final freshness checks alone are not it.
4. **Delivery:** polling/receipt mechanics exist but no authenticated network
   adapter, workload identity, supervision/alerts, operator-retry audit or live
   producer/consumer integration is selected. No exactly-once/order guarantee or
   eventual delivery despite abandoned dead letters is claimed. Clinical/Consent
   event types remain unimplemented until their transitions exist.
5. **Tamper resistance:** ordinary PostgreSQL UPDATE/DELETE guards do not stop
   owners/superusers, disabled triggers or TRUNCATE. Hashes are not signatures or
   independent WORM evidence. Current application-owner configuration fails the
   intended separated-role gate; independent checkpoints/retention remain open.
6. **Other checks:** frontend/Node/pnpm, complete `scripts/check.sh`, independent
   wheel installs and container/broker/service-health checks were not run. No
   public artifact was published, secrets copied or retained data deleted.
