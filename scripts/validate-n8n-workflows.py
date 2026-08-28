#!/usr/bin/env python3
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / "services" / "n8n" / "workflows"
FORBIDDEN_NODE_TYPES = {
    "n8n-nodes-base.executeCommand",
    "n8n-nodes-base.readWriteFile",
}


def main() -> None:
    for path in sorted(WORKFLOWS.glob("*.json")):
        workflow = json.loads(path.read_text(encoding="utf-8"))
        if workflow.get("active") is not False:
            raise SystemExit(f"workflow must remain inactive: {path}")
        if "credentials" in path.read_text(encoding="utf-8").lower():
            raise SystemExit(f"workflow export must not contain credentials: {path}")
        settings = workflow.get("settings", {})
        if settings.get("saveDataErrorExecution") != "none":
            raise SystemExit(f"workflow must disable failed execution payload retention: {path}")
        if settings.get("saveDataSuccessExecution") != "none":
            raise SystemExit(
                f"workflow must disable successful execution payload retention: {path}"
            )
        node_types = {node.get("type") for node in workflow.get("nodes", [])}
        forbidden = node_types & FORBIDDEN_NODE_TYPES
        if forbidden:
            raise SystemExit(f"workflow contains forbidden nodes {sorted(forbidden)}: {path}")
        print(f"valid inactive n8n workflow: {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
