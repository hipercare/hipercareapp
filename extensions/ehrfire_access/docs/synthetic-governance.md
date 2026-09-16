# Synthetic access governance v1

Opt-in non-production read infrastructure, **not an approved clinical access
system**. Defaults remain `EHRFIRE_ACCESS_SYNTHETIC_ENABLED = False` and
`EHRFIRE_ACCESS_POLICY_PACKS = {}`. Missing selection, wrong pack version/hash,
unsupported purpose and staging/production environments deny. No environment
variable activates the experiment.

## Data and identity boundary

The extension owns the `ehrfire_access` migration namespace in the EHR database.
Principal, PrincipalLink, RoleAssignment, CareRelationship, AccessGrant,
AccessGrantVersion, PolicySet, LegalAuthority, BreakGlassSession, ResourceBinding,
Revocation and AccessDecisionRecord are append-only facts. AuthorityState tracks
the tenant revision and event sequence. No editable admin or public provisioning,
identity, grant or audit endpoint is registered.

Principal links are **trusted verifier/operator assertions**. `provision` must
never become an HTTP model/field deserializer. No OIDC, assurance/proofing or
credential verifier is shipped. Evidence UUIDs refer to externally controlled
evidence; their presence does not verify it. Domain commands require the caller
to supply a current, server-verified actor, never a browser-selected identity.

Core's `read_version_evidence` returns minimal metadata after ordinary authorized
vread. Binding admission requires Patient/Encounter/Observation with the explicit
`urn:ehrfire:data-class` / `synthetic` tag and no security labels. It stores exact
version UUID/hash/type/ID and a bounded native patient reference, not chart JSON.
Tags are not proof of de-identification. This is not a clinical compartment or
sensitivity policy. Admission never bootstraps read authority: tests seed through
a test-only backend excluded from wheels.

## Exact read authority

Core authorization contracts are **1.1.0**. QueryConstraint adds optional
`version_ids`: `None` retains older unrestricted-version behavior for other
reviewed backends; an empty tuple permits no versions. The synthetic backend
always supplies exact UUIDs. Read/vread/history/search filter in SQL before payload
materialization; reference resolution/search also enforce target version scope.
New versions inherit no permission. Version-bound constraints cannot authorize
mutations. Update concrete backends with this contract; do not silently accept
old-schema decisions.

Synthetic self-read requires active tenant membership/account, a current
provisioned patient link, role ceiling and admitted versions for that patient.
Practitioner reads additionally require an accepted grant, purpose and current
care relationship. Organization access also requires a live organization/link,
scoped role membership, verified-role assertion and matching assignment. A direct
relationship is not an organization assignment. Role-only access always denies.

This is not real cross-custodian self-access, Consent, legal precedence,
jurisdiction exceptions or safe redaction. Representative/service/emergency
authority, labels, unknown actions, exports and clinical mutations deny.
LegalAuthority and BreakGlassSession are **review-required evidence**, never
alternative permit paths.

## Grant lifecycle and revocation

Trusted services create pending explicit read/vread/history/search grants for
1–20 admitted versions, synthetic purpose and at most one-day expiry. Recipients
accept; organization acceptance requires a provisioned delegate role and scoped
role link. Grantors may narrow actions, versions and time, never expand them.
Revocation is terminal and prospective. No wildcard or transitive delegation,
clinical signature or interoperable FHIR Consent is implied.

Commands lock the tenant first, matching the chart lock order, check the expected
grant version and append hash-linked terms/evidence. Authority changes advance a
tenant revision. Final repository-group checks and subsequent requests/retries
re-evaluate current authority. No permit cache exists; decisions expire within
ten seconds and still require current account, links, roles, relationship, grant
and exact policy. Identity-provider session termination and live queued-work
integration remain unimplemented.

## Audit, migrations and operational limits

Content-free authority/decision events are tenant-sequenced and hash-chained.
Successful decisions commit with their repository transaction. Standalone denied
evaluations can record safely, **but denial records inside aborted transactions
roll back**. This is not durable denial auditing. A reviewed sink, independent
checkpoints, FHIR AuditEvent/Provenance mapping and safe patient transparency
remain open; no raw or patient-facing audit export exists.

ORM guards are not a sandbox against trusted Python. Migration 0002 creates the
extension tables; 0003 adds PostgreSQL UPDATE/DELETE guards and 0004 pins the
selected policy through an explicit pointer (never fallback to older facts). SQLite does not prove
those guards. Owners, TRUNCATE, trigger removal and database restoration remain
outside this protection; separated runtime roles/checkpoints are still required.
No retained chart payload, legacy app identity or migration key is rewritten.
Review backup/upgrade before applying to retained databases; do not delete data
or downgrade populated fact tables to repair an error.

Selected roles, grants, versions and grant histories are bounded at 100; overflow
denies instead of silently truncating authority. This is not a measured production
policy-query architecture. Grant/audit hash chains do not establish signatures,
identity proof or tamper resistance against database owners.

## Separate demonstration and private composition

React's `/demo/governance` uses generated design-only grant types and fixed
invented records, with no HTTP or persistent storage. The perspective selector,
preview and local history are explicitly **simulation**, never authentication,
enforcement or an audit log. It illustrates acceptance, revocation, expiry and
stale-state conflicts. No clinical encounter/sign/amend/export workflow is enabled.

The private package retains an empty runtime registry; `SYNTHETIC_PACKS` is a
separate exact evaluation input, not loaded by the default composition. No
clinical/legal rules enter country packs. Public runtime access code imports no
private policy, frontend, chart ORM or chart service internals; its evidence
interface is in core. Source-only integration tests may exercise the public API
composition and repository without leaking into wheels.
