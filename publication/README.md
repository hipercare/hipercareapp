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
