import asyncio
from uuid import uuid4

import httpx
import pytest
from hipercare_ai.hiperhealth_runtime import HiperHealthExecutionError, HiperHealthExecutor
from hipercare_ai.main import app


def draft() -> dict[str, object]:
    return {
        "schema_version": "1.0.0",
        "recommendation_id": str(uuid4()),
        "use_case": "chart_summary",
        "summary": "Synthetic summary for contract testing only.",
        "evidence": [{"document_id": str(uuid4()), "locator": "synthetic-section-1"}],
        "limitations": ["Synthetic input"],
        "missing_data": [],
        "confidence": "low",
    }


def stage_envelope() -> dict[str, object]:
    job_id = uuid4()
    return {
        "schema_version": "2.0.0",
        "job_id": str(job_id),
        "tenant_id": str(uuid4()),
        "correlation_id": str(uuid4()),
        "stage": "screening",
        "pipeline_version": "foundation-1",
        "idempotency_key": "synthetic-idempotency-key",
    }


async def request(method: str, path: str, **kwargs: object) -> httpx.Response:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        return await client.request(method, path, **kwargs)


def test_health_is_public_and_minimal() -> None:
    response = asyncio.run(request("GET", "/health"))
    assert response.status_code == 200
    assert response.json() == {"service": "ai-service", "status": "ok", "version": "v1"}


def test_validation_requires_service_identity() -> None:
    response = asyncio.run(request("POST", "/internal/v1/recommendations/validate", json=draft()))
    assert response.status_code == 401


def test_unapproved_use_case_fails_closed() -> None:
    response = asyncio.run(
        request(
            "POST",
            "/internal/v1/recommendations/validate",
            json=draft(),
            headers={"Authorization": "Bearer local-ai-service-token-change-me"},
        )
    )
    assert response.status_code == 200
    assert response.json()["valid"] is False
    assert response.json()["failures"] == ["use_case_not_approved"]


def test_hiperhealth_runtime_is_private_and_reports_the_pin() -> None:
    unauthorized = asyncio.run(request("GET", "/internal/v1/hiperhealth/runtime"))
    assert unauthorized.status_code == 401

    response = asyncio.run(
        request(
            "GET",
            "/internal/v1/hiperhealth/runtime",
            headers={"Authorization": "Bearer local-ai-service-token-change-me"},
        )
    )
    assert response.status_code == 200
    assert response.json()["expected_version"] == "0.7.0"
    assert response.json()["execution_enabled"] is False
    assert response.json()["supported_stages"] == [
        "screening",
        "intake",
        "diagnosis",
        "exam",
        "treatment",
        "prescription",
    ]


def test_hiperhealth_stage_envelope_fails_closed_while_disabled() -> None:
    response = asyncio.run(
        request(
            "POST",
            "/internal/v1/hiperhealth/stages/validate-envelope",
            json=stage_envelope(),
            headers={"Authorization": "Bearer local-ai-service-token-change-me"},
        )
    )
    assert response.status_code == 200
    assert response.json()["valid"] is False
    assert "execution_disabled" in response.json()["failures"]
    assert "stage_not_approved" in response.json()["failures"]
    assert "pipeline_version_not_approved" in response.json()["failures"]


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
    assert output["patient"] == {"synthetic": True}

    with pytest.raises(HiperHealthExecutionError, match="Unsupported"):
        executor.execute(
            stage="unapproved",
            patient_snapshot={},
            language="en",
            session_id="synthetic-session",
        )
