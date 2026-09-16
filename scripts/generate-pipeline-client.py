#!/usr/bin/env python3
"""Generate the schemas-only Pipeline DTO surface from the versioned API schema.

Deliberately no handwritten response types or path/client implementation. Unknown
schema type constructs fail instead of silently becoming `any`.
"""

import argparse
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "packages/contracts/openapi/hipercare-core-v1.yaml"
TARGET = ROOT / "packages/api-client/src/schema.ts"


def schema_type(schema):
    if "$ref" in schema:
        prefix = "#/components/schemas/"
        if not schema["$ref"].startswith(prefix):
            raise ValueError("Unsupported external schema reference")
        value = f'components["schemas"][{json.dumps(schema["$ref"][len(prefix) :])}]'
    elif "enum" in schema:
        value = " | ".join(json.dumps(item) for item in schema["enum"])
    elif any(key in schema for key in ("oneOf", "anyOf", "allOf")):
        key = next(key for key in ("oneOf", "anyOf", "allOf") if key in schema)
        value = (" & " if key == "allOf" else " | ").join(
            f"({schema_type(item)})" for item in schema[key]
        )
    elif isinstance(schema.get("type"), list):
        value = " | ".join(schema_type({**schema, "type": kind}) for kind in schema["type"])
    elif schema.get("type") == "object":
        required = set(schema.get("required", []))
        fields = [
            f"{json.dumps(key)}{'' if key in required else '?'}: {schema_type(item)};"
            for key, item in schema.get("properties", {}).items()
        ]
        extra = schema.get("additionalProperties", False)
        if extra is True:
            fields.append("[key: string]: unknown;")
        elif isinstance(extra, dict):
            fields.append(f"[key: string]: {schema_type(extra)};")
        value = "{ " + " ".join(fields) + " }"
    elif schema.get("type") == "array":
        value = f"({schema_type(schema['items'])})[]"
    elif schema.get("type") in {"string", "integer", "number", "boolean", "null"}:
        value = {"integer": "number"}.get(schema["type"], schema["type"])
    else:
        raise ValueError("Unsupported schema construct")
    return f"({value}) | null" if schema.get("nullable") else value


def generate(document):
    lines = [
        "// Generated from hipercare-core-v1.yaml; do not edit.",
        "// Run scripts/generate-pipeline-client.py. Formatting is generator-owned.",
        "export interface components {",
        "  schemas: {",
    ]
    for name, schema in sorted(document["components"]["schemas"].items()):
        lines.append(f"    {json.dumps(name)}: {schema_type(schema)};")
    return "\n".join([*lines, "  };", "}", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    generated = generate(yaml.safe_load(SOURCE.read_text()))
    if args.check:
        if TARGET.read_text() != generated:
            raise SystemExit("Pipeline client DTO drift; regenerate from the versioned schema")
    else:
        TARGET.write_text(generated)


if __name__ == "__main__":
    main()
