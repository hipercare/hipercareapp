#!/usr/bin/env python3
"""Private developer workflow; no default install, Docker call or database migration."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tomllib
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from conda_runtime import CondaRuntimeError, require_conda  # noqa: E402 - trusted sibling

SCOPES = {"all": ("python", "web"), "python": ("python",), "web": ("web",), "containers": ()}
LOCKS = {"python": "uv.lock", "web": "pnpm-lock.yaml"}
SERVICES = (
    "edge,web,ehrfire-api,ehrfire-postgres,pipeline-api,celery-worker,"
    "pipeline-worker,postgres,rabbitmq,redis,object-storage,mailpit"
)
# Do not forward application/provider credentials or runtime/source overrides.
# This is not a sandbox: trusted tools/builds can still access local files.
INHERITED = {"PATH", "HOME", "USER", "LOGNAME", "LANG", "LC_ALL", "SYSTEMROOT"}
INDEX_OVERRIDES = (
    "UV_INDEX",
    "UV_DEFAULT_INDEX",
    "UV_INDEX_URL",
    "UV_EXTRA_INDEX_URL",
    "UV_FIND_LINKS",
    "UV_CONFIG_FILE",
    "UV_ENV_FILE",
    "PIP_INDEX_URL",
    "PIP_EXTRA_INDEX_URL",
    "PIP_FIND_LINKS",
    "npm_config_registry",
    "NPM_CONFIG_REGISTRY",
    "npm_config_userconfig",
    "NPM_CONFIG_USERCONFIG",
)
DOCKER_OVERRIDES = (
    "DOCKER_HOST",
    "DOCKER_CONTEXT",
    "DOCKER_CONFIG",
    "DOCKER_TLS_VERIFY",
    "DOCKER_CERT_PATH",
)


class BootstrapError(ValueError):
    """Messages contain fixed codes/names only, never command/env-file output."""


class SafeParser(argparse.ArgumentParser):
    def error(self, message):
        # argparse's default includes invalid arguments verbatim. Do not echo
        # an accidentally pasted credential or URL into routine diagnostics.
        self.exit(2, "Invalid or incompatible bootstrap options; use --help\n")


def safe_path(root, relative, *, directory=False):
    path = root
    for part in Path(relative).parts:
        if part in {"..", "."} or Path(part).is_absolute():
            raise BootstrapError("Unsafe workspace path")
        path /= part
        if path.is_symlink():
            raise BootstrapError("Refusing a linked workspace path")
    if path.exists():
        info = path.stat()
        if (
            info.st_uid != os.getuid()
            or (not directory and (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1))
            or (directory and not stat.S_ISDIR(info.st_mode))
        ):
            raise BootstrapError("Refusing a non-owned or non-regular workspace path")
    return path


def read_source(root, relative):
    path = safe_path(root, relative)
    if not path.exists() or path.stat().st_size > 1024 * 1024:
        raise BootstrapError("Missing or oversized workspace input")
    return path.read_text()


def child_environment():
    env = {key: value for key, value in os.environ.items() if key in INHERITED}
    env.update(
        {
            "COREPACK_ENABLE_NETWORK": "0",
            "COREPACK_ENABLE_AUTO_PIN": "0",
            "COREPACK_DEFAULT_TO_LATEST": "0",
            "COREPACK_ENABLE_PROJECT_SPEC": "0",
            "npm_config_manage_package_manager_versions": "false",
            "npm_config_update_notifier": "false",
            "NO_COLOR": "1",
            "UV_PYTHON_DOWNLOADS": "never",
        }
    )
    return env


def version_tuple(value):
    if not re.fullmatch(r"\d+(?:\.\d+){0,2}", value):
        raise BootstrapError("Unsupported declared version syntax")
    parts = tuple(int(part) for part in value.split("."))
    return (*parts, *([0] * (3 - len(parts))))


def requirement_range(value):
    match = re.fullmatch(r">=([0-9.]+)\s*,?\s*<([0-9.]+)", value)
    if not match:
        raise BootstrapError("Unsupported declared runtime range")
    return version_tuple(match[1]), version_tuple(match[2])


def requirements(root, scope, containers):
    needed = {}
    if "python" in SCOPES[scope]:
        project = tomllib.loads(read_source(root, "pyproject.toml"))["project"]
        low, high = requirement_range(project["requires-python"])
        needed["python"] = (project["requires-python"], low, high, None)
        needed["uv"] = (">=0.8.22", (0, 8, 22), None, ["uv", "--version"])
    if "web" in SCOPES[scope]:
        package = json.loads(read_source(root, "package.json"))
        low, high = requirement_range(package["engines"]["node"])
        needed["node"] = (package["engines"]["node"], low, high, ["node", "--version"])
        if not re.fullmatch(r"pnpm@\d+\.\d+\.\d+", package["packageManager"]):
            raise BootstrapError("Expected an exact stable pnpm declaration")
        pin = package["packageManager"].split("@", 1)[1]
        needed["pnpm"] = ("==" + pin, version_tuple(pin), "exact", ["pnpm", "--version"])
    if containers:
        needed.update(
            {
                "docker": (">=27", (27, 0, 0), None, ["docker", "--version"]),
                "compose": (
                    ">=2.32",
                    (2, 32, 0),
                    None,
                    ["docker", "compose", "version", "--short"],
                ),
                "sugar": ("==1.19.2", (1, 19, 2), "exact", ["sugar", "--version"]),
            }
        )
    return needed


def probe(command, root):
    if not shutil.which(command[0]):
        return None, "missing"
    try:
        result = subprocess.run(  # noqa: S603 - fixed tool/version arguments, no shell
            command,
            cwd=root,
            env=child_environment(),
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if result.returncode != 0:
            return None, "probe-failed"
        # Stable versions only; never echo arbitrary command/error output.
        output = re.sub(r"\x1b\[[0-9;]*m", "", result.stdout).strip()
        match = re.fullmatch(
            r"(?:v|uv |Docker version |sugar, version |Sugar version: )?(\d+\.\d+\.\d+)"
            r"(?:, build [a-zA-Z0-9]+| \([a-zA-Z0-9 _.-]+\))?\s*",
            output,
        )
        return (match[1], "observed") if match else (None, "unrecognized-version")
    except OSError, subprocess.TimeoutExpired, UnicodeError:
        return None, "probe-failed"


def lock_state(root, relative):
    try:
        path = safe_path(root, relative)
        return "present-unverified" if path.exists() and path.stat().st_size else "missing"
    except BootstrapError:
        return "unsafe-path"


def diagnose(root, scope="all", containers=False):
    tools = {}
    environment = None
    if "python" in SCOPES[scope]:
        try:
            require_conda()
            status = "ok"
        except CondaRuntimeError:
            status = "invalid"
        environment = {"manager": "conda", "name": "hipercare", "status": status}
    for name, (declared, low, high, command) in requirements(root, scope, containers).items():
        if name == "python":
            observed = ".".join(map(str, sys.version_info[:3]))
            status = "observed" if sys.version_info.releaselevel == "final" else "prerelease"
        else:
            observed, status = probe(command, root)
        if status == "observed":
            actual = version_tuple(observed)
            valid = (
                actual == low
                if high == "exact"
                else actual >= low and (high is None or actual < high)
            )
            status = "ok" if valid else "version-mismatch"
        tools[name] = {"required": declared, "observed": observed, "status": status}
    return {
        "schema_version": "1.0.0",
        "scope": scope,
        "tools": tools,
        "python_environment": environment,
        "locks": {LOCKS[kind]: lock_state(root, LOCKS[kind]) for kind in SCOPES[scope]},
        "containers_checked": containers,
        "dependency_resolution_verified": False,
        "installation_verified": False,
        "service_health_verified": False,
        "release_authorized": False,
    }


def require_tools(report):
    if report.get("python_environment") and report["python_environment"]["status"] != "ok":
        raise BootstrapError(
            "Activate Conda hipercare directly and remove conflicting Python overrides"
        )
    failed = [name for name, item in report["tools"].items() if item["status"] != "ok"]
    if failed:
        raise BootstrapError("Required tools are missing or unsupported: " + ", ".join(failed))


def execute(command, root, env):
    # Expanded Compose config and dependency errors can contain credentials.
    # Investigate failed commands in a protected terminal, not routine CI logs.
    try:
        result = subprocess.run(  # noqa: S603 - fixed arguments, no shell
            command,
            cwd=root,
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=900,
            check=False,
        )
    except OSError, subprocess.TimeoutExpired:
        raise BootstrapError(
            "Command failed or timed out; partial local changes may remain"
        ) from None
    if result.returncode:
        raise BootstrapError("Command failed; inspect locally; partial local changes may remain")


def dependencies(root, scope, *, resolve=False, offline=False):
    report = diagnose(root, scope)
    require_tools(report)
    if any(os.getenv(key) for key in INDEX_OVERRIDES):
        raise BootstrapError(
            "Review inherited registry/configuration overrides before dependency work"
        )
    if not resolve and any(value != "present-unverified" for value in report["locks"].values()):
        raise BootstrapError("Install requires existing safe locks; resolve and review them first")
    # Bind the Python target before any mutation; never create/select a project venv.
    prefix = require_conda() if "python" in SCOPES[scope] else None
    targets = [".cache"]
    if "python" in SCOPES[scope]:
        targets += [".cache/uv"]
    if "web" in SCOPES[scope]:
        targets += [".cache/pnpm", "node_modules"]
    for relative in targets:
        safe_path(root, relative, directory=True)
    for kind in SCOPES[scope]:
        safe_path(root, LOCKS[kind])
    env = child_environment()
    if prefix is not None:
        env.update(
            {
                "CONDA_PREFIX": str(prefix),
                "CONDA_DEFAULT_ENV": "hipercare",
                "UV_PROJECT_ENVIRONMENT": str(prefix),
                "UV_CACHE_DIR": str(root / ".cache/uv"),
                "UV_PYTHON": sys.executable,
            }
        )
    for kind in SCOPES[scope]:
        if kind == "python":
            command = (
                ["uv", "lock"]
                if resolve
                else ["uv", "sync", "--locked", "--inexact", "--all-packages", "--all-groups"]
            )
            command += ["--python", sys.executable, "--no-python-downloads", "--no-managed-python"]
        else:
            command = ["pnpm", "install"] + (
                ["--lockfile-only", "--ignore-scripts", "--no-frozen-lockfile"]
                if resolve
                else ["--frozen-lockfile"]
            )
            command += ["--store-dir", str(root / ".cache/pnpm")]
        if offline:
            command.append("--offline")
        print(f"Running {'resolution' if resolve else 'locked install'}: {kind}", flush=True)
        execute(command, root, env)
    print(
        "Resolution finished; review every manifest/lock diff. No install or release is verified."
        if resolve
        else "Locked install finished; tests, builds and service health remain unverified."
    )


def prepare_environment(root):
    safe_path(root, "env", directory=True)
    target = safe_path(root, "env/development.env")
    if target.exists():
        print("Existing development environment preserved without reading or changing its values.")
        return
    content = read_source(root, "env/development.env.example")
    # Exclusive creation refuses a racing writer/link. The tracked parent must
    # already exist; no arbitrary destination or overwrite flag is accepted.
    parent_fd = os.open(target.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fd = os.open(
            target.name,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
            0o600,
            dir_fd=parent_fd,
        )
    finally:
        os.close(parent_fd)
    with os.fdopen(fd, "w") as stream:
        os.fchmod(stream.fileno(), 0o600)
        stream.write(content)
    print("Created ignored mode-0600 development environment; review synthetic defaults privately.")


def development_environment(root):
    target = safe_path(root, "env/development.env")
    if not target.exists() or target.stat().st_mode & 0o077:
        raise BootstrapError("Prepare and restrict the development environment before starting")
    content = read_source(root, "env/development.env")
    values = {}
    for line in content.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        match = re.fullmatch(r"([A-Z][A-Z0-9_]*)=(.*)", line)
        if not match or match[1] in values:
            raise BootstrapError("Development environment has invalid or duplicate assignments")
        value = match[2].strip()
        if value.startswith(("'", '"')):
            if len(value) < 2 or value[-1] != value[0] or value[0] in value[1:-1]:
                raise BootstrapError("Development environment has unsupported quoting")
            value = value[1:-1]
        values[match[1]] = value
    required = {
        line.split("=", 1)[0]
        for line in read_source(root, "env/development.env.example").splitlines()
        if line and not line.startswith("#")
    }
    if not required.issubset(values):
        raise BootstrapError("Development environment is incomplete; merge the example privately")
    expected = {
        "HIPERCARE_ENV": "development",
        "COMPOSE_PROJECT_NAME": "hipercare-development",
        "HIPERCARE_AI_ENVIRONMENT": "development",
        "HIPERCARE_AI_MODEL_CALLS_ENABLED": "false",
        "HIPERCARE_AI_HIPERHEALTH_EXECUTION_ENABLED": "false",
        "HIPERCARE_ENABLE_EXTERNAL_EHR": "false",
        "HIPERCARE_ALLOW_SYNTHETIC_FHIR": "false",
        "HIPERCARE_ALLOW_SYNTHETIC_WORKFLOW_ENQUEUE": "false",
        "HIPERCARE_AI_APPROVED_USE_CASES": "",
        "HIPERCARE_AI_APPROVED_HIPERHEALTH_STAGES": "",
        "HIPERCARE_AI_APPROVED_PIPELINE_VERSIONS": "",
    }
    if any(values.get(key) != value for key, value in expected.items()):
        raise BootstrapError("Bootstrap supports only the inactive synthetic development profile")
    for key, scheme, host in (
        ("EHRFIRE_DATABASE_URL", "postgresql", "ehrfire-postgres"),
        ("CELERY_BROKER_URL", "amqp", "rabbitmq"),
        ("PIPELINE_AI_BROKER_URL", "amqp", "rabbitmq"),
    ):
        value = urlsplit(values[key])
        if (
            value.scheme != scheme
            or value.hostname != host
            or "$" in values[key]
            or value.query
            or value.fragment
            or value.port not in (None, 5432 if scheme == "postgresql" else 5672)
        ):
            raise BootstrapError(
                "Development services must use the private local Compose endpoints"
            )


def local_docker_endpoint(root):
    try:
        result = subprocess.run(
            ["docker", "context", "inspect"],  # noqa: S607 - fixed local CLI, no shell
            cwd=root,
            env=child_environment(),
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        data = json.loads(result.stdout) if result.returncode == 0 else []
        host = data[0]["Endpoints"]["docker"]["Host"] if len(data) == 1 else ""
        if not re.fullmatch(r"unix:///[A-Za-z0-9/_.-]+", host) or ".." in host.split("/"):
            raise ValueError
        return host
    except ValueError, TypeError, KeyError, IndexError, OSError, subprocess.TimeoutExpired:
        raise BootstrapError("Startup requires a verified local Unix Docker context") from None


def start(root):
    if any(os.getenv(key) for key in DOCKER_OVERRIDES):
        raise BootstrapError("Select a local Docker context without inherited endpoint overrides")
    development_environment(root)  # Check intent before probing Docker.
    require_tools(diagnose(root, "containers", containers=True))
    env = child_environment()
    env["DOCKER_HOST"] = local_docker_endpoint(root)
    command = ["sugar", "--profile", "development", "compose"]
    execute([*command, "config"], root, env)
    execute([*command, "up", "--services", SERVICES, "--options=--build -d"], root, env)
    print("Startup command finished, not a health check. No database migrations were run.")
    print("Review database targets/backups, then apply migrations explicitly; see the runbook.")


def main(argv=None):
    parser = SafeParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument(
        "--check", action="store_true", help="Default: read-only tool/lock diagnosis"
    )
    modes.add_argument("--install", action="store_true", help="Install existing locks; no Docker")
    modes.add_argument(
        "--resolve-locks", action="store_true", help="Explicit lock resolution; no install"
    )
    modes.add_argument("--prepare-env", action="store_true", help="Create new local defaults only")
    modes.add_argument(
        "--start", action="store_true", help="Explicit local Compose start, never migrate"
    )
    parser.add_argument("--scope", choices=("all", "python", "web"), default="all")
    parser.add_argument("--offline", action="store_true", help="Package-manager cache only")
    parser.add_argument(
        "--containers", action="store_true", help="Opt-in container CLI version checks"
    )
    args = parser.parse_args(argv)
    if args.offline and not (args.install or args.resolve_locks):
        parser.error("--offline requires --install or --resolve-locks")
    if args.containers and (args.install or args.resolve_locks or args.prepare_env or args.start):
        parser.error("--containers is only available with --check")
    if args.scope != "all" and (args.prepare_env or args.start):
        parser.error("--scope only selects dependency checks/resolution/installation")
    try:
        if args.prepare_env:
            prepare_environment(ROOT)
        elif args.start:
            start(ROOT)
        elif args.install or args.resolve_locks:
            dependencies(ROOT, args.scope, resolve=args.resolve_locks, offline=args.offline)
        else:
            report = diagnose(ROOT, args.scope, args.containers)
            print(json.dumps(report, sort_keys=True, indent=2))
            require_tools(report)
            if any(value != "present-unverified" for value in report["locks"].values()):
                raise BootstrapError(
                    "Locks missing or unsafe; explicit resolution/review is required"
                )
    except (BootstrapError, OSError, ValueError, KeyError, TypeError) as exc:
        message = (
            str(exc)
            if isinstance(exc, (BootstrapError, CondaRuntimeError))
            else "Invalid or unavailable workspace input"
        )
        print(message, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
