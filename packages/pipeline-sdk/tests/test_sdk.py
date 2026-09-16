import pytest
from pipeline_sdk import (
    SYNTHETIC_DEFINITION,
    SYNTHETIC_INPUT,
    digest,
    resolve_definition,
    review_statement,
    synthetic_draft,
    validate_draft,
)


def test_exact_definition_and_no_model_capabilities():
    definition = SYNTHETIC_DEFINITION
    assert (
        resolve_definition(definition.key, definition.version, definition.content_hash)
        == definition
    )
    assert not definition.safety.model_execution
    assert not definition.safety.chart_mutation
    assert definition.safety.requires_review
    for args in [
        ("other", definition.version, definition.content_hash),
        (definition.key, "latest", definition.content_hash),
        (definition.key, definition.version, "0" * 64),
    ]:
        with pytest.raises(ValueError):
            resolve_definition(*args)


def test_fixed_strict_draft_does_not_accept_content_or_reasoning():
    draft = synthetic_draft(digest(SYNTHETIC_INPUT))
    validate_draft(draft)
    for changed in [
        {**draft, "reasoning": "not allowed"},
        {**draft, "statement": "free text"},
        {**draft, "status": "accepted"},
        {**draft, "model_version": "enabled"},
    ]:
        with pytest.raises(ValueError):
            validate_draft(changed)
    with pytest.raises(ValueError):
        synthetic_draft("0" * 64)


def test_review_edits_are_coded_not_free_text():
    assert review_statement("edit", "demo_checked") == "demo_checked"
    with pytest.raises(ValueError):
        review_statement("edit", "patient information")
