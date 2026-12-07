#!/usr/bin/env python3
"""Own a fresh synthetic Compose project; never clean up an operator's project."""

from __future__ import annotations

import argparse
import json
import os
import re
import secrets
import shutil
import signal
import subprocess
from contextlib import suppress
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = re.compile(r"hipercare-disposable-[0-9a-f]{24}\Z")


def validate_config(config: dict, project: str) -> None:
    if not PROJECT.fullmatch(project) or config.get("name") != project:
        raise ValueError("Only a generated disposable project may be operated")
    for volume in config.get("volumes", {}).values():
        if volume.get("external") or not volume.get("name", "").startswith(project + "_"):
            raise ValueError("Retained/external volumes are forbidden in disposable tests")
    for service in config.get("services", {}).values():
        if service.get("build") and not service.get("image", "").startswith(project + "-"):
            raise ValueError("Disposable builds must not overwrite operator image tags")
        if service.get("container_name"):
            raise ValueError("Fixed container names are forbidden")
        for mount in service.get("volumes", []):
            if mount.get("type") == "bind" and not mount.get("read_only", False):
                raise ValueError("Writable host bind mounts are forbidden")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["integration", "restore", "e2e"])
    parser.add_argument(
        "--disposable",
        action="store_true",
        required=True,
        help="Create and remove only this run's new synthetic test volumes",
    )
    args = parser.parse_args()
    project = "hipercare-disposable-" + secrets.token_hex(12)
    # Never inherit application/database/provider variables from the operator's shell.
    allowed = {
        "PATH",
        "HOME",
        "DOCKER_HOST",
        "DOCKER_CONTEXT",
        "DOCKER_CONFIG",
        "DOCKER_TLS_VERIFY",
        "DOCKER_CERT_PATH",
    }
    env = {k: v for k, v in os.environ.items() if k in allowed}
    env.update(
        {
            "HIPERCARE_WEB_IMAGE": f"{project}-web:synthetic",
            "HIPERCARE_PIPELINE_API_IMAGE": f"{project}-pipeline-api:synthetic",
            "HIPERCARE_PIPELINE_WORKER_IMAGE": f"{project}-pipeline-worker:synthetic",
            "HIPERCARE_EHRFIRE_IMAGE": f"{project}-ehrfire-api:synthetic",
        }
    )
    # No shell or operator env file is accepted; use source-controlled synthetic config.
    command = [
        "docker",
        "compose",
        "--project-name",
        project,
        "--env-file",
        "env/test.env.example",
        "-f",
        "infra/compose/base.yaml",
        "-f",
        "infra/compose/ci.yaml",
    ]

    def run(arguments, *, capture=False, input_data=None):
        return subprocess.run(  # noqa: S603 - fixed commands, no shell or user-supplied targets
            [*command, *arguments],
            cwd=ROOT,
            env=env,
            check=True,
            text=True,
            capture_output=capture,
            input=input_data,
        )

    config = json.loads(run(["config", "--format", "json"], capture=True).stdout)
    validate_config(config, project)
    # Refuse even an astronomically unlikely project collision, before creating anything.
    for kind in ("volume", "container", "network"):
        result = subprocess.run(  # noqa: S603 - generated project, fixed argv
            [
                shutil.which("docker") or "/usr/bin/docker",
                kind,
                "ls",
                *(["--all"] if kind == "container" else []),
                "--filter",
                f"label=com.docker.compose.project={project}",
                "--quiet",
            ],
            check=True,
            text=True,
            capture_output=True,
            env=env,
        )
        if result.stdout.strip():
            raise RuntimeError("Disposable project already owns Docker resources; refusing reuse")

    def stop(signum, frame):
        raise SystemExit(128 + signum)

    signal.signal(signal.SIGTERM, stop)
    print(f"Synthetic disposable project: {project}", flush=True)
    try:
        if args.mode == "restore":
            run(["up", "-d", "--wait", "postgres", "ehrfire-postgres"])
            for service in ("postgres", "ehrfire-postgres"):
                values = config["services"][service]["environment"]
                user, database = values["POSTGRES_USER"], values["APP_DB_NAME"]
                run(
                    [
                        "exec",
                        "-T",
                        service,
                        "psql",
                        "-U",
                        user,
                        "-d",
                        database,
                        "-v",
                        "ON_ERROR_STOP=1",
                        "-c",
                        "CREATE TABLE restore_probe (value text NOT NULL); "
                        "INSERT INTO restore_probe VALUES ('synthetic-only');",
                    ]
                )
                backup = run(
                    ["exec", "-T", service, "pg_dump", "-U", user, "-d", database], capture=True
                ).stdout
                restored = database + "_restore_drill"
                run(["exec", "-T", service, "createdb", "-U", user, restored])
                run(
                    [
                        "exec",
                        "-T",
                        service,
                        "psql",
                        "-U",
                        user,
                        "-d",
                        restored,
                        "-v",
                        "ON_ERROR_STOP=1",
                    ],
                    input_data=backup,
                )
                value = run(
                    [
                        "exec",
                        "-T",
                        service,
                        "psql",
                        "-U",
                        user,
                        "-d",
                        restored,
                        "-Atc",
                        "SELECT value FROM restore_probe",
                    ],
                    capture=True,
                ).stdout.strip()
                if value != "synthetic-only":
                    raise RuntimeError("Synthetic restore mismatch")
        else:
            run(["build", "pipeline-api", "ehrfire-api", "pipeline-worker", "web"])
            run(
                [
                    "up",
                    "-d",
                    "--wait",
                    "postgres",
                    "ehrfire-postgres",
                    "rabbitmq",
                    "redis",
                    "object-storage",
                ]
            )
            run(["run", "--rm", "object-storage-init"])
            for service in ("pipeline-api", "ehrfire-api"):
                run(["run", "--rm", service, "python", "manage.py", "migrate", "--noinput"])
                run(["run", "--rm", service, "python", "manage.py", "check"])
            run(
                [
                    "up",
                    "-d",
                    "--wait",
                    "--wait-timeout",
                    "120",
                    "pipeline-api",
                    "ehrfire-api",
                    "celery-worker",
                    "pipeline-worker",
                    "web",
                    "edge",
                ]
            )
            run(
                [
                    "run",
                    "--rm",
                    "pipeline-api",
                    "python",
                    "manage.py",
                    "smoke_celery_document_job",
                    "--timeout",
                    "60",
                ]
            )
            # The check runs within the private test network, without host-published ports.
            run(
                [
                    "exec",
                    "-T",
                    "pipeline-api",
                    "python",
                    "-c",
                    "import urllib.request; "
                    "[urllib.request.urlopen('http://edge'+p, timeout=10) for p in "
                    "['/api/v1/health/','/api/v1/ready/','/ehrfire/healthz','/ehrfire/readyz','/fhir/R5/metadata']]",
                ]
            )
            # Both application users must lack superuser/create-role/create-db privileges.
            for service in ("pipeline-api", "ehrfire-api"):
                run(
                    [
                        "exec",
                        "-T",
                        service,
                        "python",
                        "manage.py",
                        "shell",
                        "-c",
                        "from django.db import connection; c=connection.cursor(); "
                        "c.execute('SELECT rolsuper, rolcreatedb, rolcreaterole "
                        "FROM pg_roles WHERE rolname=current_user'); "
                        "assert c.fetchone() == (False, False, False)",
                    ]
                )
            from urllib.parse import quote

            product = config["services"]["pipeline-api"]["environment"]
            product_url = (
                f"postgresql://{quote(product['POSTGRES_USER'], safe='')}:"
                f"{quote(product['POSTGRES_PASSWORD'], safe='')}@postgres:5432/"
                f"{quote(product['POSTGRES_DB'], safe='')}"
            )
            chart_url = config["services"]["ehrfire-api"]["environment"]["EHRFIRE_DATABASE_URL"]
            for service, forbidden_url in (
                ("pipeline-api", chart_url),
                ("ehrfire-api", product_url),
            ):
                code = (
                    "import psycopg\n"
                    "try:\n"
                    f"    conn = psycopg.connect({forbidden_url!r}, connect_timeout=3)\n"
                    "except psycopg.OperationalError:\n"
                    "    pass\n"
                    "else:\n"
                    "    conn.close()\n"
                    "    raise RuntimeError('Cross-service database isolation failed')\n"
                )
                run(["exec", "-T", service, "python", "-c", code])
        print("Disposable synthetic checks passed.")
    except subprocess.CalledProcessError:
        with suppress(subprocess.CalledProcessError):
            run(["logs", "--no-color", "--tail", "80", "rabbitmq", "edge"])
        raise
    finally:
        # Revalidate the exact stored definition; no caller-provided cleanup target exists.
        validate_config(config, project)
        run(["down", "--volumes", "--remove-orphans"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
