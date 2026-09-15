# Intended use: adult dyspepsia documentation pilot

Status: **withdrawn as the active pilot direction by ADR 0010**. This document
is retained only as a candidate safety specification. Product and clinical
owners must explicitly select or replace it before implementation; it grants
no activation approval.

This is an engineering safety specification, not clinical guidance. A named,
qualified clinical safety owner must approve the workflow content, exclusions,
evaluation protocol, and residual risk before any clinical pilot.

## Intended-use statement

HiPerCare assists licensed clinicians during adult outpatient encounters for
dyspepsia or suspected gastritis by collecting structured history, presenting
a clinician-authored alarm-feature checklist, identifying missing information,
and producing a source-linked draft encounter note. It does not establish a
diagnosis, perform emergency triage, prescribe, determine treatment, or replace
professional judgment.

## Intended users and setting

- Licensed physicians and other clinicians authorized by the deploying clinic
  to conduct the encounter and sign its record.
- Adult outpatient encounters in a participating clinic in Bolivia or the
  United States.
- EMRFire as the native clinical system of record if this candidate
  is selected under a new pilot decision.
- A limited, monitored pilot with an identified support and clinical safety
  escalation path.

The output is not intended for independent patient interpretation or use by
unlicensed staff to diagnose, triage, prescribe, or determine care.

## Inputs

- Clinician-entered or clinician-confirmed structured encounter information.
- The minimum relevant, authorized, source-linked data obtained from the
  approved native R5 repository.
- A versioned clinician-authored checklist. The checklist and its required
  fields are deterministic product content, not model-generated triage.
- An immutable, minimum-necessary input manifest for any approved draft stage.

## Outputs

- Visible missing-information indicators.
- A source-linked draft encounter note conforming to a versioned schema.
- Abstention or validation failure when the input, evidence, runtime, pipeline,
  or output does not satisfy the approved contract.
- Provenance sufficient to identify input hashes and sources, pipeline,
  HiperHealth/runtime, prompt/model when applicable, validators, and clinician
  review outcome.

Every output is a draft. Only the responsible clinician may accept, edit, or
reject it. Acceptance is an explicit recorded action; a draft cannot silently
become part of the authoritative record.

## Excluded uses and exit conditions

- Pediatric or pregnancy-related encounters.
- Emergency, unstable, or otherwise time-critical presentations.
- Cases where the clinician identifies an alarm feature or determines that the
  bounded pilot workflow is inappropriate.
- Autonomous diagnosis, risk scoring, triage, referral, testing, treatment,
  medication, prescription, or disposition decisions.
- Direct-to-patient diagnosis or treatment guidance.
- Unsupervised chart write-back, batch population decisions, model training on
  pilot data, or use outside an approved clinic and jurisdiction.

When an exclusion or exit condition applies, HiPerCare stops the AI-assisted
pilot path, preserves the minimum required audit event without clinical content
in routine logs, and directs the professional to the clinic's existing
workflow. HiPerCare must not invent the escalation workflow.

## Human-factors and presentation constraints

- Display draft status and source links at the point of review, not only in a
  separate audit screen.
- Make accept, edit, reject, and report-problem actions distinct and auditable.
- Do not use urgency, confidence, color, default selections, or ordering that
  implies an unvalidated diagnosis or recommendation.
- Do not hide missing, conflicting, stale, or unavailable source data.
- Present only capabilities permitted for the organization, deployment
  profile, role, purpose, and current repository conformance.
- Web and mobile must apply the same clinical contract and authorization
  policy. Initial mobile delivery must not persist clinical data for offline
  use.

## Evidence required before activation

1. A named clinical safety owner approves the checklist, note schema,
   exclusions, source display, and workflow wording for each country pack.
2. Legal/privacy reviewers approve the data map, retention, consent/purpose,
   hosting, incident response, vendor agreements, and country-specific
   requirements.
3. The native R5 repository passes package/profile conformance,
   authorization, source attribution, version-conflict, retry, duplicate, and
   reconciliation tests using synthetic data.
4. The deterministic and any model-backed stages pass a preregistered offline
   evaluation with clinician-authored acceptance thresholds. Evaluation must
   measure unsupported additions, material omissions, source-attribution
   errors, validation/abstention behavior, and clinician edits/rejections.
5. Prompt/document injection, data-exfiltration, cross-tenant, stale-data,
   provider-failure, replay, and kill-switch tests pass.
6. A human-factors review confirms that representative clinicians recognize
   draft status, exclusions, missing data, and the authoritative-record step on
   both web and mobile.
7. The deployment begins in shadow mode, advances only through an approved
   limited cohort, and has named monitoring and incident owners.

Numeric acceptance thresholds, sample sizes, and residual-risk approval are
deliberately absent until the clinical safety owner and evaluation lead sign an
evaluation protocol. They must not be selected merely to fit observed results.

## Stop and rollback criteria

Disable the clinical capability and queued stage immediately on suspected
cross-tenant access, unauthorized disclosure, unsafe unsupported content,
missing provenance, unreviewed write-back, repository reconciliation failure,
material exclusion-handling failure, or loss of the approved provider/hosting
or orchestration terms. Preserve a minimal incident audit trail, follow the
incident runbook, and require documented re-approval before reactivation.
