# M02 — generic graph compiler and persistence evidence

Date: 2026-09-15. Scope: synthetic, non-production, domain-neutral package work.
The user explicitly requested **activation of Conda `hipercare` for local
commands** and skipping Docker work for now. M01's Docker acceptance remains
pending; it was not run or waived by this milestone.

## Source delivered

- `packages/pydantic-djmodel/src/pydantic_djmodel/ir.py`: recursive type/model IR,
  dependency-first traversal with cycle edges, nullable/omitted fields, nested
  aliases/discriminators, literals/enums, scalar/temporal/decimal/URI constraints,
  external-value markers, source validators and normalized core-schema hashes.
  Unsupported constructs fail explicitly; no domain mapping is embedded.
- `generator.py`, `naming.py`, `validators.py`: static model source, bounded
  SQL/constraint names, collision checks, explicit precision/default handling,
  protected component relations and ordered child tables. Scalar/temporal checks
  and ordinal uniqueness are persisted; arbitrary source validators remain
  Pydantic validation, not automatically compiled SQL.
- `profiles.py`: versioned `default` and explicit `preserve` policies plus
  consumer registration. Unsupported strategies and implicit JSON policy deny.
- `codec.py`, `mapping.py`: tagged-value v1, explicit trusted type registry,
  atomic **create/reconstruct**, source-schema freshness checks, presence and
  typed scalar preservation verified against SQL projections, contiguous order,
  source validation, rollback on loss/failure. Static classes are imported; no
  model class is generated during application startup.
- Manifest v3 records generator version/supplied commit, installed runtime
  versions, policy identity/version, selected consumer metadata and input/config/
  source/binding hashes. Unknown commit or absent optional Django is `null`, not
  fabricated. Existing v2 artifacts are not automatically upgraded.
- `cli.py`, packaged `config.schema.json`, console entry point: `inspect`,
  `generate`, `check`, `diff`, `schema`; exit codes 0/1/2. Diff outputs review-only
  migration proposals; nothing applies a migration or guesses a safe rename.
- Golden/config tests, negative cases, Hypothesis properties, disposable SQLite
  migration/round-trip tests and an isolated wheel/sdist validation script.
  CI/full-check explicitly import Hypothesis so absent property dependencies
  cannot silently pass that acceptance path. A no-container standalone generator
  CI job is defined, **not claimed to have run**.

## Actually executed

Every local shell invocation activated `hipercare` first. The environment's
interpreter is Python **3.14.6**. The activated environment does not itself have
Django/Pydantic/pytest installed. A real `uv` installation attempt targeting a
new ignored environment failed on public-registry DNS before installing them.

Available local libraries were then exposed through the existing ignored
`.cache/m01-diagnostic-env.sh` for **diagnostics only**, using the activated
`hipercare` interpreter. They are:

| Component  | Diagnostic version | Acceptance limitation                                          |
| ---------- | ------------------ | -------------------------------------------------------------- |
| Python     | 3.14.6             | Required major baseline                                        |
| Pydantic   | 2.13.4             | Within declared range; not a resolved locked matrix            |
| Django     | 6.0.5              | Older than the declared `>=6.0.8,<6.1`; requirements unchanged |
| pytest     | 9.0.3              | Outside the declared test requirement `>=8.4,<9`               |
| Hypothesis | unavailable        | Property module skipped locally; required in full CI           |
| Ruff       | 0.16.1             | Local lint/format executable                                   |
| uv         | 0.10.10            | Located outside PATH; no package-install success inferred      |

Commands/results:

```bash
source /home/xmn/miniforge3/etc/profile.d/conda.sh
conda activate hipercare
# Diagnostic-only source/library paths, not an install or dependency downgrade:
source .cache/m01-diagnostic-env.sh
export TMPDIR="$PWD/.cache"
python -m pytest -c packages/pydantic-djmodel/pyproject.toml packages/pydantic-djmodel/tests -q
```

**45 passed, 1 skipped** (the unavailable Hypothesis module). The original seven
regression tests pass; two assertions were intentionally updated for ordered-list
support and the explicit tagged JSON representation. The suite also exercises
both CLI output files, stable writes, schema diffs, policy hooks and rejection,
recursive graphs, precision/URI/temporal constraints, enum-union identity and
safe type-registry decoding.

The persistence test emits source **before** Django initialization into a newly
created test-only app, runs Django checks, creates/applies its initial migration
to a new disposable SQLite file, checks migration drift, and performs **25
persisted round trips**. These include aliases, omitted versus explicit null,
null/empty/nonempty ordered collections, scalar/component lists, bytes,
Decimal lexical precision, datetime offsets, maps, tuple/set/frozenset, union
branches and finite recursive models. Negative checks cover stale schemas,
projection tampering, non-contiguous/duplicate ordinals, numeric DB constraints,
source-validator rejection, late-failure rollback and cyclic values. No retained
application database or existing migration was changed.

Ruff lint/format and `git diff --check` pass. The 29 standard-library repository
foundation tests, four R5 registry diagnostic tests, and publication/import/
extraction/FHIR-metadata checks pass. The latter does not resolve the official
FHIR archive integrity gate. These results do
not replace full workspace, frontend, PostgreSQL, or locked-environment tests.

The clean standalone script was **attempted**. Its isolated `uv sync --group test`
failed after retries fetching `https://pypi.org/simple/hypothesis/` with
`Temporary failure in name resolution`. No wheel/sdist build or clean wheel
installation succeeded. Docker, images, services, broker and restore commands
were deliberately skipped.

## Boundaries and outstanding acceptance

M02 remains **in progress**, not fully accepted. T10 needs actual Hypothesis
execution, the approved/locked dependency matrix, and a successful independent
wheel/sdist build/install/test. T02/T04/T06 retain verification labels until that
matrix confirms their source/schema/database behavior. M01 lock/runtime gates
remain open and are not renamed as incompatible dependencies.

This generator does not activate FHIR projections, clinical endpoints, policy
permissions, UI workflows, model calls or publication. M03 still owns the R5
hybrid profile and official artifact/conformance work. No FHIR/plugin policy is
added to the generic converter.

The runtime helper is intentionally create/reconstruct only. Consumers own
updates, graph cleanup, authorization, audit, retention and transaction isolation.
Protected component relations are not a hostile-code ownership sandbox. Direct
ORM writes bypass some Pydantic invariants; root deletion can orphan components.
Arbitrary Python validators cannot generally be translated into database checks;
non-idempotent validators and unsupported/lossy values are rejected or require
an explicit consumer adapter. SQLite evidence is not PostgreSQL precision or
concurrency acceptance. Existing generated artifacts require a reviewed schema
proposal and explicit consumer migration, never automatic regeneration on startup.
