from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("integrations", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="workflowjob",
            name="input_snapshot_hash",
            field=models.CharField(blank=True, max_length=64),
        ),
        migrations.AddField(
            model_name="workflowjob",
            name="pipeline_version",
            field=models.CharField(blank=True, max_length=80),
        ),
        migrations.AddField(
            model_name="workflowjob",
            name="requested_stage",
            field=models.CharField(blank=True, max_length=40),
        ),
    ]
