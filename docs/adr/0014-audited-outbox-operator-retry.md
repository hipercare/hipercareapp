# ADR 0014: Audited, opt-in EHRFire dead-letter retry

- Status: accepted engineering default under the user's delegated decision authority
- Date: 2026-09-16
- Scope: M04-T10 operator retry only; not clinical, identity-provider or release approval

## Context and assumptions

The existing `ehrfire_outbox --retry EVENT_UUID` reset attempts without retaining
who requested the reset, why, or the previous failure state. Repeated commands
could also reset a subsequent dead-letter episode. Fix this generic operational
gap without selecting a transport or adding a publicly reachable administrative
API. The user authorized reasonable implementation assumptions and requested
that both the choices and future alternatives be recorded.

Assume a trusted administrative process already controls shell access. A supplied
local user ID is an **operator assertion**, not authentication of the person at
the terminal. No shared demo account, password-login endpoint, OIDC provider or
workload verifier is introduced. Production needs approved privileged-access
and identity binding; these receipts alone do not supply it.

## Decision

1. Keep the reusable mechanism, models, migrations and tests in Apache-2.0 EHRFire.
   Leave composition/activation and any future proprietary policy outside it.
   Add no dependencies, frontend build step or Pipeline import; retain all
   legacy Django database/migration identities and existing licenses.
2. Default to deny. A trusted settings composition must explicitly select
   `EHRFIRE_OUTBOX_RETRY_POLICY = "tenant-administrator/1.0.0"`. Empty, missing
   and unknown selections deny. No supplied deployment selects the policy.
3. The initial operational ceiling requires a freshly read active local user,
   active tenant and active **administrator membership in that tenant**. Global
   staff/superuser status, clinical roles and a resource UUID do not suffice.
   No clinical read/write authority follows from operational membership.
4. Require explicit tenant/event/request UUIDs, an exact aware observed
   dead-letter timestamp and a reason code. Use no free-text reason, incident
   URL, credential, exception payload or clinical document. Preserve event
   identity and existing downstream consumer receipts.
5. Lock tenant, user, membership and event; write a protected operator receipt
   and reset the event in one transaction. Store the original local user key
   as well as membership UUID so reassignment cannot rewrite actor evidence.
   Require an independent commit boundary; no delivery or external effects.
6. Bind idempotency to tenant, actor, event, reason and observed episode. An
   identical request returns a replay acknowledgement after fresh authorization
   without touching delivery state, including if a newer failure has occurred.
   Changed intent needs a new request UUID; stale state must be re-inspected.
7. Receipts retain versioned local checksums and append-only ORM/PostgreSQL
   guards. PostgreSQL also rejects clearing a dead letter without matching
   retry evidence. These are not signed/WORM records or protection against
   privileged SQL, trigger removal, forged inserts or table-owner access.

## Alternatives and how to change later

| Topic                      | Current default and reason                                                              | Future alternative / change required                                                                                                                                                                   |
| -------------------------- | --------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Who may retry              | Opt-in tenant administrator; no new role hierarchy for a synthetic MVP                  | Dedicated tenant-scoped operations grants, or two-person approval, through a versioned public operator-policy contract; keep proprietary decisions in private extensions and add revocation/race tests |
| Identity                   | Trusted shell/process asserts an existing local user key; not terminal authentication   | Verified OIDC/workload principal plus a protected administrative adapter; retain the same domain transaction and bind the actor independently of request fields                                        |
| Generic Django permissions | Not used as a substitute for tenant scope                                               | Add an independent permission ceiling if needed; do not let global permissions/superuser shortcuts replace tenant checks, and avoid stale permission caches                                            |
| Retry control              | Explicit operator action, bounded existing attempt budget                               | Reviewed scheduler/adaptive retry policy with bounded budgets, supervision and alerts; never automatically retry every dead letter indefinitely                                                        |
| Episode guard              | Exact stored dead-letter timestamp plus tenant-scoped request UUID                      | Introduce an explicit generation UUID/counter with an additive migration if transports need a different concurrency token; preserve prior receipts                                                     |
| Reason data                | Three bounded operational codes; unknown historic error text becomes `unclassified`     | Versioned reason vocabulary and a separately protected incident-reference contract; no PHI/free-text logging                                                                                           |
| Audit durability           | Database receipt + local checksum + append-only guards                                  | Independent signed checkpoints/WORM retention and durable denial auditing after storage, retention, identity and reviewer decisions                                                                    |
| Publication                | Existing Apache code remains a local publication-disabled candidate; monorepo canonical | Reviewed extraction/release under ADR 0012 and M10; no private composition/policy/history export                                                                                                       |

Changing an authority ceiling or receipt meaning requires a new versioned policy
and reviewed migration/tests, not a silent reinterpretation of historical rows.
No historical retry receipt is invented. Do not reverse the receipt migration
on retained data as a rollback shortcut; disable the policy and delivery and
review forward recovery instead.

## Standards basis and limits

The tenant ceiling and fresh database reads deliberately avoid treating global
permissions or cached user permission objects as object-level authorization.
See [Django 6 authentication/permissions](https://docs.djangoproject.com/en/6.0/topics/auth/default/).
Transactional locking follows [Django's `select_for_update` contract](https://docs.djangoproject.com/en/6.0/ref/models/querysets/#select-for-update);
SQLite cannot establish its concurrency guarantees.
Bounded event codes and avoiding sensitive exception/clinical content follow
[OWASP logging guidance](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html).
These sources guide the engineering choice, not a compliance certification.

Validation and remaining acceptance gates are in
[the operator-retry evidence](../validation/m04-operator-retry.md).
