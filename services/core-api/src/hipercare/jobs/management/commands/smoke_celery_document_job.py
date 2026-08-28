from __future__ import annotations

import time
from uuid import uuid4

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from hipercare.capabilities.models import (
    Capability,
    CareSettingProfile,
    DeploymentConfiguration,
    DeploymentMode,
)
from hipercare.jobs.models import AsyncJob
from hipercare.jobs.services import create_document_processing_job
from hipercare.organizations.models import Membership, Organization


class Command(BaseCommand):
    help = "Run a synthetic document job through the configured Celery broker and worker"

    def add_arguments(self, parser: object) -> None:
        parser.add_argument("--timeout", type=int, default=30)

    def handle(self, *args: object, **options: object) -> None:
        organization, _ = Organization.objects.get_or_create(
            slug="celery-smoke-clinic",
            defaults={"name": "Synthetic Celery Smoke Clinic"},
        )
        user_model = get_user_model()
        user, _ = user_model.objects.get_or_create(
            username="celery-smoke-clinician",
            defaults={"email": "celery-smoke@example.invalid"},
        )
        Membership.objects.get_or_create(
            organization=organization,
            user=user,
            role=Membership.Role.PHYSICIAN,
            defaults={"is_active": True},
        )
        DeploymentConfiguration.objects.update_or_create(
            organization=organization,
            defaults={
                "mode": DeploymentMode.NATIVE,
                "profile": CareSettingProfile.CLINIC,
                "repository_key": "native",
                "jurisdiction_code": "us",
                "country_pack_version": "foundation-1",
                "enabled_capabilities": [
                    Capability.CLINICAL_DOCUMENTS,
                    Capability.AI_EXTRACTION,
                ],
                "is_active": True,
            },
        )
        token = uuid4()
        job, _ = create_document_processing_job(
            user=user,
            organization=organization,
            idempotency_key=f"celery-smoke-{token}",
            input_reference=f"urn:hipercare:synthetic-document:{token}",
        )

        deadline = time.monotonic() + int(options["timeout"])
        while time.monotonic() < deadline:
            job.refresh_from_db()
            if job.state == AsyncJob.State.NEEDS_REVIEW:
                self.stdout.write(self.style.SUCCESS(f"Synthetic job completed: {job.id}"))
                return
            if job.state in {AsyncJob.State.FAILED, AsyncJob.State.CANCELLED}:
                raise CommandError(
                    f"Synthetic job reached {job.state} ({job.error_code or 'no_error_code'})"
                )
            time.sleep(0.25)
        job.refresh_from_db()
        raise CommandError(
            "Synthetic job did not complete before timeout: "
            f"{job.id} (state={job.state}, progress={job.progress}, "
            f"attempts={job.attempt_count})"
        )
