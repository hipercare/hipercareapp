# ADR 0013: Latest-compatible dependency policy

- Status: Accepted policy; dependency changes require implementation evidence
- Date: 2026-09-14
- Extends: ADRs 0010 and 0012
- Supersedes: PLAN.md's proposed Django 5.2 LTS baseline

## Decision

Keep Django 6/Python 3.14 as the currently selected backend baseline. Evaluate
the newest compatible releases first rather than preferring old/LTS versions
solely for age. This is a dependency selection policy, not a claim that present
source pins are latest or a request to float versions at deployment time.

1. At each dependency-update task, check official release/registry metadata and
   record the check date, candidate version, supported runtime/platform matrix
   and relevant security/maintenance constraints. Local source and lockfiles
   remain the evidence for what this project actually uses.
2. Start with the newest maintained stable candidate. Bleeding-edge/prerelease
   candidates may be evaluated in isolated synthetic experiments; record that
   status explicitly. Adopting one into a supported build requires an explicit
   compatibility/security decision, not accidental resolver selection.
3. Test dependency resolution, imports, package builds, type/lint checks,
   application tests, Django migrations, generation/round trips, API/FHIR
   contracts and relevant database/worker/frontend integration. An unavailable
   network/runtime is missing evidence, not proof of version incompatibility.
4. If incompatibility is demonstrated, record the reproducer and candidate
   matrix. Select the nearest earlier compatible, maintained release (patch,
   minor, then major as needed), not an arbitrary older default. Pin the
   exception, its reason, review owner/trigger and a follow-up upgrade task.
5. Stop for review if no compatible maintained release exists or fallback would
   introduce known unacceptable security risk, remove controls, change FHIR
   semantics or require destructive migration. Never disable tests to accept
   the new version.
6. Commit exact resolved `uv`/`pnpm` lockfiles and approved image digests;
   standalone package metadata may declare tested compatibility ranges.
   Deployment/CI must consume reviewed reproducible inputs, not `latest` tags
   or unrestricted upgrades. Update manifests, clients, generated artifacts,
   support docs and notices alongside the dependency change.

Changes beyond the Django 6/Python 3.14 supported baseline require a later ADR
and a tested matrix. Existing Node/pnpm/Sugar and other source constraints stay
operative until their own reviewed update. This decision changes no lockfile,
container image, dependency requirement, production migration or service today.

FHIR R5 `5.0.0`, exact official package integrity, selected profile/terminology
versions, country-pack versions and approved model/pipeline versions are
separate semantic/safety contracts. They cannot be upgraded automatically by
the dependency freshness policy. `fhir.resources==8.3.0` remains the existing
implementation pin until an R5-compatible replacement passes the required
evidence; no downgrade or upgrade is asserted in this ADR.
