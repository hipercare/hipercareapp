# M07 — synthetic access governance and non-network web simulation

Date: 2026-09-16. **Milestone remains IN_PROGRESS.** This is generic synthetic
engineering evidence, not the approved non-AI clinical checkpoint.

## Source delivered

- **T01/T02:** expiring identity/link/role/relationship evidence and trusted
  provisioning hooks; grant/version, legal/emergency review records, policy,
  binding, revocation and decision models. Migrations 0002–0004 add tables,
  PostgreSQL immutable-row guards and an explicit policy-selection pointer.
  No real proofing or credential/provider integration is shipped.
- **T03/T04/T10:** default-disabled development/test engine intersects identity,
  membership, role, scoped assignment, explicit grant, purpose and exact pack.
  Core authorization v1.1 filters exact versions in SQL on all bounded read and
  reference paths. Changed versions inherit no permit; labels/unmarked admission,
  writes and unsupported operations deny instead of approximating safe redaction.
- **T05/T06/T08:** independent same-tenant synthetic self-read; direct/organization
  grant acceptance, narrowing, expiry, stale-version checks and terminal revocation.
  Fresh graph/epoch checks, ten-second decisions and no permit cache. This is not
  a real patient entitlement, interoperable Consent or authenticated grant API.
- **T12/T13/T14:** immutable chained decision/change evidence and integrity checks,
  separately selectable exact private synthetic pack, source boundary enforcement
  and positive/negative tests. Normal pack selection is still empty. Durable deny
  auditing and independent checkpoints remain open.
- **T15–T17:** `/demo/governance` in the separate React service, using generated
  design-only types with fixed invented data and no backend/PHI persistence. Terms,
  perspective, acceptance/revocation, expiry and stale-state conflicts are explicitly
  simulated. Semantic controls/focus/live status and reducer tests are maintained,
  not browser accessibility or clinical human-factors acceptance.

**T07/T09/T11/T18/T19:** actual Consent compilation, representative/emergency and
jurisdiction rules, clinical checkpoint approval and mobile clinical release stay
deferred. Evidence models do not implement or enable those permissions.

Detailed scope and interfaces are in the
[extension guide](../../extensions/ehrfire_access/docs/synthetic-governance.md).

## Local diagnostic environment

Every shell command activated Conda **hipercare**. Python **3.14.6** used the
existing ignored cached-library diagnostic helper, not a supported workspace
install: Django **6.0.5**, FHIR **8.2.0**, Pydantic **2.13.4**, pytest **9.0.3**.
Requirements still select Django **>=6.0.8,<6.1**, FHIR **8.3.0** and pytest **<9**.
No pins were lowered and no new dependency download/upgrade was attempted.
Pipeline diagnostics append cached drf-spectacular **0.28.0** after standard-library
paths as recorded in M06; this is not a lockfile or dependency acceptance.

Node is **26.6.0**, not the required Node 24. Direct Node tests run the pure
simulation/client code, not React/Vite/Vitest/browser acceptance. pnpm/declared
TypeScript dependency resolution, typechecking and full frontend builds remain
unverified. Docker was deliberately skipped per user direction.

## Executed results

| Suite                                                | Result                     | Limits                                                                                                         |
| ---------------------------------------------------- | -------------------------- | -------------------------------------------------------------------------------------------------------------- |
| Public EHR API/core                                  | **147 passed, 12 skipped** | SQLite; PostgreSQL guard/concurrency cases skipped                                                             |
| Access extension/private composition/policy registry | **30 passed, 1 skipped**   | Includes synthetic graph, grant, SQL scope and combined migration tests; PostgreSQL immutable-row test skipped |
| Independent Python client                            | **15 passed**              | Injected transport, no real workload provider                                                                  |
| R5 package                                           | **101 passed**             | Diagnostic model version, not official conformance                                                             |
| Generic compiler                                     | **45 passed, 1 skipped**   | Hypothesis unavailable                                                                                         |
| Standard-library script guards                       | **32 passed**              | Source/metadata checks, not runtime acceptance                                                                 |
| Pipeline API                                         | **28 passed**              | Cached-library diagnostics; separate database boundary unchanged                                               |
| Restricted worker                                    | **5 passed**               | No model calls or clinical execution                                                                           |
| Direct Node simulation                               | **4 passed**               | Acceptance/revocation, conflict, expiry and generated draft shape only                                         |
| Direct Node browser client                           | **2 passed**               | Mock fetch, not a deployed browser/backend integration                                                         |

New cases cover role-only denial, accepted direct and organization grants,
scoped organization assignment/role intersection, self-read independent of grant
revocation, SQL filtering before limits, exact historical/current versions,
unmarked/security-labelled admission denial, backend absence/production rejection,
tenant/object scope, changed membership/roles/link/relationships, unknown policy,
policy revocation without fallback, grant expiry/narrowing/stale transitions,
terminated governance actors, immutable facts, hash integrity and group rollback.
Core-only tests verify invalid/oversized version predicates, denied mutations and
target-version enforcement for reference search and resolution, without importing
the concrete extension. Nested decision recording preserves event sequencing.

Commands after explicit diagnostic setup included:

```bash
export PYTHONPATH="$PWD/projects/ehrfire/packages/client/src:$PYTHONPATH"
export TMPDIR="$PWD/.cache"
python -m pytest -p django -c projects/ehrfire/apps/api/pyproject.toml projects/ehrfire/apps/api/tests -q
python -m pytest -p django -c extensions/ehrfire_access/pyproject.toml services/ehrfire/tests extensions/ehrfire_access/tests extensions/hipercare_access_policies/tests -q
python -m pytest -c projects/ehrfire/packages/client/pyproject.toml projects/ehrfire/packages/client/tests -q
python -m pytest -c projects/ehrfire/packages/fhir-r5/pyproject.toml projects/ehrfire/packages/fhir-r5/tests -q
python -m pytest -c packages/pydantic-djmodel/pyproject.toml packages/pydantic-djmodel/tests -q
python -m pytest -c services/pipeline/worker/pyproject.toml services/pipeline/worker/tests -q
python -m unittest discover -s scripts/tests -p 'test_*.py'
node apps/web/tests/governance-demo.check.mjs
node packages/ehrfire-client/tests/client.test.mjs
python projects/ehrfire/scripts/generate-api-contracts.py --check
python projects/ehrfire/scripts/generate-event-schema.py --check
python projects/ehrfire/scripts/generate-support-matrix.py --check
python projects/ehrfire/packages/fhir-r5/scripts/generate_django_spike.py --diagnostic --check
python scripts/check-open-source-boundaries.py
python scripts/check-ehrfire-extraction.py
python scripts/validate-publication.py
python scripts/check-m00-readiness.py
git diff --check
```

Combined extension/reference Django checks and `makemigrations --check --dry-run`
use `access_test_settings` on the test PYTHONPATH. The combined migration graph
passes on disposable SQLite; PostgreSQL-only 0003 is a no-op there. Local Ruff
and targeted cached Prettier checks pass. CI/standalone source wiring now includes
the extension suite; no remote CI, wheel build or standalone install is claimed.
Generated M03 artifacts, API/client contracts and event schemas remain unchanged.
M00 metadata remains consistent with deferred clinical/release approvals.

## Open acceptance and explicit non-claims

1. **Identity and policy:** no OIDC/OAuth/PKCE deployment, proofing/assurance,
   external lifecycle termination, workload verifier, real patient entitlement,
   representative/legal/emergency authority, Consent compilation or reviewed
   jurisdiction rules exist. Same-tenant synthetic assertions are not identity
   proof. No clinical policy pack or real patient data is authorized.
2. **Clinical meaning:** classification is admission of an exact synthetic version,
   not resource-wide/retroactive sensitivity reclassification. Old admitted
   versions can remain readable under an explicit historical grant until revoked.
   Safe-redaction profiles, signed-content protection semantics, amendments,
   contribution, export and real care workflows remain disabled/unimplemented.
3. **Audit:** decisions in aborted transactions roll back; no durable denial sink,
   protected external checkpoint, FHIR AuditEvent export or patient transparency
   journey is delivered. Hash chains/ORM guards are not tamper-proof against DB
   owners, TRUNCATE or a trusted Python bypass.
4. **Runtime/versions:** exact locked dependencies, PostgreSQL guards/concurrency,
   role separation/recovery, full Node/pnpm/Vitest/typecheck/build, browser a11y,
   E2E/restart and official FHIR evidence remain open. Thirteen PostgreSQL skips
   and one Hypothesis skip are not successes. No full `scripts/check.sh` passed.
5. **Data/deployment:** no retained database was migrated, rewritten or deleted.
   New migrations ran only in disposable test databases. No Docker/container,
   production service, public package publication, clinical endpoint activation,
   queued clinical workflow or model call occurred. Default compositions remain
   denied; the new UI is deliberately disconnected simulation.
