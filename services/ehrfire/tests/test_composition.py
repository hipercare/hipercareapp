"""Separate-process settings/migration graphs, not cross-service ORM imports."""

import os
import subprocess
import sys


def test_private_composition_owns_only_ehrfire_apps():
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in {"HIPERCARE_DATABASE_URL", "EHRFIRE_AUTHORIZATION_BACKEND"}
    }
    env.update(
        DJANGO_SETTINGS_MODULE="hipercare_ehrfire.settings",
        EHRFIRE_ENV="test",
        EHRFIRE_DATABASE_URL="sqlite:///:memory:",
    )
    code = """import django
from django.apps import apps
from django.db import connection
from django.db.migrations.loader import MigrationLoader

django.setup()
labels = set(apps.app_configs)
expected = {"emrfire_tenancy", "emrfire_fhir_store", "ehrfire_access", "hipercare_access_policies"}
assert expected <= labels
names = [app.name for app in apps.get_app_configs()]
assert not any(name.startswith("hipercare.") for name in names)
loader = MigrationLoader(connection)
assert ("emrfire_fhir_store", "0001_initial") in loader.graph.nodes
from ehrfire_core.authorization.enforcement import load_backend
assert type(load_backend()).__module__ == "ehrfire_access.backend"
"""
    result = subprocess.run(  # noqa: S603 - fixed commands, no shell or user-supplied targets
        [sys.executable, "-c", code], env=env, capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr


def test_private_composition_rejects_pipeline_credentials():
    env = dict(
        os.environ,
        DJANGO_SETTINGS_MODULE="hipercare_ehrfire.settings",
        EHRFIRE_ENV="test",
        EHRFIRE_DATABASE_URL="sqlite:///:memory:",
        HIPERCARE_DATABASE_URL="sqlite:///:memory:",
    )
    result = subprocess.run(
        [sys.executable, "-c", "import django; django.setup()"],
        env=env,
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0
    assert "Pipeline database credentials must not be supplied" in result.stderr
