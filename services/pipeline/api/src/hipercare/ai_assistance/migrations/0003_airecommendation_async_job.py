import django.db.models.deletion
from django.db import migrations, models


def require_empty_foundation_recommendations(apps, schema_editor):
    recommendation = apps.get_model("ai_assistance", "AIRecommendation")
    if recommendation.objects.exists():
        raise RuntimeError(
            "AI recommendation rows require an approved WorkflowJob-to-AsyncJob data migration"
        )


class Migration(migrations.Migration):
    dependencies = [
        ("ai_assistance", "0002_airecommendation_execution_runtime_and_more"),
        ("jobs", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(
            require_empty_foundation_recommendations,
            reverse_code=migrations.RunPython.noop,
        ),
        migrations.AlterField(
            model_name="airecommendation",
            name="job",
            field=models.OneToOneField(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="recommendation",
                to="jobs.asyncjob",
            ),
        ),
    ]
