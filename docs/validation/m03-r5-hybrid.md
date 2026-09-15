# M03 — bounded R5 hybrid implementation and evidence

Date: 2026-09-15. Local commands activated Conda `hipercare`. Docker work was
skipped as requested. No retained database, API route, policy permission, backend
installed-app list, production migration or publication setting changed.

## Implemented source

- Strict bounded artifact inspection, independently reviewed digest requirement,
  immutable content-addressed caching and strict archive-byte verification.
  The package initializer is lazy so metadata tools need no model dependencies.
- External registered `fhir_hybrid/1.0.0` policy, selected/residual field inventory,
  exact installed-version/model-file/implementation fingerprints, base resource/
  profile allowlists, and R4/R4B/STU3 import checks (including from-import and
  literal dynamic-import forms). No generic-converter domain dependency added.
- Static projection DTOs and generated inactive Django models for Patient,
  Observation and selected names/identifiers/codings/concepts/quantities/components.
  This is an explicit bounded DTO adaptation, not generation of the entire FHIR
  class graph. Unselected accepted fields are enumerated and preserved as JSON.
- Dedicated Reference representation/inventory: original value, source path,
  form, target hints/version, identifier and unresolved status. Never fetches,
  dereferences, guesses a tenant or substitutes a chart FK for a FHIR reference.
- Decimal-aware bounded JSON parsing, omission/primitive-extension alignment,
  exact scalar/partial-date/offset lexemes and ordered relations. The snapshot
  encoding is local and **does not replace the existing chart hash algorithm**.
- Source-derived choice discriminators and SQL coherence/exclusivity constraints;
  explicit extension/contained preservation; narrow passive XHTML acceptance and
  escaped-text-only preview. Unsupported narrative is rejected, not silently
  rewritten; no XML external entities or network content are processed.
- Tenant/version-bound create/read test adapter, original snapshot/hash versus
  reconstructed projection checks, complete reference-inventory checks and
  rollback on disagreement. The uninstalled adapter is not clinical authorization,
  an update/snapshot protocol, the canonical chart or production immutability.
- Golden source/manifest, fresh generation `--check`, synthetic/profile/hostile
  fixtures and database/upgrade-proposal tests wired into CI/full checks.

See the package [README](../../projects/ehrfire/packages/fhir-r5/README.md) for
commands, exclusions and the consulted primary sources: [R5 JSON](https://hl7.org/fhir/R5/json.html),
[R5 References](https://hl7.org/fhir/R5/references.html), and
[R5 Narrative](https://hl7.org/fhir/R5/narrative.html). These web documents informed
mapping rules; they are not a downloaded, integrity-verified package archive.

## Actually run

- Python 3.14.6 from activated Conda `hipercare`.
- The existing ignored diagnostic library paths exposed **fhir.resources 8.2.0,
  fhir-core 1.1.5, Pydantic 2.13.4, Django 6.0.5, pytest 9.0.3**. These are not the
  declared `fhir.resources==8.3.0` / `Django>=6.0.8` / pytest `<9` install. Pins
  were not changed; generated metadata explicitly records `accepted_inputs=false`.
- **47 R5 package tests passed**, including the four original registry tests.
  The database subprocess generated and applied an initial migration in a new
  temporary SQLite database, ran Django checks and migration drift checks, and
  completed **eight persisted Patient/Observation round trips**. It tested
  cross-tenant/wrong-version access, duplicate versions, choice constraints,
  projection/state tampering, snapshot divergence and transaction rollback.
- EHR API regression diagnostics: **28 passed, two PostgreSQL-only tests skipped**.
  This checks that lazy package imports and the new uninstalled source do not
  change the retained bounded kernel's behavior; it is not approved-matrix evidence.
- Generic converter regression diagnostics: **45 passed, one Hypothesis module skipped**.
  The **31 standard-library foundation tests**, full maintained Python Ruff lint/format,
  publication/import/extraction checks and `git diff --check` pass. Metadata-only
  FHIR validation passes without claiming archive verification.
- Fresh `--diagnostic --check` passes against generated source/manifest. Strict
  metadata verification and default generation correctly fail with unresolved
  official integrity. No strict generation or official-validator pass is claimed.

Commands were run after:

```bash
source /home/xmn/miniforge3/etc/profile.d/conda.sh
conda activate hipercare
source .cache/m01-diagnostic-env.sh  # Diagnostic paths, not dependency installation.
export TMPDIR="$PWD/.cache"
```

```bash
python projects/ehrfire/packages/fhir-r5/scripts/generate_django_spike.py --diagnostic --check
python -m pytest -c projects/ehrfire/packages/fhir-r5/pyproject.toml projects/ehrfire/packages/fhir-r5/tests -q
python -m pytest -p django -c projects/ehrfire/apps/api/pyproject.toml projects/ehrfire/apps/api/tests -q
```

Local urllib requests for the official archive at
`https://packages.fhir.org/hl7.fhir.r5.core/5.0.0` and exact Python release metadata
at `https://pypi.org/pypi/fhir.resources/8.3.0/json` both failed with
`Temporary failure in name resolution`. No artifact bytes/digest were obtained.
`fhir-package-lock.json` is unchanged with `integrity: null`. Synthetic tarfiles
in unit tests are intentionally fake and must never be treated as official inputs.

## Still open — M03 is not complete

1. Obtain and independently review the actual official archive/digest, cache it,
   verify the selected StructureDefinitions, and update the real lock (T01).
2. Resolve/install the required matrix and regenerate accepted artifacts against
   that matrix and archive. The diagnostic `--check` is intentionally sensitive to
   dependency/source fingerprints; a later install needs reviewed regeneration,
   not an unrecorded downgrade (T02/T06).
3. Run locked package/standalone/PostgreSQL checks and add actual official fixtures
   where licensing/provenance permits; current fixtures are synthetic (T07).
4. Run an approved exact official-validator build with known input/cache/terminology
   settings, record its version/digest, archive/profile/input hashes and outcomes,
   and test real projection-schema upgrades against retained synthetic data (T08).
   No validator build was selected or run; no conformance or clinical approval is
   inferred from base-profile allowlists or Pydantic success.
5. M04 must integrate projections with existing authorization, immutable resource
   versions, references, audit/outbox and lifecycle transactions. The current
   `ProjectionSnapshot` is solely an uninstalled test envelope. No clinical
   composition may install the diagnostic app to bypass these outstanding tasks.

M01 locks/container acceptance and M02 property/matrix/build acceptance remain
open. Generic synthetic engineering may continue; this record does not waive
clinical, privacy, data-preservation or publication boundaries.
