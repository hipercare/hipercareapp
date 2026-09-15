# ADR 0005: Third-party service and reciprocal-license boundaries

- Status: Accepted as engineering policy; legal review remains required
- Date: 2026-08-18

## Context

HiPerCare is proprietary and is not distributed as open-source software. Some useful infrastructure
or EHR products have reciprocal, network-copyleft, source-available, or commercial-use terms. The
product owner permits such software when it is a separate service that HiPerCare does not modify and
its use does not impose conflicting obligations on the proprietary application.

## Decision

An independently deployed third-party service may be considered when all of the following are true:

1. HiPerCare communicates through a documented, standard or vendor-supported network protocol.
2. The service is a separate process/image and no service code is copied, linked, vendored, or loaded
   into a HiPerCare process.
3. The upstream image is pinned and unmodified. Configuration, migrations using documented APIs, and
   ordinary user-created workflow/data artifacts are recorded separately from source modifications.
4. The service is replaceable and does not become a hidden source of HiPerCare authorization or AI
   governance.
5. Required notices, source offers, deployment obligations, trademarks, commercial/OEM restrictions,
   hosted-service clauses, and redistribution terms are reviewed for the exact version and use.
6. The architecture and deployment packaging are reviewed again before distributing the service with
   an appliance, modifying it, adding in-process plugins, or exposing it as a customer-facing product.

A container is operational isolation, **not an automatic legal boundary**. Legal review owns the
license conclusion. Engineering maintains the register in
`docs/compliance/third-party-service-register.md` and fails release when a required review is open.

Permissively licensed libraries may be used in process after dependency, provenance, notice, security,
and compatibility review. HiperHealth 0.7.0 is the initial example: it is an open-source BSD-3-Clause
library loaded only by the restricted HiPerCare AI worker. HiPerCare remains the proprietary product and
must not be renamed or represented as HiperHealth.

ADR 0009 applies this policy to Celery 5.6.3 as an in-process BSD-3-Clause dependency and RabbitMQ
4.3.5 as an unmodified private MPL-2.0 service. Exact transitive notices and production deployment
review remain required; a container does not waive those obligations.

## Consequences

- Odoo may be evaluated as an isolated operational ERP, not the clinical repository by default.
- An external EHR such as OpenEMR, OpenMRS/Bahmni, or GNU Health needs exact-version API, safety,
  operational, and license review before selection.
- n8n remains private. Embedding, white-labeling, exposing it to customers, or using it outside the
  permitted internal scope requires a commercial-terms review.
- Modified third-party service images and private in-process add-ons are not approved by this ADR.
