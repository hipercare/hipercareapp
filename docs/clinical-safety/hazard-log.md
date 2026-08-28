# Foundation hazard log

Status: preliminary; no clinical functionality is enabled.

| Hazard | Potential harm | Foundation mitigation | State |
| --- | --- | --- | --- |
| Cross-tenant disclosure | Privacy harm and unsafe decision | No patient API; tenant-keyed models; authorization tests required | Open |
| Wrong or competing clinical repository | Stale/incorrect chart used for care | One active repository configuration; unknown adapters fail closed | Partially controlled |
| UI capability mistaken for authorization | Unauthorized action or disclosure | Server role intersection; no clinical endpoint | Object/purpose/consent policy open |
| Unsupported adapter behavior silently degrades | Missing or incorrect chart update | Explicit operation conformance and unsupported-adapter failure | Conflict/reconciliation tests open |
| AI draft mistaken for signed record | Incorrect care | Explicit draft lifecycle and review constraint | Controlled in foundation |
| Unsupported output accepted | Incorrect care | Versioned schema and deterministic validation | Controlled in foundation |
| Missing or weak evidence | Misleading recommendation | Evidence required for non-abstaining drafts | Controlled in validator |
| Worker duplicate execution | Duplicate external action | Tenant/correlation/dispatch validation and idempotent synthetic task | External side-effect idempotency and redelivery tests open |
| Committed job is never published | Delayed or missing clinician result | Post-commit publisher confirms and authoritative queued state | Transactional dispatch reconciliation and stuck-job alert open |
| Audit modification | Loss of accountability | Append-only application behavior | Requires database hardening |
| Provider data retention | Unauthorized disclosure | Model calls disabled | Requires provider approval |
| HiperHealth stage runs without approved context | Unsafe or excessive AI processing | Pinned runtime; opaque envelope validation; execution endpoint absent | Requires intended use, scoped grant, and evaluation |
| Checklist or missing-field prompt is mistaken for triage | Delayed or inappropriate care | Bounded documentation-only intended use; deterministic clinician-authored checklist; excluded cases leave the AI path | Clinical content and human-factors approval required |
| n8n receives clinical content or becomes a decision authority | Excessive disclosure or unsafe automated action | External-integrations-only service; opaque job envelope; Django authorization/job truth; internal AI/documents use Celery | Workflow implementation, review, and terms approval required |
| Connected pilot uses stale or incorrectly mapped OpenEMR data | Incorrect draft or chart conflict | Source/version provenance; explicit adapter conformance and reconciliation gates | Production OpenEMR adapter not implemented |
| Country configuration leaks data or policy across deployments | Privacy, legal, or patient-safety harm | One clinic per country deployment with separate data, keys, credentials, backups, and audit | Country packs and deployment review required |

Hazard severity, probability, detectability, ownership, verification evidence, and residual-risk
acceptance must be added after intended use and jurisdiction are approved.
