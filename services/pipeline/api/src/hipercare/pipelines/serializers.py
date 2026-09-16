from rest_framework import serializers


class StrictRequest(serializers.Serializer):
    def to_internal_value(self, data):
        if not isinstance(data, dict) or set(data) - set(self.fields):
            raise serializers.ValidationError("Unsupported request properties")
        return super().to_internal_value(data)


class SyntheticRunRequestSerializer(StrictRequest):
    organization_id = serializers.UUIDField()
    idempotency_key = serializers.UUIDField()


class SyntheticReviewRequestSerializer(StrictRequest):
    idempotency_key = serializers.UUIDField()
    expected_revision = serializers.IntegerField(min_value=1)
    action = serializers.ChoiceField(choices=["accept", "edit", "reject"])
    statement = serializers.ChoiceField(choices=["demo_unchecked", "demo_checked", "demo_rejected"])


class SyntheticDraftResponseSerializer(serializers.Serializer):
    schema_version = serializers.CharField()
    status = serializers.ChoiceField(choices=["needs_review"])
    classification = serializers.ChoiceField(choices=["synthetic-only"])
    statement = serializers.ChoiceField(choices=["demo_unchecked"])
    input_hash = serializers.CharField()
    pipeline_version = serializers.CharField()
    plugin_version = serializers.CharField()
    policy_version = serializers.CharField()
    validator_version = serializers.CharField()
    model_version = serializers.CharField(allow_null=True)
    prompt_version = serializers.CharField(allow_null=True)
    evidence_references = serializers.ListField(child=serializers.CharField())


class SyntheticRunResponseSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    job_id = serializers.UUIDField()
    revision = serializers.IntegerField()
    state = serializers.ChoiceField(
        choices=["queued", "running", "needs_review", "succeeded", "failed", "cancelled"]
    )
    review_state = serializers.ChoiceField(
        choices=["not_required", "pending", "accepted", "rejected"]
    )
    classification = serializers.ChoiceField(choices=["synthetic-only"])
    clinical_promotion_enabled = serializers.BooleanField()
    model_execution_enabled = serializers.BooleanField()
    draft = SyntheticDraftResponseSerializer(allow_null=True)
    review_action = serializers.ChoiceField(choices=["accept", "edit", "reject"], allow_null=True)
    reviewed_statement = serializers.ChoiceField(
        choices=["demo_unchecked", "demo_checked", "demo_rejected"], allow_null=True
    )
    proposal_status = serializers.ChoiceField(choices=["blocked"], allow_null=True)
    error_code = serializers.CharField(allow_blank=True)
