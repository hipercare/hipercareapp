# Local extraction rehearsal

M10 prepares local evidence only. It does not publish, initialize an external
repository, copy Git history, change licenses, select clinical capabilities or
approve production. Use synthetic data and activated Conda `hipercare`; Docker
remains skipped. See [ownership and cutover](../../publication/review/ownership-and-cutover.md).

## Inspect, plan, copy and verify

1. Inspect `git status`, the component inventory and the explicit file allowlist.
   Preserve unrelated work. New files require intentional review and allowlist
   entries; no directory glob automatically selects them. Profiles evaluate backend,
   access, converter and browser-client isolation, not publication eligibility.
2. Run `python scripts/validate-publication.py`,
   `python scripts/check-open-source-boundaries.py` and
   `python scripts/check-publication-candidates.py` from the monorepo root.
3. Run the operations-kit `extraction-plan` / `extraction-rehearse` commands in
   [the publication guide](../../publication/README.md). The copier preflights
   all selected bytes before creating a new owned directory. It never overwrites
   an existing target. A failed write may leave its own incomplete directory for
   inspection; it is not accepted without the final manifest and verification.
4. Run `extraction-verify` against that exact directory before tests/builds add
   output. It compares source/config hashes, exact file sets, bytes and executable
   modes; extra files, missing files, changed source/metadata, links and history
   fail. Old copies must be recreated after maintained-source changes, not patched.

The generated root workspace includes only explicit public-intended Python
members and public test dependency declarations. Internal source paths remain
stable, including legacy Django migration labels. Each original license/notice
and converter `UPSTREAM.md` stays unchanged. `CANDIDATE.md` and the manifest state
that the copy is private and unapproved. The generic access package's pending
private license is not replaced by Apache-2.0.

Limits: 2,000 allowlisted files, 2 MiB each and 32 MiB selected source bytes.
Symlinks/hardlinks, traversal, case-colliding paths, actual environment files,
common backup/binary formats and non-UTF-8/NUL data are denied. Heuristics reject
selected key/token/credential-URL patterns and private imports/dependencies without
printing matched content. Most-specific component ownership prevents private
nested roots from being swept into a public parent.

**Limitations:** these are trusted, quiescent local worktrees, not an OS sandbox
against hostile code or a concurrent filesystem attacker. Heuristics cannot prove
absence of secrets/PHI, private prompts or customer information; complete manual
review and independent scans remain required. Unlisted/untracked files are never
implicitly copied. Source equality does not sanitize previously committed history:
no Git history is exported or reviewed here.

## Standalone tests and artifacts

After the declared public dependencies/toolchain are available:

```bash
conda activate hipercare
scripts/check-ehrfire-extraction.py  # or: python scripts/check-ehrfire-extraction.py
scripts/test-standalone.sh
packages/pydantic-djmodel/scripts/check-standalone.sh
scripts/test-standalone-browser.sh
```

The backend runner builds seven public-intended Python distributions in a new
allowlisted copy, inspects each wheel, installs them into a clean Python 3.14 venv,
then runs API/access/security/client/R5/generator tests and contract/migration
drift checks. No private source path/service is installed. It rejects inherited
service/index coordinates and disables user uv configuration in favor of the public
registry. This is declared CI behavior, **not evidence it ran successfully here**.
The generic compiler runner also disables ambient package configuration.

The independent browser client now owns its TypeScript settings and development
dependency instead of extending the private monorepo root. Its runner copies only
the browser-client profile and runs pnpm install/typecheck/test/build with explicit
public registry and empty user/global npm configuration. It leaves `private: true`
intact. The product frontends and undecided EHRFire shell are not extracted.

Read-only wheel inspection can be run separately:

```bash
uv run --package hipercare-operations-kit python -m operations_kit inspect-wheel \
  --root . --profile access-evaluation --artifact PATH_TO_WHEEL
```

It verifies bounded safe ZIP entries, expected package/version/license metadata,
exact source license/notice bytes and complete SHA-256 `RECORD` integrity. Test-only
permit backends, private imports, missing dependencies/notices, drift and unsafe
paths fail. It does not install or extract the wheel, validate an sdist/image,
verify signatures, run dependency scans or certify code safety. Build/test code is
not sandboxed by source isolation; review it before execution in a suitable worker.

Local diagnostic source tests with cached dependencies do not count as a clean
installed-wheel test. An unavailable build backend/cache or network is not a
dependency incompatibility finding and must not trigger a version downgrade.
No missing lock, official conformance, PostgreSQL/image/frontend or release check
may be silently marked passed. See [M10 evidence](../validation/m10-local-extraction.md).
