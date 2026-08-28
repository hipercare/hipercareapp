from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("capabilities", "0001_initial"),
        ("organizations", "0002_facility_department_carelocation_and_more"),
    ]

    operations = [
        migrations.AddConstraint(
            model_name="deploymentconfiguration",
            constraint=models.CheckConstraint(
                condition=models.Q(("config_version__gte", 1)),
                name="deployment_config_version_positive",
            ),
        ),
        migrations.AddConstraint(
            model_name="deploymentconfiguration",
            constraint=models.CheckConstraint(
                condition=models.Q(
                    ("is_active", True), ("profile", "hospital_native"), _negated=True
                ),
                name="hospital_native_activation_disabled",
            ),
        ),
        migrations.AddConstraint(
            model_name="deploymentconfiguration",
            constraint=models.CheckConstraint(
                condition=models.Q(
                    models.Q(("mode", "native"), ("repository_key", "native")),
                    models.Q(
                        ("mode", "connected"), models.Q(("repository_key", "native"), _negated=True)
                    ),
                    _connector="OR",
                ),
                name="deployment_repository_matches_mode",
            ),
        ),
    ]
