#!/usr/bin/env python3
"""Generate/check the packaged EHR-owned event schema, independent of Django setup."""

import argparse
import json
from pathlib import Path

from ehrfire_core.events import event_schema

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--check", action="store_true")
args = parser.parse_args()
target = (
    Path(__file__).resolve().parents[1]
    / "packages/ehrfire-core/src/ehrfire_core/schemas/resource-change-v1.json"
)
expected = json.dumps(event_schema(), indent=2, sort_keys=True) + "\n"
if args.check:
    if not target.exists() or target.read_text() != expected:
        raise SystemExit("EHRFire event schema is stale")
else:
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(expected)
