# EHRFire authorization contract v1 — engineering specification

Status: **proposed technical contract; not an approved clinical policy or an
approved clinical backend**. Date: 2026-09-14. Covers M00-T05/M00-T07; implementation
belongs to M01/M04/M07. Exact jurisdiction rules and named reviewer sign-off
remain mandatory. ADR 0012 approves package isolation, not these policy choices.

## M01 implementation subset

The public core now defines v1 DTOs and the settings-selected protocol, checks
explicit repository context and membership/action ceilings, and evaluates query
constraints before limit/count. Only create/read/vread/history/search/update/
delete are supported, with synthetic-demo purpose. Tenant/type plus optional
exact logical IDs are the only compiled query predicates; all nonempty obligations
and unknown semantics deny. Permits are not cached; a post-operation freshness
check and access audit run in the same transaction. No shipped backend permits.

API and non-HTTP callers must use the repository; CI rejects chart ORM imports
from transport/extension consumers and EHR imports in Pipeline. This is trusted
application-code enforcement, not isolation from malicious in-process Python or
raw SQL. Full DB privilege/tamper resistance, policy-aware references, clinical
facts, grants/Consent, obligations and revocation concurrency remain M04/M07.
Diagnostic tests do not accept a clinical policy or the complete specification.

## 1. Authority and dependency boundary

EHRFire core owns the protocol, policy enforcement points (PEPs), repository,
validation and audit hooks. The intended-public `ehrfire-access` Django package
implements decision evaluation and policy projections in the same process and
database. Private policy packs configure approved behavior through interfaces;
neither package nor settings may disable mandatory enforcement.

Core contracts cannot depend on a private `authorization_contracts` package.
API views, admin, background commands, export/attachment services, history and
reference resolvers must use the same repository. Pipeline sees versioned
snapshot/proposal contracts, not chart models or raw querysets. A deployment
without an approved backend either fails startup or exposes only allowlisted
non-clinical health/metadata behind a deny-all backend.

## 2. Versioned protocol types

All contracts carry a schema version. Reject unknown required versions, actions,
obligations and policy inputs; never ignore an unknown restriction. These are
logical DTOs to implement in the public core, not a second persistence model.

| Type                      | Required semantics                                                                                                                                                                                                                                                   |
| ------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `AuthorizationRequestV1`  | Verified principal and principal kind; server-resolved tenant; action; requested resource/type/version or typed search; purpose; workload/client scope ceiling; assurance and interactive/background context; server time; correlation and policy-context references |
| `ResourceContextV1`       | Authoritative subject/compartment, steward/custodian, author/source, status, jurisdiction, profiles, security labels, retention/hold and version. Populate from trusted stored metadata, not client claims                                                           |
| `AuthorizationDecisionV1` | Permit/deny; decision ID; policy version and authority revision; matched authority/grant/relationship references; permitted actions/categories; scoped query constraint; typed obligations; safe reason code; evaluation/expiry timestamps                           |
| `QueryConstraintV1`       | Typed core-supported predicate tree over allowlisted indexed attributes with tenant and action scope; no raw SQL, Python callbacks, unrestricted queryset or serialized executable expression                                                                        |
| `ObligationV1`            | Typed audit, minimum-necessary selection, tested redaction profile, notification, retention or review obligation; handler requirement and timing; deny if an enforcement-required obligation cannot be satisfied                                                     |
| `AuthorizationBackendV1`  | Evaluate a request with trusted facts; compile supported search constraints; validate decision freshness in the enclosing operation; return deny or raise a sanitized error on uncertainty                                                                           |

These DTOs are server-internal unless a separate minimum-necessary API schema
explicitly exports fields. Decision evidence and principal/subject identifiers
are sensitive operational metadata, not analytics or routine-log payloads.
Do not accept a client-supplied `permit`, role ceiling, patient identity mapping,
policy version or proof of legal authority as authoritative.

## 3. Action vocabulary

Version independently addressable actions for discover/search, read, vread,
history, export/download, append/create, draft edit, signed correction/amendment,
sign/finalize, disclose/share, manage grants/delegates, archive/logical delete,
clinical operation and emergency access. Unknown actions deny.

A role is only an action ceiling. An organization grant is narrowed by active
membership, PractitionerRole, work/care relationship, purpose, resource policy,
time and assurance. Administrative configuration permission does not confer
general chart access. FHIR release/profile/terminology validation remains
required even after an authorization permit.

## 4. Extension-owned state and core-owned records

| Entity                            | Integrity/lifecycle requirements                                                                                                                                                                       |
| --------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Principal / PrincipalLink         | Separate human, organization and workload identities; verified opaque links to the exact tenant and FHIR identity; no account sharing or implicit global patient match                                 |
| RoleAssignment / CareRelationship | Scoped principal/organization/patient references, source/evidence, active interval, revision and invalidation history; revocation cannot leave derived grants active                                   |
| AccessGrant / AccessGrantVersion  | Stable grant identity; immutable versioned grantor/grantee, actions/categories/purposes/interval, delegation/redisclosure limits, evidence and state; scoped uniqueness and no silently broad wildcard |
| LegalAuthority                    | Exact authority/policy version, scope, provenance and review/expiry context; no invented jurisdiction exceptions or text interpreted as executable policy                                              |
| PolicySet                         | Exact jurisdiction/tenant pack and compiler version; explicit precedence/conflict semantics; no implicit fallback for unknown country/policy                                                           |
| BreakGlassSession                 | Eligible actor, patient, reason, purpose, scope, expiry, review/notification references; never a universal administrator role                                                                          |
| AccessDecisionRecord              | Append-only decision/correlation, policy/revision and matched evidence references, action/outcome/reason; payload-free where possible and protected from ordinary logging                              |

Canonical FHIR Consent, Provenance and AuditEvent remain EHRFire records. The
extension stores normalized enforcement inputs with exact source-version links,
not an alternative authoritative directive or copied chart. Model constraints,
transactions and restricted database privileges enforce integrity; ORM-only
append-only methods are insufficient evidence of tamper resistance.

## 5. Proposed evaluation order and policy conflict handling

1. Verify identity, client/workload audience, coarse scopes and assurance.
   Resolve service/tenant/principal bindings on the server; deny ambiguous or
   inactive mappings. UUID possession never establishes access.
2. Require a registered exact policy version and approved enforcement backend.
   Validate the action and resource/search context; resolve no hidden clinical
   resource merely to improve an error message.
3. Apply non-negotiable tenant, integrity, retention and action ceilings.
   Determine applicable patient self-access, grant/relationship, representative,
   independent-authority or emergency basis under the reviewed policy.
4. Intersect applicable permissions with purpose, sensitivity, time, context and
   data-category restrictions. Never union unrelated partial grants to invent a
   broader authorization. The exact multi-grant/authority conflict algorithm
   needs reviewer approval and versioned tests before use.
5. Return a constrained permit only if a valid basis and all mandatory facts are
   known and every required obligation is enforceable. Otherwise deny without
   disclosing hidden resource existence or the other person's policy details.

Patient self-access is a proposed protected baseline, not an unconditional
cross-tenant privilege. Exceptions, legal-authority precedence, representatives,
minor transitions, sensitive notes, consent denial versus treatment authority
and disclosure obligations require the launch-jurisdiction decision. Until
approved, affected paths stay denied. No generic `owner` field resolves them.

## 6. Queries, traversal and redaction

Compile the typed constraints into parameterized database predicates before
clinical rows, counts, pagination or aggregation are evaluated. Test mixed
authorized/unauthorized results and empty/deny constraints. The compiler accepts
only core-owned operations and bound values; unsupported constructs deny.

Apply current policy to historical versions and each reference/include/Bundle
target, not only the parent resource. Avoid timing/error/count leakage where
the non-disclosure contract requires it. Snapshot selection must enforce the
requested purpose/categories before constructing the Bundle. Prefer complete
resource/category exclusion; element redaction needs a validated safe profile
that preserves valid, non-misleading FHIR. Unknown redaction obligations deny.

## 7. Transactions, concurrency and Consent compilation

Mutations evaluate current authority in a transaction using a documented lock
order or equivalent revision fencing. Lock/validate tenant policy revision and
affected resource state consistently; check policy freshness again before
commit. ETags constrain clinical version changes, not permission freshness.
Test revocation, membership/policy changes, signing and writes racing each other.

Consent acceptance commits its canonical version, validated compiled projection,
source/compiler/policy version links, changed authority revision, audit and
payload-free outbox atomically. Reject the transaction on unsupported semantics,
projection mismatch or unmet obligations; never leave canonical and enforcement
states disagreeing. Rebuilding projections must be deterministic and must not
grant access until the rebuild is complete and validated.

Clinical repository mutations similarly commit generated projections, immutable
JSON, current pointer, reference/search indexes, Provenance, audit and outbox
together. Denied requests require a protected audit path that survives rollback
of the rejected clinical transaction. Required audit failure is fail-closed;
notification delivery may be an approved transactional outbox obligation rather
than a synchronous network call. Exact operational policy needs approval.

## 8. Revocation, caching, delegation and jobs

Do not cache permits initially. If later needed, cache entries must bind tenant,
principal/action/purpose/context, resource version, exact policy/authority
revision and bounded expiry; prove invalidation/freshness and fail closed if
current authority cannot be confirmed. No stale-while-revalidate permits.

Tokens establish identity/scopes, not a snapshot of mutable grants. Revocation
is prospective and cannot silently erase retained lawfully disclosed copies.
Representatives have their own identity and verified authority. Delegation is
non-transitive unless explicitly allowed and can never expand actions, data,
purpose, period or redisclosure beyond its parent authority.

Pipeline/worker jobs reauthorize every new snapshot and any proposed write,
including retries. Broker envelopes contain only opaque job/tenant/correlation
IDs. Lookup resolves current workload identity and stored user context through
approved APIs, never a broadly reusable permission token. Events invalidate
caches/trigger reconciliation but delayed event delivery must not be necessary
for the authoritative EHRFire backend to observe its own current revocation.

## 9. REST and package interfaces

| Interface                          | Minimum contract / enforcement                                                                                                                         |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Clinical FHIR routes               | The same policy-aware repository for all reads, writes, history, search, Bundle and operations; exact supported capabilities only                      |
| Internal clinical snapshots v1     | Authenticated purpose/category-bounded request; Bundle plus exact resource/version/hash and opaque decision references; no raw chart query passthrough |
| Proposed clinical update v1        | Authenticated Pipeline/clinician context, idempotency, input/current versions and review evidence; EHRFire independently reauthorizes and validates    |
| Grants / revocation / delegates v1 | Policy-aware grantor authority, explicit version/concurrency, immutable history, bounded scopes and no broadening                                      |
| Patient transparency / export v1   | Verified subject/representative identity, current exception policy, minimum-necessary disclosure history and protected export audit                    |
| Emergency sessions v1              | Narrow actor/patient/purpose/expiry with reason, review and policy-permitted notification; no bulk export or grant management                          |

Exact routes and generated OpenAPI schemas are M06/M07 deliverables. Never
hand-maintain duplicate public serializers or mistake this table for working
endpoints. Use sanitized versioned errors; unsupported backend/contracts fail
startup or deny all clinical requests. No clinical payloads in query URLs.

## 10. Required validation and approval

Test missing/misconfigured backend, unknown action/obligation/policy, direct ORM
bypass, wrong service/tenant, forged identity/authority, self-access exceptions,
patient/practitioner/organization/lab/payer/representative/emergency roles,
property restrictions, mixed-result searches, history/reference/attachment
traversal, grant conflicts and expired/revoked/overdelegated authority.

Test Consent/resource rollback at each write stage, deterministic projection
rebuild, policy/grant/membership races, stale still-valid tokens, revoked queued
jobs, duplicate proposals, audit loss/tampering, deployment/backend restart,
PHI-safe logs/events and patient transparency privacy. Run combined migration
graphs and core-only/private-composition installation tests with synthetic data.

Clinical/privacy/legal/security reviewers must approve the action/basis matrix,
conflict and exception rules, cross-custodian identity policy, retention and
emergency controls. No reviewer identity or approval has been supplied. This
document completes the engineering draft, not M00-T05/T07 approval or M07 code.
