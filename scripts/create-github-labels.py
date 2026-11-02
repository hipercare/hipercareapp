#!/usr/bin/env python3
"""Preview roadmap labels offline; explicitly apply them to one GitHub repository."""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

MANIFEST = Path(__file__).with_name("github-labels.json")
NAMESPACES = {"area", "component", "milestone", "type", "status", "size", "scope"}


def load_labels(path: Path) -> list[dict[str, str]]:
    """Validate the complete manifest before even the first remote mutation."""
    payload = json.loads(path.read_text(encoding="utf-8"))
    if (
        not isinstance(payload, dict)
        or set(payload) != {"schema_version", "labels"}
        or type(payload["schema_version"]) is not int
        or payload["schema_version"] != 1
        or not isinstance(payload["labels"], list)
        or not payload["labels"]
    ):
        raise ValueError("Invalid label manifest structure/version")
    names = set()
    for label in payload["labels"]:
        if (
            not isinstance(label, dict)
            or set(label) != {"name", "color", "description"}
            or not all(isinstance(value, str) for value in label.values())
        ):
            raise ValueError("Invalid label entry")
        name = label["name"]
        if (
            not re.fullmatch(r"[a-z]+:[a-z0-9][a-z0-9-]*", name)
            or len(name) > 50
            or name.split(":", 1)[0] not in NAMESPACES
            or name in names
            or not re.fullmatch(r"[0-9A-Fa-f]{6}", label["color"])
            or not 1 <= len(label["description"]) <= 100
            or any(not char.isprintable() for char in label["description"])
        ):
            raise ValueError("Invalid or duplicate label name, color, or description")
        names.add(name)
    return payload["labels"]


def repository(value: str) -> str:
    # Never infer the destination from cwd, Git remotes, GH_REPO or GH_HOST.
    if not re.fullmatch(
        r"[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]{1,100}", value
    ) or value.split("/", 1)[1] in {".", ".."}:
        raise argparse.ArgumentTypeError("Use an explicit github.com OWNER/REPO")
    return value


def label_command(gh: str, repo: str, label: dict[str, str]) -> list[str]:
    return [
        gh,
        "label",
        "create",
        label["name"],
        "--repo",
        f"github.com/{repo}",
        "--color",
        label["color"],
        "--description",
        label["description"],
        "--force",
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, type=repository, help="github.com OWNER/REPO")
    parser.add_argument("--manifest", type=Path, default=MANIFEST, help="Reviewed label JSON")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true", help="Create/update these labels on GitHub")
    mode.add_argument("--dry-run", action="store_true", help="Offline preview (the default)")
    args = parser.parse_args(argv)
    try:
        labels = load_labels(args.manifest)
    except (OSError, ValueError) as error:
        # Do not echo arbitrary file contents or credentials from a malformed input.
        print(f"Cannot read/validate label manifest ({type(error).__name__}).", file=sys.stderr)
        return 2

    if not args.apply:
        print(f"DRY RUN: {len(labels)} labels for github.com/{args.repo}; no GitHub calls.")
        for label in labels:
            print(shlex.join(label_command("gh", args.repo, label)))
        return 0

    gh = shutil.which("gh")
    if not gh:
        print("GitHub CLI (gh) is required only for --apply.", file=sys.stderr)
        return 2
    env = {**os.environ, "GH_HOST": "github.com", "GH_PROMPT_DISABLED": "1"}
    env.pop("GH_DEBUG", None)
    print(f"Applying {len(labels)} labels to github.com/{args.repo}.")
    for index, label in enumerate(labels):
        try:
            result = subprocess.run(  # noqa: S603 - validated argv, explicit host/repo, no shell
                label_command(gh, args.repo, label),
                env=env,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                timeout=60,
                check=False,
            )
        except OSError, subprocess.TimeoutExpired:
            result = None
        if result is None or result.returncode:
            print(
                f"Stopped at {label['name']}; {index} labels confirmed. "
                "This label may have applied if the response was lost. "
                "Check GitHub CLI authentication/repository permissions and retry. "
                "Prior changes are not rolled back; reruns are safe.",
                file=sys.stderr,
            )
            return 1
        print(f"Applied {label['name']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
