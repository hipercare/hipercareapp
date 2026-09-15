# Third-party service boundary register

This engineering register is not legal advice. Release owners must attach the exact license text,
notices, image digest, security review, and counsel/procurement decision before production use.

Architecture update: 2026-09-14. ADR 0012 selects the EHRFire name and
backend-only reusable/private-composition boundary; source paths, licenses and
versions in the inventory below are still pre-migration. Frontends are separate
components, not dependencies of the reusable Django backend. ADR 0013 sets a
newest-compatible evaluation policy, not automatic upgrades or renewed legal
approval. The access extension's release license and complete notices still
need explicit review; private visibility does not remove existing obligations.

Last engineering review: 2026-09-05. ADR 0010 removed OpenEMR as the selected
clinical backend and introduced the extraction-ready Apache-2.0 EMRFire
project; ADR 0011 records its independent and white-label identity. The stack
also includes MIT `pydantic-djmodel`, FHIR R5 definitions, and BSD-licensed
`fhir.resources` implementation dependency. This is an engineering inventory,
not legal or production approval.

| Component | Use and boundary | Code relationship | Current decision |
| --- | --- | --- | --- |
| EMRFire 0.1.0 experimental | Independent, white-label FHIR R5 clinical repository developed in `projects/ehrfire` and intended for its own repository | Apache-2.0 source consumed by HiPerCare through public Django extension points or versioned APIs; no reverse proprietary dependency | Name and engineering license selected by ADRs 0010/0011; governance, trademark clearance, notices, generated-artifact provenance, and public-release review remain open |
| pydantic-djmodel 0.2.0-dev | Deterministic build-time model generator under `packages/pydantic-djmodel` | MIT source initialized from OSL Incubator commit `cec272907a07baf66d1341fa91fa9dd8acb9043a`; no proprietary or FHIR policy in core | Temporary monorepo development accepted; dependency and source-boundary checks required before returning upstream |
| Django 6.0 series / Django REST Framework 3.16 series | Shared Python HTTP framework for the two target backends and reusable EHR packages | Permissive BSD-3-Clause dependencies; no reciprocal license linkage | Architecture accepted; exact resolved versions, transitive notices, security support, and Python 3.14 verification required in the lock/release evidence |
| Pydantic 2.x | DTO validation and generator input | Permissive MIT dependency | Accepted as replaceable implementation tooling; exact resolved version and transitive notices required |
| React 19.2.7 / TanStack Query 5.x | Existing separate professional-client shell; publication/placement under review | Permissive MIT dependencies | Initial shell accepted; exact lock, notices, accessibility, security, and browser support verification remain |
| fhir.resources 8.3.0 | Replaceable Pydantic v2 implementation models for the bounded R5 registry | Exact BSD-3-Clause Python dependency; official FHIR definitions remain authoritative | Initial pin accepted; transitive dependency, generated-code provenance, Python 3.14, and conformance verification remain open |
| hl7.fhir.r5.core 5.0.0 | Authoritative R5 StructureDefinitions and search/conformance metadata | Official FHIR package reports CC0-1.0 in the package registry; no artifact is currently vendored | Exact version selected; checksum, notice verification, approved acquisition/cache, profiles, terminology, and validator evidence remain open |
| HiperHealth 0.7.0 | In-process library inside the restricted non-HTTP AI worker | Direct package reports BSD-3-Clause and is pinned from PyPI | Direct-license boundary accepted; transitive notices/security and clinical execution approval remain open |
| Celery 5.6.3 | In-process task library in the core API image and private worker | Direct BSD-3-Clause Python dependency; RabbitMQ protocol boundary | Synthetic foundation accepted; exact transitive notices, initial Python 3.14 support, security, crash/redelivery, and production support review remain open |
| RabbitMQ 4.3.5 | Private Celery message broker; identifier-only envelopes and no result authority | Unmodified pinned MPL-2.0 service over AMQP; no proprietary linkage or modifications | Synthetic foundation accepted; image digest/notices, TLS, support lifecycle, cluster topology, queue/dead-letter policy, and operations review remain open |
| Flower 2.0.1 | Optional loopback-only development diagnostics for Celery identifiers | BSD-3-Clause Python dependency in the core image; disabled by default and no persistent volume | Development only; prohibited for production/PHI until access, retention, redaction, and operational need are approved |
| n8n 2.34.6 | Optional private external-integration orchestrator over HTTP/PostgreSQL/Redis; opaque job envelopes only | Unmodified pinned upstream image; no HiPerCare or EMR code linked into n8n; current export is inactive and fail-closed | Deferred until a concrete integration justifies it; internal AI/document execution is prohibited; written confirmation of exact commercial/license and acceptable-use terms remains a production gate |
| Keycloak 26.4 | Optional local OIDC service | Unmodified upstream image and OIDC boundary | Local development only; production identity decision open |
| MinIO 2025-04-22 | Private S3-compatible object-storage service | Unmodified pinned upstream image and S3 boundary | Development foundation; production object store decision open |
| PostgreSQL 18 | Database service | Standard database protocol | Foundation approved subject to normal notices/operations |
| Redis 8.2 | Queue/cache service | Standard protocol | Foundation approved subject to exact image-license review |
| Odoo | Potential ERP service for billing/inventory/accounting | Network API only under this policy | Not selected; not clinical truth; exact edition/version review required |
| OpenEMR 8.2.0 | Historical synthetic Connected-mode adapter; not selected by ADR 0010 | GPL-3.0-or-later service boundary remains relevant only if a future deployment selects it | Superseded and scheduled for removal after references are retired; no compatibility or production support promise |

Do not infer that a row is production approval. Update this table whenever the exact version, image,
distribution model, code relationship, or customer exposure changes.

If OpenEMR or another reciprocal service is selected later, merely placing
programs in separate containers is not the license test. Reapply ADR 0005 to
the exact delivery and integration model. The permissive EMRFire boundary is
also subject to complete dependency, patent, notice, trademark, generated-code,
and distribution review before public or customer release.
