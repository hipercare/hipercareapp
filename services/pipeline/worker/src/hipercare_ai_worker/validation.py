from .schemas import DraftRecommendation, ValidationReport


def validate_draft(
    draft: DraftRecommendation, *, approved_use_cases: frozenset[str]
) -> ValidationReport:
    failures: list[str] = []
    if draft.use_case not in approved_use_cases:
        failures.append("use_case_not_approved")
    if draft.confidence != "abstain" and not draft.evidence:
        failures.append("evidence_required")
    if draft.confidence == "abstain" and not draft.limitations:
        failures.append("abstention_requires_limitation")
    return ValidationReport(valid=not failures, failures=failures)
