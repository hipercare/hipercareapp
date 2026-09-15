from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("ai_assistance", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="airecommendation",
            name="execution_runtime",
            field=models.CharField(default="disabled", max_length=80),
        ),
        migrations.AddField(
            model_name="airecommendation",
            name="execution_runtime_version",
            field=models.CharField(blank=True, max_length=80),
        ),
        migrations.AddField(
            model_name="airecommendation",
            name="pipeline_stage",
            field=models.CharField(blank=True, max_length=40),
        ),
        migrations.AddField(
            model_name="airecommendation",
            name="pipeline_version",
            field=models.CharField(blank=True, max_length=80),
        ),
        migrations.AddField(
            model_name="airecommendation",
            name="skill_versions",
            field=models.JSONField(blank=True, default=list),
        ),
    ]
