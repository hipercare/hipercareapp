from rest_framework import serializers

from hipercare.capabilities.models import Capability, CareSettingProfile, DeploymentMode
from hipercare.organizations.models import Membership


class HealthResponseSerializer(serializers.Serializer):
    service = serializers.CharField()
    status = serializers.ChoiceField(choices=["ok"])
    version = serializers.CharField()


class MembershipContextSerializer(serializers.Serializer):
    organization_id = serializers.UUIDField()
    organization_name = serializers.CharField()
    role = serializers.ChoiceField(choices=Membership.Role.choices)
    deployment_configured = serializers.BooleanField()
    deployment_mode = serializers.ChoiceField(choices=DeploymentMode.choices, allow_null=True)
    care_setting_profile = serializers.ChoiceField(
        choices=CareSettingProfile.choices, allow_null=True
    )
    repository_key = serializers.CharField(allow_null=True)
    jurisdiction_code = serializers.CharField(allow_null=True)
    country_pack_version = serializers.CharField(allow_null=True)
    configuration_version = serializers.IntegerField(allow_null=True)
    capabilities = serializers.ListField(child=serializers.ChoiceField(choices=Capability.choices))


class CurrentUserResponseSerializer(serializers.Serializer):
    id = serializers.CharField()
    email = serializers.EmailField()
    memberships = MembershipContextSerializer(many=True)
