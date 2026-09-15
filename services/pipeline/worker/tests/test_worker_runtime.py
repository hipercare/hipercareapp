from uuid import uuid4

import pytest
from hipercare_ai_worker.celery_app import app
from hipercare_ai_worker.runtime import HiperHealthExecutionError, HiperHealthExecutor
from hipercare_ai_worker.schemas import DraftRecommendation, HiperHealthStageRequest
from hipercare_ai_worker.settings import Settings
from hipercare_ai_worker.validation import validate_draft


def test_unapproved_draft_fails_closed_without_http() -> None:
    draft = DraftRecommendation(
        schema_version="1.0.0",
        recommendation_id=uuid4(),
        use_case="chart_summary",
        summary="Synthetic summary for contract testing only.",
        evidence=[{"document_id": uuid4(), "locator": "synthetic-section-1"}],
        limitations=["Synthetic input"],
        missing_data=[],
        confidence="low",
    )
    report = validate_draft(draft, approved_use_cases=frozenset())
    assert report.valid is False
    assert report.failures == ["use_case_not_approved"]


def test_execution_settings_fail_closed() -> None:
    with pytest.raises(ValueError, match="approved stages"):
        Settings(hiperhealth_execution_enabled=True)


def test_stage_envelope_is_identifier_only() -> None:
    fields = set(HiperHealthStageRequest.model_fields)
    assert fields == {
        "schema_version",
        "job_id",
        "tenant_id",
        "correlation_id",
        "stage",
        "pipeline_version",
        "idempotency_key",
    }


def test_worker_has_no_registered_clinical_task_or_result_backend() -> None:
    assert app.conf.result_backend is None
    assert app.conf.task_ignore_result is True
    assert app.conf.task_create_missing_queues is False
    assert not any(name.startswith("hipercare.") for name in app.tasks)


def test_hiperhealth_executor_wraps_the_pinned_pipeline_api() -> None:
    class FakeContext:
        def __init__(self, **values: object) -> None:
            self.values = values

        def model_dump(self, *, mode: str) -> dict[str, object]:
            return {"mode": mode, **self.values}

    class FakeRunner:
        def run(self, stage: str, context: FakeContext) -> FakeContext:
            context.values["stage"] = stage
            return context

    executor = HiperHealthExecutor(
        runner_factory=FakeRunner,
        context_type=FakeContext,
        stage_type=lambda value: value,
    )
    output = executor.execute(
        stage="screening",
        patient_snapshot={"synthetic": True},
        language="en",
        session_id="synthetic-session",
    )
    assert output["stage"] == "screening"

    with pytest.raises(HiperHealthExecutionError, match="Unsupported"):
        executor.execute(
            stage="unapproved",
            patient_snapshot={},
            language="en",
            session_id="synthetic-session",
        )
