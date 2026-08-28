# Third-party service boundary register

This engineering register is not legal advice. Release owners must attach the exact license text,
notices, image digest, security review, and counsel/procurement decision before production use.

| Component | Use and boundary | Code relationship | Current decision |
| --- | --- | --- | --- |
| HiperHealth 0.7.0 | In-process library inside private AI service | Direct package reports BSD-3-Clause and is pinned from PyPI | Direct-license boundary accepted; transitive notices/security and clinical execution approval remain open |
| Celery 5.6.3 | In-process task library in the core API image and private worker | Direct BSD-3-Clause Python dependency; RabbitMQ protocol boundary | Synthetic foundation accepted; exact transitive notices, initial Python 3.14 support, security, crash/redelivery, and production support review remain open |
| RabbitMQ 4.3.5 | Private Celery message broker; identifier-only envelopes and no result authority | Unmodified pinned MPL-2.0 service over AMQP; no proprietary linkage or modifications | Synthetic foundation accepted; image digest/notices, TLS, support lifecycle, cluster topology, queue/dead-letter policy, and operations review remain open |
| Flower 2.0.1 | Optional loopback-only development diagnostics for Celery identifiers | BSD-3-Clause Python dependency in the core image; disabled by default and no persistent volume | Development only; prohibited for production/PHI until access, retention, redaction, and operational need are approved |
| n8n 2.34.6 | Selected private external-integration orchestrator over HTTP/PostgreSQL/Redis; opaque job envelopes only | Unmodified pinned upstream image; no HiPerCare code linked into n8n; current export is inactive and fail-closed | Synthetic external-integration lifecycle accepted; internal AI/document execution is prohibited; written confirmation of exact commercial/license and acceptable-use terms remains a production gate |
| Keycloak 26.4 | Optional local OIDC service | Unmodified upstream image and OIDC boundary | Local development only; production identity decision open |
| MinIO 2025-04-22 | Private S3-compatible object-storage service | Unmodified pinned upstream image and S3 boundary | Development foundation; production object store decision open |
| PostgreSQL 18 | Database service | Standard database protocol | Foundation approved subject to normal notices/operations |
| Redis 8.2 | Queue/cache service | Standard protocol | Foundation approved subject to exact image-license review |
| Odoo | Potential ERP service for billing/inventory/accounting | Network API only under this policy | Not selected; not clinical truth; exact edition/version review required |
| OpenEMR 8.2.0 | Selected first Connected-mode clinical repository; separately deployed, unmodified, and authoritative | Upstream API documentation reports GPL-3.0; versioned SMART/FHIR or documented OpenEMR API only, with no direct database or proprietary linkage | Disabled adapter boundary and synthetic transport implemented; live client, exact image, complete notices/dependencies, security maintenance, API conformance, support, distribution, and deployment review required |

Do not infer that a row is production approval. Update this table whenever the exact version, image,
distribution model, code relationship, or customer exposure changes.
