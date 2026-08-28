from rest_framework import serializers

from .models import AsyncJob


class DocumentProcessingJobRequestSerializer(serializers.Serializer):
    organization_id = serializers.UUIDField()
    idempotency_key = serializers.RegexField(
        regex=r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,199}$",
        max_length=200,
    )
    input_reference = serializers.RegexField(
        regex=r"^urn:hipercare:synthetic-document:[A-Za-z0-9][A-Za-z0-9._:-]{0,239}$",
        max_length=300,
    )


class AsyncJobResponseSerializer(serializers.ModelSerializer):
    status_url = serializers.SerializerMethodField()

    class Meta:
        model = AsyncJob
        fields = (
            "id",
            "job_type",
            "state",
            "progress",
            "correlation_id",
            "attempt_count",
            "manual_retry_count",
            "error_classification",
            "error_code",
            "output_reference",
            "review_state",
            "created_at",
            "updated_at",
            "started_at",
            "finished_at",
            "status_url",
        )
        read_only_fields = fields

    def get_status_url(self, obj: AsyncJob) -> str:
        return f"/api/v1/jobs/{obj.id}/"
