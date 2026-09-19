# ADR 0015: Explicit, Docker-optional developer bootstrap

- Status: accepted engineering default under the user's delegated decision authority
- Date: 2026-09-17
- Scope: M01 developer workflow; no dependency adoption, deployment or release approval
- Extends: ADRs 0012/0013; preserves ADR 0014 and its uncommitted implementation

**Partial supersession (2026-09-18):** [ADR 0016](0016-conda-native-local-development.md)
replaces the local `.venv` target below with direct, guarded Conda `hipercare`
installation and no-sync validation. The original decision is retained as history;
its other safety, packaging and release boundaries still apply.

## Context and assumptions

The old bootstrap required Docker/Sugar before dependency installation, created
environment configuration implicitly, allowed implicit lock resolution and ran
both database migrations automatically after `--start`. This coupled unrelated
operations and made Docker-unavailable development unnecessarily difficult.
M01's actual dependency/lock/runtime acceptance is still open; working source
scripts are not evidence that those gates have passed.

Assume developers control and review the local worktree and installed tools, use
synthetic data only, and invoke this workflow from Conda `hipercare` in this
environment. The user permits reversible engineering defaults, but has asked
to skip Docker execution for now. No Docker command is needed or invoked for
normal diagnostics, lock resolution, dependency installation or env preparation.

## Decision

1. Keep workspace bootstrap orchestration **private** under `scripts`, already
   classified in the publication inventory. It may know the private Compose
   service names. Public EHRFire/converter/client source must not import it or
   require it to build; their standalone workflows remain independent.
2. No arguments now mean read-only `--check`. Probe installed tool versions and
   report lock presence as **present-unverified**, never as successful resolution
   or production readiness. Default checks do not probe Docker/Sugar, contact a
   database, read actual env values or install anything. Missing prerequisites
   produce exit 2. Opt-in `--check --containers` checks CLI versions only.
3. `--scope python|web|all` separates dependency checks/install/resolution. Python
   uses source `requires-python`; web uses source Node engines and exact pnpm
   package-manager metadata. Keep existing uv `>=0.8.22`, Docker `>=27`, Compose
   `>=2.32` and Sugar `1.19.2` requirements. No versions are upgraded/downgraded,
   no other Conda environment is searched automatically, and prerelease tool
   versions are not silently adopted.
4. `--resolve-locks` explicitly invokes package-manager resolution under existing
   source constraints. `--install` requires existing locks and uses **uv
   `--locked`**, which verifies freshness, and pnpm `--frozen-lockfile`. `--offline`
   requests cache-only behavior. Neither operation invokes Docker, migrates data
   or changes source version constraints. Resolution can update manifests/locks;
   review all diffs, including partial changes after failure, before committing.
5. uv targets the workspace `.venv`, using the activated Python executable and
   disabling automatic Python downloads. Never sync into the active Conda
   environment or an inherited `UV_PROJECT_ENVIRONMENT`. Local cache/lock/env
   targets reject symlinks and non-owned/unsafe files before mutation. This is
   trusted-worktree protection, not a hostile concurrent filesystem sandbox.
6. `--prepare-env` exclusively creates a new mode-0600 ignored development file;
   it never overwrites, merges, chmods or prints an existing file. Startup refuses
   unsafe permissions/paths, incomplete/duplicate assignments, enabled model/
   external-EHR flags, nondevelopment identity or external DB/broker coordinates.
7. `--start` is a separate explicit local Compose action. Require a local Unix
   Docker context and pin the inspected socket, rather than inheriting remote
   context overrides. It uses Sugar's development profile, never runs migrations
   or host dependency installers, and does not print a service-health claim.
   Migration target/backup review and explicit commands are operator steps.
8. Dependency operations reject inherited registry/configuration overrides
   instead of silently switching to another index. Startup similarly rejects
   inherited Docker endpoint/context overrides rather than silently choosing a
   different target. Subprocess environments omit ambient application/provider
   secrets, source injection and runtime overrides. Known package-manager version auto-
   fetching is disabled for probes. Command stdout/stderr that might contain
   expanded configuration or credentials is not copied to bootstrap/CI logs.
   Failed commands must be inspected deliberately in a protected local terminal.

Installed binaries, package build/metadata hooks, project/user configuration and
the local filesystem remain trusted. Environment filtering is not a build-code
sandbox or proof that dependencies are safe. Normal locked pnpm installation
retains the existing `onlyBuiltDependencies: [esbuild]` policy; it does not grant
all dependencies permission to execute scripts. Lock-only pnpm resolution ignores
scripts; Python metadata resolution may still execute trusted build hooks.
There is no public-index-only or clean-wheel claim for this private bootstrap.

## Alternatives and future changes

| Topic                            | Chosen default                                               | Alternative and change required                                                                                                                             |
| -------------------------------- | ------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Initial invocation               | Read-only diagnosis                                          | Restore one-command mutation only as a separately named, explicitly opted-in workflow with the same preflight and tests; do not silently change diagnostics |
| Package installation             | Existing locks and freshness checks                          | A reviewed dependency-update workflow may resolve newer candidates under ADR 0013; never use install failure to invent locks or silently downgrade          |
| Backend-only work                | `--scope python`, no Node/pnpm/Docker prerequisites          | Per-distribution isolated environments using existing public standalone scripts; useful for clean extraction acceptance                                     |
| Python environment               | Workspace `.venv` based on the active Python interpreter     | uv-managed Python or a containerized toolchain after explicit runtime/network policy review; do not modify the developer's Conda environment implicitly     |
| Private registry/build isolation | Trusted local configuration, filtered subprocess environment | Reviewed corporate index/auth configuration or ephemeral hardened build workers; keep private registry configuration out of public candidates               |
| Environment setup                | New file only; manual review/merge                           | A schema-aware config manager/secrets provider after explicit operational decisions; never overwrite operator values or print secrets                       |
| Database migration               | Reviewed explicit operator command                           | A deployment migration job with locks, backups, role separation and rollback evidence; never tie retained-data migrations to a convenience start command    |
| Docker target                    | Explicit opt-in local Unix context                           | Remote/Windows/other endpoints through a separately reviewed deployment workflow; bootstrap does not treat a remote Docker context as a local sandbox       |
| Failure output                   | Fixed sanitized messages                                     | Opt-in protected local diagnostic capture with retention/redaction rules; no routine raw credential-bearing CI artifact                                     |
| Licensing/extraction             | Private orchestration; public standalone scripts unchanged   | Extract a generic tool only after removing private service/config assumptions and making a separate license/publication decision                            |

## Basis and remaining gates

The uv choice follows its distinction between [locked freshness checks and frozen
consumption](https://docs.astral.sh/uv/concepts/projects/sync/), and pnpm documents
[frozen installs versus lock-only resolution](https://pnpm.io/cli/install).
These are tool semantics, not a dependency/security certification. Versions here
are the repository's existing requirements, not a claim they are newest today.

The private helper and tests are implemented; root lock resolution, clean
installation, Node 24/pnpm provisioning, PostgreSQL/broker/container execution,
frozen CI/image conversion and deployment acceptance remain open. Existing
unlocked CI/image build commands are provisional; this change does not relabel
them as reproducible. See [validation](../validation/m01-developer-bootstrap.md)
and the [local development runbook](../runbooks/local-development.md).
