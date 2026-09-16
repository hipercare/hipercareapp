# M05 — synthetic resource/profile foundation

Date: 2026-09-15. **Milestone remains IN_PROGRESS.** The maintained matrix is
complete as an inventory; no full clinical resource/profile row is accepted.

## Source delivered

- Five new foundation types use the existing mandatory-policy JSON repository,
  replay/ETag/history/tombstone lifecycle, bounded search and atomic evidence.
  REST remains limited to the original three experimental types.
- Six clinical candidates have offline structural fixtures only; repository and
  REST both reject their activation.
- Versioned bounded profiles and composition-required constraints, including
  contained resources; Must Support metadata is not treated as cardinality.
- Generic exact-pin terminology contracts, request-bound receipts and fail-closed
  validation before writes and at final commit. No real provider is selected.
- Immutable native relationship assertions and envelope hashes, never identity,
  compartment, stewardship-authority or access-grant proof.
- Policy-bound read-only inspection, static support command and generated
  28-resource/base-profile matrix with CI freshness checks.
- Additive migrations 0006–0008; separate foundation resource-change v2 schema
  without altering packaged v1 or selecting a network transport.

Contracts, settings and detailed limitations are in the extraction-local
[resource-support guide](../../projects/ehrfire/docs/resource-support.md).

## Executed local diagnostics

All commands ran with Conda `hipercare` activated. Its Python is **3.14.6**.
The local-only `.cache/m01-diagnostic-env.sh` adds cached library paths and disables
pytest plugin autoload; it is diagnostic plumbing, **not a supported install or
lockfile**. Actual libraries were Django **6.0.5**, `fhir.resources` **8.2.0**,
Pydantic **2.13.4** and pytest **9.0.3**. Declared requirements still include
Django **>=6.0.8,<6.1**, `fhir.resources==8.3.0` and pytest **>=8.4,<9**.
No pins were downgraded and no new dependency acquisition was attempted.

Commands (after activation and that explicitly diagnostic library setup):

```bash
export TMPDIR="$PWD/.cache"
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
python projects/ehrfire/scripts/generate-support-matrix.py --check
python projects/ehrfire/packages/fhir-r5/scripts/generate_django_spike.py --diagnostic --check
python scripts/check-open-source-boundaries.py
python scripts/check-ehrfire-extraction.py
python scripts/validate-publication.py
python scripts/check-m00-readiness.py
git diff --check
```

Results:

- **99 API/core tests passed, 11 PostgreSQL cases skipped.** New coverage includes
  all five foundation lifecycles, replay/ETag/history/tombstones, bounded name/token/
  reference searches, immutable target-version assertions, target type/tenant and
  object/property denial, and rollback on relationship construction failure.
- Required-profile/terminology absence prevents every chart side effect. Provider
  evidence is transaction-local, renewed on another write, preserved historically
  and not re-fetched on a read. A receipt expiring after outbox creation rolls the
  whole write back. Contained resources cannot bypass per-type requirements.
- All five new foundation and six candidate REST surfaces reject access, including
  under the test permit backend; no new resource is advertised in metadata. Static
  support uses zero DB queries; read-only inspection is minimal, audited and denied
  with no authorization backend.
- **101 R5 tests passed**, including 14 synthetic positive resources, six negative
  clinical-candidate cases, unknown/incompatible profile denial, required versus
  Must Support and narrowing overlays, modifier/Narrative rejection, exact pins,
  sanitized terminology failures and original display/text preservation.
- **45 generic compiler tests passed; one Hypothesis module skipped** (unavailable).
- **4 private composition/extension tests passed; 32 standard-library checks passed.**
- Django checks/migration drift passed. Disposable SQLite applied the migration
  graph; retained-history upgrade checks still pass. PostgreSQL-only 0008 is a
  no-op there, not proof of a functioning SQL evidence guard.
- Local Ruff 0.16.1 lint and format checks across maintained Python passed.
  Event/matrix/generator freshness, extraction/import/publication checks and diff
  whitespace passed. Existing M03 generated files and v1 event schema are unchanged.
- M00 readiness remains consistent with its intentionally deferred approvals;
  the successful metadata check is not a clinical sign-off.

## Unfinished acceptance and explicit non-claims

1. **Dependency/artifact acceptance:** actual locked requirements, standalone wheel
   installs, official R5 archive integrity, accepted generated persistence and
   official validator/IG fixtures/results remain open. Cached-library diagnostics
   are not an incompatibility finding or permission to lower requirements.
2. **Database/runtime:** Docker was skipped as requested. No PostgreSQL runtime,
   actual trigger/concurrency/role separation, service health or backup/recovery
   test ran. No retained database was migrated or deleted. Eleven PostgreSQL
   skips are not successes; migrations must be reviewed before retained-data use.
3. **Profiles/terminology:** registry mechanics are not an IG loader, FHIRPath or
   slicing engine. Only bounded Coding/presence rules exist. No approved real
   terminology artifacts, licensed provider or jurisdiction/tenant clinical overlay
   selection exists. Hash/review-reference fields do not verify an artifact or
   establish approval. `clinical_approved` remains false in every report.
4. **Clinical and attachments:** no first-client workflow, verified principal link,
   patient compartment/access grant, signing/amendment/patient-submission workflow
   or DocumentReference/Binary upload/download/scanning service was implemented.
   Native relationships/statuses are assertions, not clinical authority. These
   remain explicit M05/M07/client gates, not assumptions needed for generic work.
5. **Delivery and operations:** event v2 is a strict contract, not live delivery.
   No transport, new public endpoint, editable admin UI or frontend was enabled.
   Read-only inspection is not an OIDC integration or a full operations console.
6. **Other checks:** complete `scripts/check.sh`, frontend/pnpm/Node builds,
   independent installs, Pipeline/worker suites and container checks were not
   rerun; those components were not modified. No publishing or model calls occurred.
