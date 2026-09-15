from django.db import migrations, models
from django.db.models import F, Q


def deactivate_unversioned_configurations(apps, schema_editor):
    deployment_configuration = apps.get_model("capabilities", "DeploymentConfiguration")
    deployment_configuration.objects.filter(is_active=True).update(
        is_active=False,
        config_version=F("config_version") + 1,
    )


class Migration(migrations.Migration):
    dependencies = [
        (
            "capabilities",
            "0002_deploymentconfiguration_deployment_config_version_positive_and_more",
        ),
    ]

    operations = [
        migrations.AddField(
            model_name="deploymentconfiguration",
            name="jurisdiction_code",
            field=models.CharField(blank=True, max_length=2),
        ),
        migrations.AddField(
            model_name="deploymentconfiguration",
            name="country_pack_version",
            field=models.CharField(blank=True, max_length=40),
        ),
        migrations.RunPython(
            deactivate_unversioned_configurations,
            reverse_code=migrations.RunPython.noop,
        ),
        migrations.AddConstraint(
            model_name="deploymentconfiguration",
            constraint=models.CheckConstraint(
                condition=Q(is_active=False)
                | (Q(jurisdiction_code__in=["bo", "us"]) & ~Q(country_pack_version="")),
                name="active_deployment_has_country_pack",
            ),
        ),
    ]
