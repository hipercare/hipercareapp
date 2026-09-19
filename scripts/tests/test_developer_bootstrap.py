"""Private bootstrap safety tests; every tool/install/Compose operation is faked."""

from __future__ import annotations

import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    "developer_bootstrap", ROOT / "scripts/developer-bootstrap.py"
)
bootstrap = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bootstrap)


class BootstrapTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / ".cache")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for name in ("package.json", "pyproject.toml", "env/development.env.example"):
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((ROOT / name).read_bytes())
        self.output = io.StringIO()
        self.errors = io.StringIO()
        self.tools = {
            "uv": "0.8.22",
            "node": "24.18.0",
            "pnpm": "11.22.0",
            "docker": "27.5.0",
            "compose": "2.32.0",
            "sugar": "1.19.2",
        }

        def probe(command, root):
            name = "compose" if "compose" in command else command[0]
            return self.tools.get(name), "observed" if name in self.tools else "missing"

        self.probe = self.enterContext(patch.object(bootstrap, "probe", side_effect=probe))
        self.execute = self.enterContext(patch.object(bootstrap, "execute"))
        self.enterContext(patch.object(bootstrap, "ROOT", self.root))
        self.prefix = self.root / "conda/hipercare"
        self.enterContext(patch.object(bootstrap, "require_conda", return_value=self.prefix))
        self.enterContext(
            patch.dict(
                os.environ,
                {key: "" for key in (*bootstrap.INDEX_OVERRIDES, *bootstrap.DOCKER_OVERRIDES)},
            )
        )
        self.enterContext(redirect_stdout(self.output))
        self.enterContext(redirect_stderr(self.errors))

    def locks(self, scope="all"):
        for kind in bootstrap.SCOPES[scope]:
            (self.root / bootstrap.LOCKS[kind]).write_text(
                "synthetic-test-lock-not-real-resolution"
            )

    def test_default_is_read_only_and_missing_locks_exit_two(self):
        before = {
            p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*") if p.is_file()
        }
        self.assertEqual(bootstrap.main([]), 2)
        report = json.loads(self.output.getvalue())
        self.assertFalse(report["containers_checked"])
        self.assertEqual(
            report["python_environment"],
            {"manager": "conda", "name": "hipercare", "status": "ok"},
        )
        self.assertEqual(set(report["tools"]), {"python", "uv", "node", "pnpm"})
        self.assertEqual(report["locks"], {"uv.lock": "missing", "pnpm-lock.yaml": "missing"})
        self.execute.assert_not_called()
        after = {
            p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*") if p.is_file()
        }
        self.assertEqual(before, after)

    def test_present_locks_never_claim_resolution_install_or_release(self):
        self.locks()
        self.assertEqual(bootstrap.main(["--check"]), 0)
        report = json.loads(self.output.getvalue())
        self.assertEqual(set(report["locks"].values()), {"present-unverified"})
        for key in (
            "dependency_resolution_verified",
            "installation_verified",
            "service_health_verified",
            "release_authorized",
        ):
            self.assertFalse(report[key])
        self.execute.assert_not_called()

    def test_python_only_does_not_require_frontend_or_container_tools(self):
        (self.root / "package.json").unlink()
        (self.root / "node_modules").symlink_to(self.root / "unused")
        self.tools = {"uv": "0.10.10"}
        self.locks("python")
        self.assertEqual(bootstrap.main(["--install", "--scope", "python"]), 0)
        self.assertEqual([call.args[0][0] for call in self.probe.call_args_list], ["uv"])
        self.assertEqual(self.execute.call_count, 1)
        self.assertEqual(self.execute.call_args.args[0][:3], ["uv", "sync", "--locked"])

    def test_web_only_does_not_read_python_project(self):
        (self.root / "pyproject.toml").unlink()
        self.tools = {"node": "24.18.0", "pnpm": "11.22.0"}
        self.locks("web")
        self.assertEqual(bootstrap.main(["--install", "--scope", "web"]), 0)
        self.assertEqual(
            self.execute.call_args.args[0][:3], ["pnpm", "install", "--frozen-lockfile"]
        )

    def test_all_scope_preflights_both_locks_before_any_install(self):
        self.locks("python")
        self.assertEqual(bootstrap.main(["--install"]), 2)
        self.execute.assert_not_called()

    def test_tool_mismatches_never_trigger_install_or_downgrade(self):
        self.locks()
        for tool, bad in (
            ("node", "26.6.0"),
            ("node", "24.17.0"),
            ("pnpm", "11.21.0"),
            ("uv", "0.8.21"),
        ):
            with self.subTest(tool=tool, bad=bad), patch.dict(self.tools, {tool: bad}):
                self.assertEqual(bootstrap.main(["--install"]), 2)
                self.execute.assert_not_called()

    def test_scope_requirements_come_from_source_metadata(self):
        package = json.loads((self.root / "package.json").read_text())
        package["packageManager"] = "pnpm@11.23.0"
        (self.root / "package.json").write_text(json.dumps(package))
        report = bootstrap.diagnose(self.root, "web")
        self.assertEqual(report["tools"]["pnpm"]["required"], "==11.23.0")
        self.assertEqual(report["tools"]["pnpm"]["status"], "version-mismatch")
        package["packageManager"] = "pnpm@latest"
        (self.root / "package.json").write_text(json.dumps(package))
        with self.assertRaises(bootstrap.BootstrapError):
            bootstrap.diagnose(self.root, "web")

    def test_resolve_is_explicit_and_does_not_sync_or_start(self):
        self.assertEqual(bootstrap.main(["--resolve-locks", "--offline"]), 0)
        commands = [call.args[0] for call in self.execute.call_args_list]
        self.assertEqual(commands[0][:2], ["uv", "lock"])
        self.assertEqual(commands[1][:2], ["pnpm", "install"])
        self.assertIn("--lockfile-only", commands[1])
        self.assertIn("--ignore-scripts", commands[1])
        self.assertIn("--no-frozen-lockfile", commands[1])
        self.assertTrue(all("--offline" in command for command in commands))
        self.assertFalse(any("sync" in command or "sugar" in command for command in commands))

    def test_locked_install_keeps_existing_build_approval_policy(self):
        self.locks()
        self.assertEqual(bootstrap.main(["--install", "--offline"]), 0)
        commands = [call.args[0] for call in self.execute.call_args_list]
        self.assertIn("--locked", commands[0])
        self.assertIn("--all-packages", commands[0])
        self.assertIn("--inexact", commands[0])
        self.assertIn("--no-managed-python", commands[0])
        self.assertIn("--no-python-downloads", commands[0])
        self.assertIn("--frozen-lockfile", commands[1])
        self.assertNotIn("--ignore-scripts", commands[1])
        self.assertTrue(all("--offline" in command for command in commands))
        self.assertIn("onlyBuiltDependencies:", (ROOT / "pnpm-workspace.yaml").read_text())

    def test_ambient_credentials_are_not_forwarded_and_conda_target_is_explicit(self):
        self.locks()
        inherited = {
            key: "synthetic-sensitive-marker"
            for key in (
                "HIPERCARE_DATABASE_URL",
                "EHRFIRE_DATABASE_URL",
                "DJANGO_SECRET_KEY",
                "CELERY_BROKER_URL",
                "OPENAI_API_KEY",
                "AWS_SECRET_ACCESS_KEY",
                "NODE_OPTIONS",
                "PYTHONPATH",
                "DJANGO_SETTINGS_MODULE",
                "DOCKER_HOST",
                "DOCKER_CONTEXT",
            )
        }
        with patch.dict(os.environ, inherited):
            self.assertEqual(bootstrap.main(["--install"]), 0)
        for call in self.execute.call_args_list:
            env = call.args[2]
            self.assertNotIn("synthetic-sensitive-marker", json.dumps(env))
            self.assertEqual(env["UV_PROJECT_ENVIRONMENT"], str(self.prefix))
            self.assertEqual(env["CONDA_PREFIX"], str(self.prefix))
            self.assertEqual(env["COREPACK_ENABLE_NETWORK"], "0")
            self.assertEqual(env["npm_config_manage_package_manager_versions"], "false")

    def test_failed_first_manager_stops_without_claiming_success(self):
        self.locks()
        self.execute.side_effect = bootstrap.BootstrapError(
            "Command failed; partial changes may remain"
        )
        self.assertEqual(bootstrap.main(["--install"]), 2)
        self.assertEqual(self.execute.call_count, 1)
        self.assertNotIn("install finished", self.output.getvalue())
        self.assertTrue((self.root / "uv.lock").exists())

    def test_registry_overrides_are_rejected_not_silently_switched_to_another_index(self):
        self.locks()
        for key in bootstrap.INDEX_OVERRIDES:
            with self.subTest(key=key), patch.dict(os.environ, {key: "synthetic-index-secret"}):
                self.assertEqual(bootstrap.main(["--install"]), 2)
                self.execute.assert_not_called()
        self.assertNotIn("synthetic-index-secret", self.errors.getvalue())

    def test_inherited_docker_target_never_causes_a_silent_context_switch(self):
        for key in bootstrap.DOCKER_OVERRIDES:
            with self.subTest(key=key), patch.dict(os.environ, {key: "synthetic-target-secret"}):
                self.assertEqual(bootstrap.main(["--start"]), 2)
        self.probe.assert_not_called()
        self.execute.assert_not_called()
        self.assertNotIn("synthetic-target-secret", self.errors.getvalue())

    def test_linked_lock_and_environment_targets_rejected(self):
        self.locks()
        for name in ("node_modules", ".cache"):
            path = self.root / name
            path.symlink_to(self.root / "elsewhere")
            self.assertEqual(bootstrap.main(["--install"]), 2)
            self.execute.assert_not_called()
            path.unlink()
        lock = self.root / "uv.lock"
        lock.unlink()
        lock.symlink_to(self.root / "pnpm-lock.yaml")
        self.assertEqual(bootstrap.main(["--resolve-locks"]), 2)
        self.execute.assert_not_called()

    def test_existing_project_venv_is_never_used_or_modified(self):
        self.locks("python")
        path = self.root / ".venv"
        path.symlink_to(self.root / "retained-do-not-touch")
        self.assertEqual(bootstrap.main(["--install", "--scope", "python"]), 0)
        self.assertTrue(path.is_symlink())
        self.assertFalse(path.exists())
        self.assertNotIn(str(path), json.dumps(self.execute.call_args.args, default=str))

    def test_invalid_conda_stops_python_actions_before_install(self):
        self.locks()
        with patch.object(
            bootstrap, "require_conda", side_effect=bootstrap.CondaRuntimeError("invalid")
        ):
            for args in (["--install"], ["--resolve-locks", "--scope", "python"]):
                self.assertEqual(bootstrap.main(args), 2)
                self.execute.assert_not_called()

    def test_web_scope_has_no_conda_requirement(self):
        self.locks("web")
        with patch.object(
            bootstrap, "require_conda", side_effect=AssertionError("must not inspect Conda")
        ):
            self.assertEqual(bootstrap.main(["--install", "--scope", "web"]), 0)
        self.assertNotIn("UV_PROJECT_ENVIRONMENT", self.execute.call_args.args[2])

    def test_hardlinked_lock_is_not_overwritten(self):
        self.locks()
        os.link(self.root / "uv.lock", self.root / "retained")
        self.assertEqual(bootstrap.main(["--resolve-locks"]), 2)
        self.execute.assert_not_called()
        self.assertEqual(
            (self.root / "retained").read_text(), "synthetic-test-lock-not-real-resolution"
        )

    def test_prepare_creates_only_restricted_new_env_and_preserves_existing(self):
        self.assertEqual(bootstrap.main(["--prepare-env"]), 0)
        target = self.root / "env/development.env"
        self.assertEqual(target.stat().st_mode & 0o777, 0o600)
        self.assertEqual(
            target.read_bytes(), (self.root / "env/development.env.example").read_bytes()
        )
        target.write_text("SYNTHETIC_SECRET=private-value-do-not-log\n")
        old_stat = target.stat()
        self.assertEqual(bootstrap.main(["--prepare-env"]), 0)
        self.assertEqual(target.read_text(), "SYNTHETIC_SECRET=private-value-do-not-log\n")
        self.assertEqual(target.stat().st_mtime_ns, old_stat.st_mtime_ns)
        self.assertNotIn("private-value-do-not-log", self.output.getvalue())
        self.probe.assert_not_called()
        self.execute.assert_not_called()

    def test_environment_symlink_parent_hardlink_and_existing_directory_rejected(self):
        target = self.root / "env/development.env"
        target.symlink_to(self.root / "outside")
        self.assertEqual(bootstrap.main(["--prepare-env"]), 2)
        target.unlink()
        os.link(self.root / "env/development.env.example", target)
        self.assertEqual(bootstrap.main(["--prepare-env"]), 2)
        target.unlink()
        target.mkdir()
        self.assertEqual(bootstrap.main(["--prepare-env"]), 2)
        target.rmdir()
        (self.root / "env").rename(self.root / "original-env")
        (self.root / "env").symlink_to(self.root / "original-env", target_is_directory=True)
        self.assertEqual(bootstrap.main(["--prepare-env"]), 2)

    def test_prepare_refuses_a_racing_existing_file(self):
        with patch.object(bootstrap.os, "open", side_effect=FileExistsError("secret-marker")):
            self.assertEqual(bootstrap.main(["--prepare-env"]), 2)
        self.assertNotIn("secret-marker", self.errors.getvalue())

    def test_no_docker_probe_until_environment_is_explicitly_prepared(self):
        self.assertEqual(bootstrap.main(["--start"]), 2)
        self.probe.assert_not_called()
        self.execute.assert_not_called()

    def test_environment_validation_blocks_wrong_mode_enabled_ai_remote_urls_and_quoting(self):
        bootstrap.prepare_environment(self.root)
        target = self.root / "env/development.env"
        original = target.read_text()
        mutations = [
            original.replace("HIPERCARE_ENV=development", "HIPERCARE_ENV=production"),
            original.replace(
                "HIPERCARE_AI_MODEL_CALLS_ENABLED=false", "HIPERCARE_AI_MODEL_CALLS_ENABLED=true"
            ),
            original.replace("ehrfire-postgres:5432", "external.invalid:5432"),
            original.replace(
                "ehrfire_development\nEHRFIRE_DJANGO",
                "ehrfire_development?host=external.invalid\nEHRFIRE_DJANGO",
            ),
            original.replace("HIPERCARE_ENV=development", "HIPERCARE_ENV='development\""),
            original + "HIPERCARE_ENV=development\n",
            "MISSING=example\n",
        ]
        for content in mutations:
            with self.subTest(content_index=mutations.index(content)):
                self.assertNotEqual(content, original)
                target.write_text(content)
                self.assertEqual(bootstrap.main(["--start"]), 2)
        target.write_text(original)
        target.chmod(0o644)
        self.assertEqual(bootstrap.main(["--start"]), 2)
        self.probe.assert_not_called()
        self.execute.assert_not_called()

    def test_start_is_explicit_local_fixed_profile_without_installs_migrations_or_health_claim(
        self,
    ):
        bootstrap.prepare_environment(self.root)
        self.tools = {"docker": "27.5.0", "compose": "2.32.0", "sugar": "1.19.2"}
        with patch.object(
            bootstrap, "local_docker_endpoint", return_value="unix:///run/user/1000/docker.sock"
        ):
            self.assertEqual(bootstrap.main(["--start"]), 0)
        self.assertEqual(self.execute.call_count, 2)
        for call in self.execute.call_args_list:
            command, root, env = call.args
            self.assertEqual(command[:4], ["sugar", "--profile", "development", "compose"])
            self.assertFalse(
                any(part in command for part in ("migrate", "exec", "uv", "pnpm", "down"))
            )
            self.assertEqual(root, self.root)
            self.assertEqual(env["DOCKER_HOST"], "unix:///run/user/1000/docker.sock")
            self.assertNotIn("DOCKER_CONTEXT", env)
        self.assertIn("not a health check", self.output.getvalue())
        self.assertEqual(
            set(call.args[0][0] for call in self.probe.call_args_list), {"docker", "sugar"}
        )

    def test_remote_context_blocks_start_and_config_failure_prevents_up(self):
        bootstrap.prepare_environment(self.root)
        with patch.object(
            bootstrap, "local_docker_endpoint", side_effect=bootstrap.BootstrapError("Local only")
        ):
            self.assertEqual(bootstrap.main(["--start"]), 2)
        self.execute.assert_not_called()
        self.execute.side_effect = bootstrap.BootstrapError("Config failed")
        with patch.object(
            bootstrap, "local_docker_endpoint", return_value="unix:///var/run/docker.sock"
        ):
            self.assertEqual(bootstrap.main(["--start"]), 2)
        self.assertEqual(self.execute.call_count, 1)

    def test_containers_only_probed_when_explicitly_requested(self):
        self.locks()
        self.assertEqual(bootstrap.main(["--check", "--containers"]), 0)
        report = json.loads(self.output.getvalue())
        self.assertTrue(report["containers_checked"])
        self.assertTrue({"docker", "compose", "sugar"}.issubset(report["tools"]))

    def test_conflicting_unsupported_or_misplaced_options_fail_before_side_effects(self):
        for args in (
            ["--install", "--start"],
            ["--offline"],
            ["--install", "--containers"],
            ["--prepare-env", "--scope", "python"],
            ["--scope", "containers"],
            ["--unknown"],
        ):
            with self.subTest(args=args), self.assertRaises(SystemExit) as error:
                bootstrap.main(args)
            self.assertEqual(error.exception.code, 2)
        self.probe.assert_not_called()
        self.execute.assert_not_called()

    def test_shell_wrapper_uses_isolated_active_python_and_no_legacy_actions(self):
        text = (ROOT / "scripts/bootstrap-dev.sh").read_text()
        self.assertIn("exec python3 -I -B", text)
        for forbidden in ("migrate", "pnpm install", "uv sync", "sugar", "docker", "cp "):
            self.assertNotIn(forbidden, text)

    def test_invalid_cli_input_is_not_echoed(self):
        with self.assertRaises(SystemExit) as error:
            bootstrap.main(["--unknown=synthetic-sensitive-argument"])
        self.assertEqual(error.exception.code, 2)
        self.assertNotIn("synthetic-sensitive-argument", self.errors.getvalue())
        self.execute.assert_not_called()

    def test_real_wrapper_orchestration_with_fake_executables_and_hostile_ambient_env(self):
        from conda_runtime import require_conda

        try:
            require_conda()
        except bootstrap.CondaRuntimeError:
            self.skipTest("Actual wrapper integration requires activated Conda hipercare")
        self.locks()
        scripts = self.root / "scripts"
        scripts.mkdir()
        for name in ("bootstrap-dev.sh", "developer-bootstrap.py", "conda_runtime.py"):
            (scripts / name).write_bytes((ROOT / "scripts" / name).read_bytes())
        binaries = self.root / "bin"
        binaries.mkdir()
        code = """import json, os, sys
from pathlib import Path
tool = Path(sys.argv[0]).name
root = Path(sys.argv[0]).parent.parent
versions = {"uv": "uv 0.8.22", "node": "v24.18.0", "pnpm": "11.22.0"}
if sys.argv[1:] == ["--version"]:
    print(versions[tool])
else:
    assert tool in {"uv", "pnpm"}
    assert "HIPERCARE_DATABASE_URL" not in os.environ
    assert "PYTHONPATH" not in os.environ
    assert "NODE_OPTIONS" not in os.environ
    assert os.environ["UV_PROJECT_ENVIRONMENT"] == os.environ["CONDA_PREFIX"]
    assert os.environ["CONDA_DEFAULT_ENV"] == "hipercare"
    if tool == "uv":
        assert "--inexact" in sys.argv
        assert "UV_NO_SYNC" not in os.environ
    with (root / "executed.jsonl").open("a") as output:
        output.write(json.dumps([tool, *sys.argv[1:]]) + "\\n")
"""
        for name in ("uv", "node", "pnpm", "docker", "sugar"):
            path = binaries / name
            path.write_text(f"#!{sys.executable}\n" + code)
            path.chmod(0o700)
        injection = self.root / "injection"
        injection.mkdir()
        (injection / "sitecustomize.py").write_text(
            "raise RuntimeError('source-injection-marker')\n"
        )
        env = {
            **os.environ,
            "PATH": str(binaries) + os.pathsep + os.environ["PATH"],
            "PYTHONPATH": str(injection),
            "NODE_OPTIONS": "--require=forbidden",
            "HIPERCARE_DATABASE_URL": "synthetic-sensitive-marker",
        }
        result = subprocess.run(  # noqa: S603 - newly owned fixture scripts, no real managers
            ["/bin/sh", str(scripts / "bootstrap-dev.sh"), "--install", "--offline"],
            cwd=self.root,
            env=env,
            text=True,
            capture_output=True,
            timeout=20,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        commands = [
            json.loads(line) for line in (self.root / "executed.jsonl").read_text().splitlines()
        ]
        self.assertEqual([command[0] for command in commands], ["uv", "pnpm"])
        self.assertIn("--locked", commands[0])
        self.assertIn("--inexact", commands[0])
        self.assertIn("--frozen-lockfile", commands[1])
        self.assertTrue(all("--offline" in command for command in commands))
        self.assertFalse((self.root / "env/development.env").exists())
        self.assertFalse((self.root / "do-not-touch").exists())
        self.assertNotIn("sensitive-marker", result.stdout + result.stderr)


class SubprocessSafetyTests(unittest.TestCase):
    def test_probe_never_echoes_unrecognized_secret_or_prerelease_output(self):
        for text in (
            "sensitive-marker",
            "v24.18.0-rc.1",
            "uv 0.12.15-rc.1 (x86_64-unknown-linux-gnu)",
            "11.22.0\nprivate-extra-line",
        ):
            with (
                patch.object(bootstrap.shutil, "which", return_value="/trusted/tool"),
                patch.object(
                    bootstrap.subprocess,
                    "run",
                    return_value=SimpleNamespace(returncode=0, stdout=text),
                ) as run,
            ):
                self.assertEqual(
                    bootstrap.probe(["node", "--version"], ROOT), (None, "unrecognized-version")
                )
                self.assertEqual(run.call_args.kwargs["env"]["COREPACK_ENABLE_NETWORK"], "0")

    def test_stable_tool_version_formats(self):
        for raw, expected in (
            ("v24.18.0\n", "24.18.0"),
            ("11.22.0\n", "11.22.0"),
            ("uv 0.10.10 (abc123 2026-09-01)\n", "0.10.10"),
            ("uv 0.12.15 (x86_64-unknown-linux-gnu)\n", "0.12.15"),
            ("Docker version 27.5.0, build 123abc\n", "27.5.0"),
            ("sugar, version 1.19.2\n", "1.19.2"),
            ("\x1b[34m Sugar version: 1.19.2 \x1b[39m\n", "1.19.2"),
        ):
            with (
                patch.object(bootstrap.shutil, "which", return_value="/trusted/tool"),
                patch.object(
                    bootstrap.subprocess,
                    "run",
                    return_value=SimpleNamespace(returncode=0, stdout=raw),
                ),
            ):
                self.assertEqual(
                    bootstrap.probe(["tool", "--version"], ROOT), (expected, "observed")
                )

    def test_failed_missing_and_timed_out_version_probes(self):
        with patch.object(bootstrap.shutil, "which", return_value=None):
            self.assertEqual(bootstrap.probe(["uv", "--version"], ROOT), (None, "missing"))
        with (
            patch.object(bootstrap.shutil, "which", return_value="/tool"),
            patch.object(
                bootstrap.subprocess,
                "run",
                return_value=SimpleNamespace(returncode=1, stdout="sensitive"),
            ),
        ):
            self.assertEqual(bootstrap.probe(["uv", "--version"], ROOT), (None, "probe-failed"))
        with (
            patch.object(bootstrap.shutil, "which", return_value="/tool"),
            patch.object(
                bootstrap.subprocess,
                "run",
                side_effect=subprocess.TimeoutExpired("private-command", 5),
            ),
        ):
            self.assertEqual(bootstrap.probe(["uv", "--version"], ROOT), (None, "probe-failed"))

    def test_execute_failures_suppress_potentially_sensitive_output(self):
        with patch.object(
            bootstrap.subprocess, "run", return_value=SimpleNamespace(returncode=1)
        ) as run:
            with self.assertRaises(bootstrap.BootstrapError):
                bootstrap.execute(["uv", "sync"], ROOT, {})
            self.assertEqual(run.call_args.kwargs["stdout"], subprocess.DEVNULL)
            self.assertEqual(run.call_args.kwargs["stderr"], subprocess.DEVNULL)
            self.assertNotIn("shell", run.call_args.kwargs)

    def test_local_context_validation_does_not_accept_remote_or_malformed_coordinates(self):
        for host in (
            "tcp://remote.invalid:2376",
            "ssh://operator@remote.invalid",
            "unix:///tmp/../remote.sock",
            "unix:///tmp/a.sock?override=yes",
            "",
        ):
            value = [{"Endpoints": {"docker": {"Host": host}}}]
            with patch.object(
                bootstrap.subprocess,
                "run",
                return_value=SimpleNamespace(returncode=0, stdout=json.dumps(value)),
            ):
                with self.assertRaises(bootstrap.BootstrapError):
                    bootstrap.local_docker_endpoint(ROOT)
        value = [{"Endpoints": {"docker": {"Host": "unix:///run/user/1000/docker.sock"}}}]
        with patch.object(
            bootstrap.subprocess,
            "run",
            return_value=SimpleNamespace(returncode=0, stdout=json.dumps(value)),
        ):
            self.assertEqual(
                bootstrap.local_docker_endpoint(ROOT), "unix:///run/user/1000/docker.sock"
            )


if __name__ == "__main__":
    unittest.main()
