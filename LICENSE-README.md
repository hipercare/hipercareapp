# HiPerCare licensing

HiPerCare's application source is available under the
[Business Source License 1.1 (BUSL-1.1)](LICENSE), with a two-year transition
to the [BSD 3-Clause License](LICENSE-BSD-3-Clause). BUSL is source-available,
not an OSI-approved open-source license.

## Before the Change Date

- Copying, modifying, redistribution under BUSL and non-production use
  (including development, testing, evaluation and research) are allowed.
- Non-commercial production use is allowed by the Additional Use Grant
  only if it does not offer a competing product or service.
- Commercial production use, including internal commercial deployment, and
  competing production services require separate permission from the
  relevant copyright holders. Contact the repository maintainers through
  the HiPerCare GitHub organization for licensing inquiries.

## Two-year transition

Each version changes to BSD-3-Clause on the second anniversary of its first
public distribution under BUSL. For example, a version first distributed
under BUSL on December 7, 2026 changes on December 7, 2028. Earlier publication
without BUSL does not by itself start this clock. New versions have independent
dates; a new release does not reset an older version's Change Date. After its
Change Date, the version may be used commercially, including in competing
products, under BSD-3-Clause and any applicable third-party terms.

For tagged versions, record the first public BUSL distribution date and its
calendar Change Date in release notes, retain both license texts in source
and binary distributions, and include corresponding source-file notices
when preparing releases. Do not change earlier versions' dates or notices.

## Scope and separately licensed components

The root license covers HiPerCare-owned application source and documentation
not subject to separate terms. The HiPerCare-specific composition in
`services/ehrfire` and policy extension in
`extensions/hipercare_access_policies` carry the same license texts.
Existing Apache-2.0 EHRFire components still present in this repository
(including `packages/ehrfire-client`), MIT `packages/pydantic-djmodel`, and
third-party licenses, notices and provenance remain unchanged. The
intended-public `extensions/ehrfire_access` scaffold retains its separate
pending license. Components maintained outside this repository are not
covered by the root license.

Independent component publication, dependency compliance, trademark rights
and clinical/production acceptance remain distinct from source licensing.
This license does not certify clinical readiness, authorize handling patient
data, or override applicable regulatory requirements. No automatic publishing
or deployment is enabled by this change.

The copyright holders must have authority to grant these terms for their
respective contributions; verify ownership and contributor permissions before
adopting the license. For the authoritative terms see the license files and
[MariaDB's BUSL guidance](https://mariadb.com/bsl-faq-adopting/).
