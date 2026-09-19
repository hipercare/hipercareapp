# ADR 0016: Conda-native local Python development

- Status: accepted by explicit user confirmation
- Date: 2026-09-18
- Supersedes: ADR 0015's local `.venv` target, not its other safety controls
- Scope: private monorepo developer workflow, not public-package requirements or release approval

## Decision

The user requires the activated **Conda `hipercare` environment itself** to own
the local Python interpreter and installed project dependencies. Conda is not
merely a source interpreter for another `.venv`; the Conda `base` environment is
not selected. uv continues to resolve the workspace lock and install Python
packages. Node/pnpm and the Python/Django baseline are unchanged.

1. Private stdlib `scripts/conda_runtime.py` checks the environment name, absolute
   prefix, interpreter/base prefix, interpreter location and owned Conda history
   marker. Missing/wrong environments, nested virtualenvs and conflicting
   `VIRTUAL_ENV`, `UV_PROJECT_ENVIRONMENT` or `UV_PYTHON` selections fail before
   dependency changes. This trusts the developer's environment/filesystem; it is
   not attestation or a hostile concurrent-filesystem sandbox.
2. Bootstrap's Python check reports this selection without paths or credentials.
   `--resolve-locks` remains explicit. `--install` selects only the verified
   prefix and uses `uv sync --locked --inexact --all-packages --all-groups`, with
   an explicit interpreter and managed Python/downloads disabled. `--inexact`
   retains unrelated packages rather than pruning the Conda environment.
3. Inexact installation can still replace a **required** dependency that conflicts
   with the lock, including one originally installed by Conda. It is not Conda/uv
   transaction integration or proof of a clean reproducible environment. Review
   the lock and back up/export the environment before explicit installation;
   do not share this development environment with unrelated projects. Conda
   continues to own the base interpreter/native toolchain. No automatic
   environment recreation, deletion, downgrade or recovery is implemented.
4. `scripts/check.sh` executes its check body through `scripts/conda-run.sh`.
   The runner pins the verified prefix/interpreter, `UV_NO_SYNC=1`, `UV_LOCKED=1`
   and disables Python downloads. Tests never install missing dependencies or
   silently create/select `.venv`. Direct invocation of the internal check body
   rejects an unprepared runtime. Use this runner for focused local `uv run`
   commands too; raw uv defaults are not changed globally.
5. OpenAPI shell helpers use the selected Python directly, without `uv run`
   implicitly selecting an environment. Local callers use the Conda runner;
   CI explicitly runs its helper inside CI's installed uv environment. CI,
   containers, isolated build hooks and opt-in standalone extraction tests keep
   their independently selected environments. Public packages never import or
   require this private Conda guard or the `hipercare` environment name.
6. Runtime commands retain application/test configuration, but drop Python import
   injection and disable user-site loading. They are trusted code, not sanitized
   bootstrap probes or a secret sandbox. Bootstrap retains its stricter child
   credential filtering, path checks, no automatic migrations and Docker opt-in.

Existing `.venv` contents are left untouched, not reused, migrated or deleted.
Switching workflow source does not install anything into Conda or establish
package/build/database acceptance. Historic `.venv` test evidence stays historic.

## Alternatives

| Option                                 | Tradeoff and future adoption                                                                                                                          |
| -------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| Conda interpreter plus project `.venv` | Previously ADR 0015's default; rejected by the user for this local workflow. Reintroduction requires an explicit decision, not an installer fallback. |
| All dependencies resolved by Conda     | Would require a reviewed Conda lock strategy and reconciliation with Python workspace/editable packages and uv locks. Not silently substituted now.   |
| Exact uv sync into shared Conda        | Rejected: pruning unrelated packages can damage the environment. Required dependency conflicts still need review with inexact sync.                   |
| Disposable CI/standalone environments  | Retained for independent/reproducible package acceptance; not the local development runtime. No public package gains a private Conda dependency.      |

## Sources and validation

uv documents explicit [project environment prefixes](https://docs.astral.sh/uv/concepts/projects/config/#project-environment-path),
[inexact synchronization](https://docs.astral.sh/uv/concepts/projects/sync/#retaining-extraneous-packages)
and [no-sync execution](https://docs.astral.sh/uv/concepts/projects/sync/#automatic-lock-and-sync).
Installed uv 0.12.15 help and a read-only, offline no-sync interpreter check
confirmed the chosen flags and Conda prefix locally. No version adoption or
installation was performed for this change.

See [validation evidence](../validation/m01-conda-runtime.md) and the
[local runbook](../runbooks/local-development.md). Docker, clinical, privacy,
license and public-release gates remain separate and open.
