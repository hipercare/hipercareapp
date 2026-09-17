# Component inventory (not a release allowlist)

`components.toml` classifies every maintained package and source root. All entries
have `publish = false`; public mirrors, package uploads and registry pushes are
disabled. Intended-public means extraction direction, not approved publication.
Existing Apache-2.0/MIT licenses and notices survive unchanged. The new access
extension remains private pending its exact license/release review.

`schema.json` documents the format; the dependency-free validator also checks
paths/symlinks, inventory completeness, workspace membership, actual package
dependencies and dependency direction. Public candidates may consume only other
intended-public components. CI boundary checks additionally inspect imports.

Installed `node_modules` contents, including pnpm dependency symlinks, are not
maintained source and are excluded from inventory/symlink validation. Symlinks in
maintained source, component roots or the `node_modules` entry itself remain
rejected. This does not add installed dependencies to extraction candidates:
the explicit file allowlist and publication-denial controls still apply.

## M10 local rehearsals, not release candidates

`candidates.json` is an explicit file allowlist and four **private local evaluation
profiles**: backend, access evaluation, generic converter and browser client.
It neither selects components for publication nor freezes a release. The access
license remains pending; the retained frontend shell is undecided and excluded.
`candidates.schema.json` documents the shape; the stdlib implementation additionally
enforces path ownership, dependency closure, notices and content limits.

The private `operations-kit` performs read-only planning, local owned-directory
copy/verification and heuristic wheel inspection. No remote access, Git history,
commit messages, remote repositories, tags or publishing commands exist in these
tools. Source trees are not copied recursively. Unlisted files are not implicitly
included; tracked intended-public files missing from the allowlist fail CI.

```bash
conda activate hipercare
python scripts/check-publication-candidates.py
uv run --package hipercare-operations-kit python -m operations_kit extraction-plan --root . --profile ehrfire-backend
uv run --package hipercare-operations-kit python -m operations_kit extraction-rehearse --root . --profile ehrfire-backend
uv run --package hipercare-operations-kit python -m operations_kit extraction-verify --root . --candidate .cache/publication-rehearsals/candidate-ID
```

Rehearsals use new mode-0700 directories under ignored `.cache/publication-rehearsals`.
There is no arbitrary output-directory or overwrite option. Reports record exact
file bytes/modes, source-input hashes and unresolved gates, with publication always
false. Hash equality is not evidence of secret/PHI absence, conformance or release
approval. Verify immediately before build/test tools add caches or other files.

See [review ownership and cutover](review/ownership-and-cutover.md), the
[local extraction runbook](../docs/runbooks/local-extraction.md) and
[M10 evidence](../docs/validation/m10-local-extraction.md).
