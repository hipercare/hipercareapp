# Ownership and canonical-source review

This is an **unapproved release worksheet**, not a list of publication grants.
The accepted architecture keeps independently packaged components in the current
private monorepo until a separately approved cutover. That repository remains
canonical now; local rehearsal directories are disposable copies, never new
authoritative repositories. Make changes in maintained source and re-run parity
checks rather than patching a rehearsal.

| Component                                                                           | Existing source terms                                          | Release owner/contact                | Destination / publication           |
| ----------------------------------------------------------------------------------- | -------------------------------------------------------------- | ------------------------------------ | ----------------------------------- |
| EHRFire backend, core/R5/client/security and docs                                   | Apache-2.0; existing notices retained                          | Unassigned                           | Unselected / denied                 |
| Generic converter                                                                   | MIT; original author/upstream provenance retained              | Unassigned for this development copy | Upstream release/cutover unapproved |
| Generic access extension                                                            | Private pending exact license review                           | Unassigned                           | Unselected / denied                 |
| Independent browser client                                                          | Apache-2.0; `private: true` remains                            | Unassigned                           | Unselected / denied                 |
| Retained EHRFire web shell                                                          | Existing Apache-2.0 obligations retained; visibility undecided | Unassigned                           | Not in local profiles               |
| Pipeline, private access policy, product web/mobile, infrastructure, operations kit | Private                                                        | Existing internal ownership only     | Excluded from all profiles          |

No ownership, trademark, domain/package-name, contributor agreement or security
contact has been verified by naming a local profile. No current remote archive,
repository or release state was queried. The converter's `UPSTREAM.md` records
historical initialization provenance, not current upstream authorization or status.

## Before any external repository or registry operation

- Select the precise components and release scope, destination and accountable
  maintainers. Resolve access licensing and contributor/support/security policies.
- Review complete candidate source, generated artifacts, license/notice provenance,
  dependency/supply-chain evidence and any proposed binaries. Independently scan
  secrets/private/customer/clinical data. Local heuristics are not certification.
- Select a history strategy explicitly. Current rehearsals contain **no** Git
  objects, branches, messages or author history; they preserve checked-in license
  attribution and converter provenance. Do not mirror/filter/push the private Git
  repository as a shortcut. Any history-bearing export needs separate full review.
- Resolve exact dependencies and verify clean standalone builds/installed packages,
  migrations/round trips, safe default authorization, generated contracts and the
  selected official conformance claims. No image/frontend support is inferred from
  a source-only backend profile.
- Obtain destination, signed/tagged release, publication and support approval.
  No tool in this milestone grants it or performs the external operation.

## Conditional canonical-source cutover

If an external repository is later approved as canonical, first establish byte/API/
migration parity, exact package/image pins and provenance. Define security-fix,
contribution, release, migration and compatibility responsibilities. Exercise an
upgrade and rollback against isolated synthetic retained-state copies, preserving
the legacy migration identities and authorization defaults. Switch private consumers
to approved pinned artifacts or a separately reviewed synchronization mechanism only
after those checks pass. Keep the dependency direction private-to-public and do not
publish private policy or Pipeline source. Until that decision, no automatic sync,
dual-authoritative development, source deletion or external unarchive is authorized.
