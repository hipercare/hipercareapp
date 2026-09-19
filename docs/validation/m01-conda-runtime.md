# M01 follow-up — Conda-native local runtime

Date: 2026-09-18. **M01-T15 source/guard task: DONE. M01 remains IN_PROGRESS.**
The user explicitly confirmed replacing the local `.venv` workflow with direct
Conda `hipercare`. [ADR 0016](../adr/0016-conda-native-local-development.md)
supersedes only that part of ADR 0015 and records limitations and alternatives.

## Implemented

- Bootstrap verifies the named owned Conda prefix, interpreter and history marker.
  Wrong/missing/base environments, nested virtualenvs and conflicting Python
  selections deny. Web-only operations have no Conda prerequisite.
- Explicit installation targets that prefix with locked/inexact uv sync and no
  managed/downloaded Python. Extraneous packages are retained; required package
  conflicts can still cause replacement and require operator review.
- `scripts/check.sh` runs the internal check body through the private Conda
  runner, pinning the interpreter, no-sync/locked flags and local uv cache. Its
  body rejects direct unprepared invocation. Ruff/pytest run as Python modules,
  not potentially unrelated executables on PATH. No default `.venv` fallback.
- Generic OpenAPI shell helpers use the selected interpreter without implicit
  environment selection; CI explicitly supplies its own installed uv context.
  Public source and optional isolated standalone/build workflows are unchanged.
- Updated README, runbook, PLAN, implementation status and AGENTS. Existing
  `.venv`, environment configuration and retained data were not migrated/deleted.

## Actual validation

Every shell command activated Conda `hipercare`; no `.venv` interpreter or
alternate environment's libraries/tools were used for this change.

| Check                                                                                   | Result                                           | Limit                                                                                                                                  |
| --------------------------------------------------------------------------------------- | ------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------- |
| Full private script unit suite                                                          | **90 passed**                                    | Includes fake installers, target/override/no-sync guards, direct-body refusal and actual Conda wrapper execution; no real installation |
| Bootstrap prerequisite check                                                            | **Passed**                                       | Python 3.14.6, uv 0.12.15, Node 24.21.0, pnpm 11.22.0; Conda target verified; locks present, not freshness/installation acceptance     |
| Runner plus real offline `uv run --no-sync` interpreter assertion                       | **Passed**                                       | `sys.prefix == CONDA_PREFIX == sys.base_prefix`; no dependency sync or project venv                                                    |
| Shell syntax and Python AST parsing                                                     | **Passed**                                       | Does not replace Ruff or package tests                                                                                                 |
| Publication inventory, candidate coverage, import boundaries and M00 status consistency | **Passed**                                       | Publication and clinical approvals remain denied/deferred                                                                              |
| Prettier                                                                                | **Passed**                                       | Source/doc formatting only                                                                                                             |
| Full local check entry                                                                  | **Stops at existing ESLint configuration error** | React Hooks config mismatch remains; later checks did not run                                                                          |
| Conda dependency inventory                                                              | **Django, pytest, Pydantic and Ruff absent**     | Prior `.venv` validation is not Conda installation; no fallback was attempted                                                          |

The user's uncommitted `click` addition to the root dev group was preserved.
`uv.lock` does not yet declare that direct workspace dev requirement; resolution
and lock review remain explicit follow-up steps. Neither lockfile nor any
dependency constraint was rewritten by this change. No actual uv sync/install,
Conda update, Docker call, database migration or service-health check ran.

The full backend/frontend suite, Python lint, clean installation and exact
matrix acceptance remain open. Earlier evidence also records the API-client
consumed-response test and R5 generated-artifact input drift; neither was changed.

## Next operator steps

After reviewing/backing up the dedicated Conda environment and the manifest diff:

```sh
conda activate hipercare
scripts/bootstrap-dev.sh --resolve-locks --scope python
# Review the lock/manifest diff before installation.
scripts/bootstrap-dev.sh --install --scope python
scripts/check.sh
```

Installation is not a Conda/uv atomic transaction. Inexact sync preserves unrelated
packages but may replace required distributions. Do not use raw exact `uv sync`
against Conda or infer that a no-sync check verified lock freshness. The runner
executes trusted requested commands; it is not a sandbox that prevents arbitrary
scripts from modifying the environment. Docker/runtime and clinical/publication
acceptance remain separate gates.
