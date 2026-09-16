# ehrfire-access ownership, support and release preparation

## Ownership and contributions

The private monorepo remains canonical for this temporary development copy.
Submit focused changes there with synthetic tests, provenance and preserved
license notices. No external repository, mirror, upload or canonical-source
transfer is authorized. Post-extraction ownership and contribution routing require
a reviewed cutover decision; do not silently develop divergent copies.

Current source license: `LicenseRef-Private-Pending-Review`; read `LICENSE`.
The exact public license is still unselected. Intended-public classification does not grant redistribution permission.
Named release/security maintainers, contributor terms, support channels and
name/package/domain clearance are unassigned release gates, not inferred owners.

## Security and support

No production-supported version or support SLA exists. Use synthetic fixtures
only. Report vulnerabilities privately to the repository owner using synthetic
reproduction steps and revision information, never public patient data or secrets.
No independent public reporting address or response-time promise is invented.
Keep credentials, real backups, patient data and proprietary policy out of tests,
source, examples and review artifacts. Review generated changes and dependencies.

## Release checklist (not authorization)

1. Select this component and destination explicitly; verify ownership, license,
   contributor policy, trademark/name/package clearance and upstream provenance.
2. Review every source file and any separately proposed history/messages/binaries;
   independently scan secrets/data/dependencies. Hashes and heuristics are not proof
   of absence of PHI, private code or license obligations.
3. Resolve and pin the declared dependencies; build/test outside private source
   paths/services/indexes. Verify wheel/sdist contents, notices and migration parity.
4. Review official conformance and clinical/security claims separately. There is
   no supported clinical deployment implied by an installable package.
5. Obtain release/signature/support approvals before tagging or publishing. Keep
   the monorepo canonical until a separate pinned-dependency cutover passes parity,
   upgrade/rollback and operator review. Never copy private Git history wholesale.

See `CHANGELOG.md` for unreleased changes and `README.md` for component commands.
