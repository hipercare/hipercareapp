#!/usr/bin/env python3
"""Validate rendered Compose boundaries without contacting a Docker daemon."""

import json
import os
import shutil
import subprocess
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]


def validate(config):
    services = config["services"]
    ehr = services["ehrfire-api"]
    pipeline = services["pipeline-api"]
    worker = services["pipeline-worker"]
    chart = urlparse(ehr["environment"]["EHRFIRE_DATABASE_URL"])
    product = pipeline["environment"]
    assert chart.hostname == "ehrfire-postgres"
    assert chart.username != product["POSTGRES_USER"]
    assert chart.path.lstrip("/") != product["POSTGRES_DB"]
    assert chart.password != product["POSTGRES_PASSWORD"]
    assert "HIPERCARE_DATABASE_URL" not in ehr["environment"]
    assert "EHRFIRE_DATABASE_URL" not in product
    assert ehr["environment"]["DJANGO_SECRET_KEY"] != product["DJANGO_SECRET_KEY"]
    assert set(worker["networks"]) == {"broker"}
    assert not set(ehr["networks"]) & set(services["postgres"]["networks"])
    assert not set(pipeline["networks"]) & set(services["ehrfire-postgres"]["networks"])
    assert (
        urlparse(worker["environment"]["CELERY_BROKER_URL"]).username
        != urlparse(product["CELERY_BROKER_URL"]).username
    )
    assert (
        urlparse(worker["environment"]["CELERY_BROKER_URL"]).path
        != urlparse(product["CELERY_BROKER_URL"]).path
    )
    for name in (
        "ehrfire-api",
        "pipeline-api",
        "ehrfire-postgres",
        "postgres",
        "rabbitmq",
        "celery-worker",
        "pipeline-worker",
    ):
        assert not services[name].get("ports"), name
    for name in ("backend", "data", "ehrfire-data", "broker"):
        assert config["networks"][name]["internal"] is True
    for name in ("ehrfire-api", "pipeline-api", "celery-worker", "pipeline-worker"):
        assert "migrate" not in " ".join(services[name].get("command", []))
    for name in ("n8n", "n8n-worker", "identity", "flower", "celery-beat"):
        assert services[name].get("profiles"), name


def main():
    env = {
        key: value for key, value in os.environ.items() if key in {"PATH", "HOME", "DOCKER_CONFIG"}
    }
    for profile in ("development", "test", "ci", "staging", "production"):
        # Synthetic secrets only; all five overlays are rendered without exposing config output.
        result = subprocess.run(  # noqa: S603 - fixed commands, no shell or user-supplied targets
            [
                shutil.which("docker") or "/usr/bin/docker",
                "compose",
                "--profile",
                "*",
                "--env-file",
                "env/test.env.example",
                "-f",
                "infra/compose/base.yaml",
                "-f",
                f"infra/compose/{profile}.yaml",
                "config",
                "--format",
                "json",
            ],
            check=True,
            capture_output=True,
            text=True,
            cwd=ROOT,
            env=env,
        )
        validate(json.loads(result.stdout))
    print("All five rendered Compose overlays enforce the two-backend isolation contract.")


if __name__ == "__main__":
    main()
