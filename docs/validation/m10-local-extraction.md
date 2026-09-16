# M10 — local extraction and release preparation

Date: 2026-09-16. Status: **IN_PROGRESS** for local preparation; external release
and publication remain deferred. All shell execution used activated Conda
`hipercare`. Docker was skipped. No retained database, repository history, remote
repository, license or canonical-source ownership was changed.

## Implemented

- Versioned explicit file allowlist and four private local profiles: EHRFire
  backend, access evaluation, generic converter and independent browser client.
  The inventory separately classifies EHRFire documentation, with most-specific
  nested component ownership taking priority. No private product/Pipeline/policy/
  infrastructure/operations-kit source or undecided frontend shell is selected.
- Private stdlib operations-kit plan/copy/verify tools. Every source is preflighted;
  copies use new owned mode-0700 directories under ignored cache only. No arbitrary
  output/overwrite, recursive source copying, Git history/objects/messages, remote
  repository creation, tag, push, mirror or upload operation is implemented.
- Exact source/config hashes, file-set/byte/mode verification, preserved original
  notices, dependency closure and bounded path/link/content checks. Source code
  is parsed, not imported or executed by planning/inspection. Heuristic findings
  fail without echoing matched content; reports always deny publication.
- Read-only wheel identity/license/notice/`RECORD` inspection with bounded ZIP
  entries, private/test-only code and integrity checks. Tests use invented wheel
  fixtures, not real built distributions. Inspection is not a signature, resolved
  dependency scan, sdist/image audit or secret/PHI absence certification.
- Component changelogs, release/ownership/security/support/contribution docs,
  public standalone/migration guidance and a conditional canonical-source cutover
  worksheet. MIT/Apache notices and converter upstream provenance are preserved;
  access licensing, real maintainers/contacts and destinations remain undecided.
- The browser client owns its TypeScript config and the existing declared
  TypeScript development baseline instead of inheriting private root config.
  `private: true` stays enabled. No Node/frontend build is required by the backend.
- Standalone backend/compiler/browser runners and CI wiring use isolated copies,
  explicit public registries and ambient service/index/configuration refusal.
  Backend source selection uses the same allowlist as the rehearsal checker,
  replacing the old broad recursive extraction smoke copy. Clean installed-wheel
  acceptance remains unexecuted; runner presence is not a passing build.

See [the runbook](../runbooks/local-extraction.md) and
[ownership/cutover worksheet](../../publication/review/ownership-and-cutover.md).

## Executed checks

| Check executed this milestone                                                   | Result                                                                                                         |
| ------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| Independent operations-kit tests, including source/copy/wheel guards            | 52 passed                                                                                                      |
| Standard-library scripts, including real profile coverage and runner refusal    | 42 passed                                                                                                      |
| EHRFire API/core tests from a public-only copied workspace                      | 149 passed; 12 PostgreSQL cases skipped                                                                        |
| Access package tests from the copy, without private policy package              | 27 passed; 1 PostgreSQL case skipped                                                                           |
| Security package tests from the copy                                            | 28 passed; 1 PostgreSQL case skipped                                                                           |
| Python client tests from the copy                                               | 15 passed                                                                                                      |
| R5 tests from the copy                                                          | 101 passed                                                                                                     |
| Generic converter tests from the copy                                           | 45 passed; 1 unavailable Hypothesis module skipped                                                             |
| Browser-client direct Node tests from its separate copy                         | 2 passed                                                                                                       |
| **Total diagnostic tests**                                                      | **461 passed; 15 skipped**                                                                                     |
| Import resolution in staged diagnostic context                                  | No `hipercare`, `hipercare_core`, private composition/policy, Pipeline SDK or operations-kit imports available |
| Public-only combined core/access/security system check and migration drift      | Passed; no changes detected                                                                                    |
| Combined migration graph applied to explicitly asserted SQLite `:memory:`       | Passed; no retained data touched                                                                               |
| API/client/event/support and diagnostic projection freshness in copied source   | Passed                                                                                                         |
| Pipeline generated DTO and maintained API/event/support freshness               | Passed                                                                                                         |
| Four actual local copies verified; repeat manifests compared                    | Passed; identical source manifests across new copies                                                           |
| File-allowlist JSON Schema and manual ownership/dependency validation           | Passed                                                                                                         |
| Extraction compilation, publication/import boundaries, M00/contracts/n8n checks | Passed                                                                                                         |
| Ruff maintained Python lint/format; standalone shell syntax; diff whitespace    | Passed                                                                                                         |
| Offline converter wheel/sdist build attempt                                     | **Blocked**, uncached `hatchling`; no built artifact or clean install accepted                                 |

The [source-rehearsal record](m10-source-rehearsals.json) fingerprints final local
profile manifests: backend **200 files**, access evaluation **223**, converter
**34**, browser client **15**. Counts include two generated workspace/readme
files, exclude the self-reporting manifest, and overlap between profiles. There
are **234 explicitly allowlisted source paths** overall. Each record keeps
publication/history/secret-PHI-absence/clean-installed-artifact claims false.

Negative tests cover private ownership/profiles/dependencies, omitted notices,
actual environment files, traversal, duplicate paths, symlinks/hardlinks, binary
and oversized source, key-pattern/private-import detection, unknown profiles,
source/manifest/mode/byte drift, unexpected files/history, unowned destinations,
JavaScript private-index/local dependency injection, unsafe wheel paths/test-only
code, missing or modified notices, version/ambiguous identity drift and bad
`RECORD` integrity. Script tests reject inherited registry/service coordinates
before copying or invoking package managers, without echoing the sentinel.

These diagnostics verify source-copy and synthetic lifecycle properties, not
full manual secret/PHI/customer-data review or independent security/supply-chain
acceptance. Source scanning is heuristic; trusted quiescent worktrees and build
workers are required. No hostile-code sandbox or history sanitization is claimed.

## Actual diagnostic environment and build blocker

Python 3.14.6 with cached Django 6.0.5, fhir.resources 8.2.0, Pydantic 2.13.4 and
pytest 9.0.3; Node 26.6.0. Source tests used only copied public source directories
and cached third-party library paths, not the private monorepo source overlay.
The Django plugin was explicitly loaded; service database settings were SQLite
test/in-memory defaults. No PostgreSQL/broker/network runtime was exercised.

These are **not** the declared Django >=6.0.8/FHIR 8.3.0, pytest <9, Node 24/pnpm
matrix. Hypothesis, pnpm and the declared clean toolchain remain unavailable.
An available cached uv **0.8.11** binary, not the declared 0.8.22 tool version,
attempted a build from the converter copy using `--no-config --offline`, the
activated Python and an owned cache/output directory. It exited **2** because
`hatchling` was absent from the cache and network access was disabled. No build
backend was executed, no wheel was produced and no package was installed. This
is an unavailable-input finding, not a dependency incompatibility or downgrade
justification. No remote repository tree or live archive/ownership state was used.

## Reproduction and remaining gates

Normal entry points after a supported installation are documented in the
runbook. The source-only path needs just Python 3.14:

```bash
conda activate hipercare
python scripts/validate-publication.py
python scripts/check-publication-candidates.py
python scripts/check-ehrfire-extraction.py
python -m unittest discover -s scripts/tests -p 'test_*.py'
uv run --package hipercare-operations-kit pytest -c packages/operations-kit/pyproject.toml packages/operations-kit/tests
scripts/test-standalone.sh
packages/pydantic-djmodel/scripts/check-standalone.sh
scripts/test-standalone-browser.sh
```

The last three runners are maintained commands, not claims of successful full
execution in this environment. New-copy cleanup never targets retained data.
Targeted cached Prettier checks exclude pre-existing formatting differences in
`AGENTS.md` and older public documentation; unrelated formatting was left intact.
Full repository formatting/frontend/toolchain acceptance is not claimed.

Still required before an actual release: selected components/destinations and
accountable ownership, exact access license and contributor/support/security/name
clearance; complete source and any separately proposed history/binary review;
independent data/secret/dependency/license scans; locked clean builds and installed
packages; supported Node/pnpm/TypeScript and selected frontend/image acceptance;
official FHIR, PostgreSQL/concurrency/recovery and migration parity evidence;
signatures/tags, explicit publication approval and any canonical-source cutover.
No external unarchive/create/publish/sync action is authorized by passing local
checks. The private monorepo remains canonical and the MVP stays synthetic-only.
