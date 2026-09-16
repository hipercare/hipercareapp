"""Bounded heuristic source checks, never a PHI/secret absence certification."""

import ast
import re

from .files import EvidenceError

PRIVATE_IMPORTS = (
    "hipercare",
    "hipercare_core",
    "hipercare_ai",
    "hipercare_ehrfire",
    "hipercare_access_policies",
    "pipeline_sdk",
    "operations_kit",
)
PRIVATE_PACKAGES = {
    "hipercare-core",
    "hipercare-ehrfire",
    "hipercare-access-policies",
    "hipercare-ai-worker",
    "pipeline-sdk",
    "hipercare-operations-kit",
}
SECRET_PATTERNS = (
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"\bAKIA[A-Z0-9]{16}\b"),
    re.compile(r"(?:https?|postgres(?:ql)?|amqps?|rediss?)://[^\s/:]+:[^\s/@]+@"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"),
)


def scan_source(path, raw):
    try:
        text = raw.decode("utf-8")
        if "\0" in text:
            raise ValueError
    except UnicodeError, ValueError:
        raise EvidenceError("non_text_source_denied") from None
    if any(pattern.search(text) for pattern in SECRET_PATTERNS):
        raise EvidenceError("source_secret_pattern_detected")
    if path.endswith(".py"):
        try:
            tree = ast.parse(text)
        except SyntaxError:
            raise EvidenceError("invalid_python_source") from None
        modules = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                modules.extend(item.name for item in node.names)
            elif isinstance(node, ast.ImportFrom):
                modules.append(node.module or "")
            elif isinstance(node, ast.Call) and node.args:
                name = getattr(node.func, "id", getattr(node.func, "attr", ""))
                if name in {"__import__", "import_module"} and isinstance(
                    node.args[0], ast.Constant
                ):
                    modules.append(str(node.args[0].value))
        if any(
            module == prefix or module.startswith(prefix + ".")
            for module in modules
            for prefix in PRIVATE_IMPORTS
        ):
            raise EvidenceError("private_import_denied")
    if path.endswith((".ts", ".tsx", ".js", ".mjs", "package.json")) and "@hipercare/" in text:
        raise EvidenceError("private_javascript_dependency_denied")
    return text


def normalized(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def dependency_name(value):
    if not isinstance(value, str) or any(marker in value for marker in (" @ ", "://", "../")):
        raise EvidenceError("non_registry_dependency_requires_review")
    return normalized(re.split(r"[\[<>=!~; ]", value, maxsplit=1)[0])
