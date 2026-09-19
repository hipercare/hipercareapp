"""Private local-runtime guard; no environment creation, installation or fallback."""

from __future__ import annotations

import os
import sys
from pathlib import Path


class CondaRuntimeError(ValueError):
    """Fixed diagnostics only; do not disclose environment values or paths."""


def require_conda() -> Path:
    """Bind the active interpreter to the owned, named development environment."""
    value = os.environ.get("CONDA_PREFIX", "")
    if (
        not value
        or os.environ.get("CONDA_DEFAULT_ENV") != "hipercare"
        or os.environ.get("VIRTUAL_ENV")
        or sys.prefix != sys.base_prefix
    ):
        raise CondaRuntimeError("Activate Conda hipercare directly; nested venvs are not supported")
    prefix = Path(value)
    try:
        if (
            not prefix.is_absolute()
            or prefix.name != "hipercare"
            or prefix.is_symlink()
            or prefix.resolve(strict=True) != Path(sys.prefix).resolve(strict=True)
            or not Path(sys.executable).resolve(strict=True).is_relative_to(prefix.resolve())
            or not (prefix / "conda-meta").is_dir()
            or (prefix / "conda-meta").is_symlink()
            or not (prefix / "conda-meta/history").is_file()
            or (prefix / "conda-meta/history").is_symlink()
            or any(
                path.stat().st_uid != os.getuid()
                for path in (prefix, prefix / "conda-meta", prefix / "conda-meta/history")
            )
        ):
            raise CondaRuntimeError(
                "Active Python must belong to the owned Conda hipercare environment"
            )
        for key, expected in (
            ("UV_PROJECT_ENVIRONMENT", prefix),
            ("UV_PYTHON", Path(sys.executable)),
        ):
            override = os.environ.get(key)
            if override and (
                not Path(override).is_absolute()
                or Path(override).resolve(strict=True) != expected.resolve(strict=True)
            ):
                raise CondaRuntimeError("Remove conflicting Python environment overrides")
    except OSError, RuntimeError, ValueError:
        raise CondaRuntimeError("Invalid or unavailable Conda environment") from None
    return prefix.resolve()


def runtime_environment(prefix: Path) -> dict[str, str]:
    # Application/test configuration remains available to trusted commands. This
    # runner is not the credential-filtering bootstrap or a subprocess sandbox.
    env = dict(os.environ)
    root = Path(__file__).resolve().parents[1]
    for relative in (".cache", ".cache/uv"):
        target = root / relative
        if target.is_symlink() or (
            target.exists() and (not target.is_dir() or target.stat().st_uid != os.getuid())
        ):
            raise CondaRuntimeError("Refusing an unsafe local Python cache")
    for key in ("PYTHONPATH", "PYTHONHOME", "PYTHONUSERBASE"):
        env.pop(key, None)
    env.update(
        {
            "CONDA_PREFIX": str(prefix),
            "CONDA_DEFAULT_ENV": "hipercare",
            "UV_PROJECT_ENVIRONMENT": str(prefix),
            "UV_PYTHON": sys.executable,
            "UV_CACHE_DIR": str(root / ".cache/uv"),
            "UV_PYTHON_DOWNLOADS": "never",
            "UV_NO_SYNC": "1",
            "UV_LOCKED": "1",
            "PYTHONNOUSERSITE": "1",
        }
    )
    return env


def main(argv=None) -> int:
    args = sys.argv[1:] if argv is None else argv
    try:
        prefix = require_conda()
        if args in (["--check"], ["--check-runtime"]):
            if args == ["--check-runtime"] and any(
                os.environ.get(key) != value
                for key, value in runtime_environment(prefix).items()
                if key in {"UV_PROJECT_ENVIRONMENT", "UV_PYTHON", "UV_NO_SYNC", "UV_LOCKED"}
            ):
                raise CondaRuntimeError("Run local checks through scripts/check.sh")
            print("Conda hipercare is active; no project venv or implicit dependency sync is used.")
            return 0
        if not args or args[0] != "--" or len(args) < 2:
            raise CondaRuntimeError("Use --check or -- followed by a trusted local command")
        command = args[1:]
        if command[0] in {"python", "python3"}:
            command = [sys.executable, "-E", "-s", *command[1:]]
        # Explicit operator-selected trusted command, not an untrusted request.
        os.execvpe(command[0], command, runtime_environment(prefix))  # noqa: S606
    except CondaRuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    except OSError:
        print("Local command unavailable in the active environment", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
