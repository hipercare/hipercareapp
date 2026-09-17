# Foundation hazard log

Status: preliminary; no clinical functionality is enabled.

| Hazard                                                        | Potential harm                                  | Foundation mitigation                                                                                                     | State                                                          |
| ------------------------------------------------------------- | ----------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------- |
| Cross-tenant disclosure                                       | Privacy harm and unsafe decision                | Tenant-keyed R5 resources; active membership lookup; cross-tenant tests                                                   | Purpose/relationship/property policy open                      |
| Wrong or competing clinical repository                        | Stale/incorrect chart used for care             | One native R5 system of record; external EHR path not selected                                                            | Import/reconciliation policy open                              |
| UI capability mistaken for authorization                      | Unauthorized action or disclosure               | Server membership and write-role checks                                                                                   | Object/purpose/consent policy open                             |
| Unsupported FHIR behavior silently degrades                   | Missing or incorrect chart update               | Explicit resource/interaction/search allowlist and OperationOutcome failure                                               | Official validator/profile/terminology tests open              |
| FHIR package, Pydantic model, and persisted schema drift      | Data loss or incorrect validation               | Exact Python dependency, generation manifest, immutable JSON history                                                      | Official package checksum and schema-diff release gate open    |
| AI draft mistaken for signed record                           | Incorrect care                                  | Explicit draft lifecycle and review constraint                                                                            | Controlled in foundation                                       |
| Unsupported output accepted                                   | Incorrect care                                  | Versioned schema and deterministic validation                                                                             | Controlled in foundation                                       |
| Missing or weak evidence                                      | Misleading recommendation                       | Evidence required for non-abstaining drafts                                                                               | Controlled in validator                                        |
| Worker duplicate execution                                    | Duplicate external action                       | Tenant/correlation/dispatch validation and idempotent synthetic task                                                      | External side-effect idempotency and redelivery tests open     |
| Committed job is never published                              | Delayed or missing clinician result             | Post-commit publisher confirms and authoritative queued state                                                             | Transactional dispatch reconciliation and stuck-job alert open |
| Audit modification                                            | Loss of accountability                          | Append-only application behavior                                                                                          | Requires database hardening                                    |
| Provider data retention                                       | Unauthorized disclosure                         | Model calls disabled                                                                                                      | Requires provider approval                                     |
| HiperHealth stage runs without approved context               | Unsafe or excessive AI processing               | Pinned worker runtime; opaque envelope validation; no clinical task registered                                            | Requires intended use, scoped snapshot, and evaluation         |
| Checklist or missing-field prompt is mistaken for triage      | Delayed or inappropriate care                   | Bounded documentation-only intended use; deterministic clinician-authored checklist; excluded cases leave the AI path     | Clinical content and human-factors approval required           |
| n8n receives clinical content or becomes a decision authority | Excessive disclosure or unsafe automated action | External-integrations-only service; opaque job envelope; Django authorization/job truth; internal AI/documents use Celery | Workflow implementation, review, and terms approval required   |
| Country configuration leaks data or policy across deployments | Privacy, legal, or patient-safety harm          | One clinic per country deployment with separate data, keys, credentials, backups, and audit                               | Country packs and deployment review required                   |

Hazard severity, probability, detectability, ownership, verification evidence, and residual-risk
acceptance must be added after intended use and jurisdiction are approved.

## 2026-09-14 — M00 governance and two-backend hazard extension

These are engineering hazard candidates, not scored/accepted clinical risks.
Controls and tests remain required work; the first workflow, jurisdiction and
accountable clinical/privacy/security reviewers have not been supplied.

| Hazard                                                           | Potential harm                                           | Required control / evidence                                                                  | State                           |
| ---------------------------------------------------------------- | -------------------------------------------------------- | -------------------------------------------------------------------------------------------- | ------------------------------- |
| Organization grant silently broadens to all employees            | Unauthorized disclosure or clinical change               | Current membership/role/assignment/purpose intersection and negative matrix                  | M07; policy approval open       |
| Patient or representative identity is linked to the wrong chart  | Disclosure, missing access or incorrect correction       | Verified identity/tenant/custodian binding; no shared accounts/global matching               | D04 and M07 open                |
| Retention, minor or legal-authority rules are invented by code   | Incorrect withholding/disclosure or unlawful destruction | Approved exact policy packs, exception provenance and review                                 | D04; no clinical rules selected |
| Revocation races a queued job or chart write                     | Continued unauthorized use or amendment                  | Current-policy reauthorization, transaction revision fencing and race tests                  | M04/M07/M08 open                |
| Element redaction changes clinical meaning                       | Misleading or unsafe decision                            | Prefer resource/category boundaries; validated safe-redaction profiles only                  | Clinical profile/review open    |
| Partial Consent projection disagrees with canonical directive    | Wrong effective permissions                              | Atomic exact-version compilation, rollback/rebuild and concurrency evidence                  | M04/M07 open                    |
| Break-glass becomes unrestricted or permanent access             | Excess disclosure or unaudited change                    | Narrow purpose/patient/expiry, no grants/bulk export, protected retrospective review         | Policy and M07 open             |
| Stale or duplicate Pipeline proposal becomes chart truth         | Conflicting or repeated clinical action                  | Explicit clinician review, current EHR authorization/versions and idempotent promotion       | M08 open; no clinical AI        |
| Denied access loses audit or disclosure history leaks internals  | Privacy/accountability harm                              | Protected denial audit outside rejected transaction and policy-aware transparency            | M07 and security review open    |
| Backend-only package extraction drops safety enforcement         | Unsafe reuse outside HiPerCare                           | Non-bypassable core repository, backend-absence denial and standalone tests                  | M01/M07 open                    |
| Namespace/database migration loses retained history or authority | Lost records, incorrect access or duplicate chart        | Reviewed forward migrations, permission mapping, backup/restore and single-authority cutover | M01/M09 open; no reset approval |

Severity, probability, detectability, named ownership, validation and residual-risk
acceptance remain for accountable reviewers; documenting this extension does not
complete those approvals or enable a clinical endpoint.
