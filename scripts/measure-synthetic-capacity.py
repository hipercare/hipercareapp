#!/usr/bin/env python3
"""Bounded single-process SQLite/HTTP-guard diagnostics, never a production load test."""

import argparse
import hashlib
import json
import logging
import math
import os
import platform
import statistics
import time
from pathlib import Path
from uuid import uuid4


def summary(samples):
    values = sorted(samples)
    return {
        "samples": len(values),
        "median_ms": round(statistics.median(values), 3),
        "p95_ms": round(values[math.ceil(len(values) * 0.95) - 1], 3),
        "max_ms": round(max(values), 3),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples", type=int, default=20)
    args = parser.parse_args()
    if not 1 <= args.samples <= 100:
        parser.error("samples must be between 1 and 100")
    for key in (
        "HIPERCARE_TEST_DATABASE_URL",
        "EHRFIRE_TEST_DATABASE_URL",
        "HIPERCARE_DATABASE_URL",
        "EHRFIRE_DATABASE_URL",
        "CELERY_BROKER_URL",
        "REDIS_URL",
        "DJANGO_SECRET_KEY",
        "POSTGRES_PASSWORD",
    ):
        if os.getenv(key):
            parser.error("Refusing inherited database/broker/cache configuration")
    os.environ["DJANGO_SETTINGS_MODULE"] = "hipercare_core.settings_test"
    import django
    from django.conf import settings

    if (
        settings.DATABASES["default"]["ENGINE"] != "django.db.backends.sqlite3"
        or settings.DATABASES["default"]["NAME"] != ":memory:"
        or settings.CELERY_BROKER_URL != "memory://"
    ):
        parser.error("Only the explicitly disposable in-memory configuration may be used")
    settings.APP_ENV = "test"
    settings.HIPERCARE_ALLOW_SYNTHETIC_PIPELINES = True
    django.setup()
    logging.getLogger("celery.app.trace").setLevel(logging.WARNING)
    from unittest.mock import patch

    from django.contrib.auth import get_user_model
    from django.core.management import call_command
    from django.http import JsonResponse
    from django.test import RequestFactory
    from ehrfire_security.middleware import SafetyMiddleware
    from hipercare.organizations.models import Membership, Organization
    from hipercare.pipelines.services import create_run, review_run
    from hipercare.pipelines.tasks import run_synthetic_pipeline

    call_command("migrate", verbosity=0, interactive=False)
    user = get_user_model().objects.create_user(username="synthetic-capacity")
    organization = Organization.objects.create(slug="synthetic-capacity", name="Synthetic capacity")
    Membership.objects.create(user=user, organization=organization, role="physician")
    lifecycle, guard = [], []
    for _ in range(args.samples):
        start = time.perf_counter_ns()
        with patch("hipercare.jobs.services._publish_async_job"):
            run, _ = create_run(user=user, organization_id=organization.pk, idempotency_key=uuid4())
        run_synthetic_pipeline.apply(
            kwargs={
                "job_id": str(run.job_id),
                "tenant_id": str(organization.pk),
                "correlation_id": str(run.job.correlation_id),
            },
            task_id=str(run.job.dispatch_id),
        ).get()
        run.refresh_from_db()
        review_run(
            user=user,
            run_id=run.pk,
            expected_revision=run.revision,
            idempotency_key=uuid4(),
            action="reject",
            statement="demo_rejected",
        )
        lifecycle.append((time.perf_counter_ns() - start) / 1_000_000)
        request = RequestFactory().post(
            "/synthetic-probe/", b"x" * 2048, content_type="application/json"
        )
        middleware = SafetyMiddleware(lambda r: JsonResponse({"bytes": len(r.body)}))
        start = time.perf_counter_ns()
        response = middleware(request)
        if response.status_code != 200:
            raise RuntimeError("synthetic_guard_failed")
        guard.append((time.perf_counter_ns() - start) / 1_000_000)
    print(
        json.dumps(
            {
                "schema_version": "1.0.0",
                "classification": "synthetic-diagnostic",
                "runtime": {"python": platform.python_version(), "django": django.get_version()},
                "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                "database": "sqlite-memory",
                "broker": "mocked-eager",
                "concurrency": 1,
                "synthetic_run_review": summary(lifecycle),
                "bounded_http_guard": summary(guard),
                "clinical_search_snapshot_load_tested": False,
                "production_slo_approved": False,
            },
            sort_keys=True,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
