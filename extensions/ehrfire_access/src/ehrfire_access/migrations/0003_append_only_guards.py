"""PostgreSQL guards. SQLite diagnostics cannot establish PostgreSQL protection."""

from django.db import migrations

TABLES = (
    "principal",
    "principallink",
    "roleassignment",
    "carerelationship",
    "resourcebinding",
    "accessgrant",
    "accessgrantversion",
    "policyset",
    "legalauthority",
    "breakglasssession",
    "revocation",
    "accessdecisionrecord",
)


def forwards(apps, schema_editor):
    if schema_editor.connection.vendor != "postgresql":
        return
    schema_editor.execute("""
        CREATE FUNCTION ehrfire_access_immutable() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN RAISE EXCEPTION 'Access evidence is append-only'; END; $$;
    """)
    for name in TABLES:
        table = schema_editor.quote_name("ehrfire_access_" + name)
        schema_editor.execute(
            f"CREATE TRIGGER access_immutable BEFORE UPDATE OR DELETE ON {table} "
            "FOR EACH ROW EXECUTE FUNCTION ehrfire_access_immutable()"
        )


def backwards(apps, schema_editor):
    if schema_editor.connection.vendor != "postgresql":
        return
    for name in TABLES:
        table = schema_editor.quote_name("ehrfire_access_" + name)
        schema_editor.execute(f"DROP TRIGGER IF EXISTS access_immutable ON {table}")
    schema_editor.execute("DROP FUNCTION IF EXISTS ehrfire_access_immutable()")


class Migration(migrations.Migration):
    dependencies = [("ehrfire_access", "0002_initial")]
    operations = [migrations.RunPython(forwards, backwards)]
