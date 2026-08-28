#!/usr/bin/env python3
import json
from pathlib import Path

import yaml
from jsonschema.validators import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    for path in sorted((ROOT / "packages/contracts").rglob("*.schema.json")):
        schema = json.loads(path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        print(f"valid JSON Schema: {path.relative_to(ROOT)}")

    openapi_path = ROOT / "packages/contracts/openapi/hipercare-core-v1.yaml"
    openapi = yaml.safe_load(openapi_path.read_text(encoding="utf-8"))
    if openapi.get("openapi") != "3.1.0" or not openapi.get("paths"):
        raise SystemExit(f"invalid OpenAPI document: {openapi_path}")
    print(f"valid OpenAPI structure: {openapi_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
