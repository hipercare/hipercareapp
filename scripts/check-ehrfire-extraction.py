#!/usr/bin/env python3
"""Compile and verify only allowlisted local rehearsal copies, never arbitrary trees."""

import compileall
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "packages/operations-kit/src"))

from operations_kit.extraction import configuration, materialize, verify  # noqa: E402

EHRFIRE_PYTHON_DISTRIBUTIONS = {
    "ehrfire-api",
    "ehrfire-client",
    "ehrfire-security",
    "ehrfire-core",
    "ehrfire-fhir-r5",
}


def main():
    for profile in configuration(ROOT)[0]["profiles"]:
        destination, report = materialize(ROOT, profile)
        try:
            verify(ROOT, destination)
            if profile == "ehrfire-backend":
                names = {
                    item["name"]
                    for item in report["distributions"]
                    if item["name"].startswith("ehrfire-")
                }
                if names != EHRFIRE_PYTHON_DISTRIBUTIONS:
                    raise ValueError("EHRFire backend distribution set changed")
                if list(destination.rglob("package.json")):
                    raise ValueError("Backend rehearsal unexpectedly includes frontend packages")
            if not compileall.compile_dir(destination, quiet=1):
                raise ValueError("Extracted Python compilation failed")
        finally:
            # Only the new owned directory returned by materialize; never a supplied target.
            shutil.rmtree(destination)
    print("Allowlisted extraction copies verify and compile; no publication approval.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
