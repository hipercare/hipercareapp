"""PostgreSQL guards. SQLite diagnostics cannot establish PostgreSQL protection."""

from django.db import migrations

TABLES = (
    "definitionversion",
    "pipelinedraft",
    "reviewdecision",
    "proposedclinicalupdate",
    "pipelineevent",
    "invalidationreceipt",
)


def forwards(apps, schema_editor):
    if schema_editor.connection.vendor != "postgresql":
        return
    schema_editor.execute("""
        CREATE FUNCTION pipelines_immutable() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN RAISE EXCEPTION 'Pipeline evidence is append-only'; END; $$;
    """)
    for name in TABLES:
        table = schema_editor.quote_name("pipelines_" + name)
        schema_editor.execute(
            f"CREATE TRIGGER pipeline_immutable BEFORE UPDATE OR DELETE ON {table} "
            "FOR EACH ROW EXECUTE FUNCTION pipelines_immutable()"
        )


def backwards(apps, schema_editor):
    if schema_editor.connection.vendor != "postgresql":
        return
    for name in TABLES:
        table = schema_editor.quote_name("pipelines_" + name)
        schema_editor.execute(f"DROP TRIGGER IF EXISTS pipeline_immutable ON {table}")
    schema_editor.execute("DROP FUNCTION IF EXISTS pipelines_immutable()")


class Migration(migrations.Migration):
    dependencies = [("pipelines", "0001_initial")]
    operations = [migrations.RunPython(forwards, backwards)]
