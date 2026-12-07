"""Find usages of deprecated calls with the AST (no LLM needed)."""
import ast
import json
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Finding:
    file: str
    line: int
    end_line: int
    rule_id: str
    snippet: str


def _dotted(node):
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
        return ".".join(reversed(parts))
    return None


def load_rules(path):
    return json.loads(Path(path).read_text())


def scan_source(source, filename, rules):
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []
    lines = source.splitlines()
    by_call = {r["old_call"]: r for r in rules}
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            name = _dotted(node.func)
            if name in by_call:
                end = getattr(node, "end_lineno", node.lineno)
                out.append(
                    Finding(
                        filename,
                        node.lineno,
                        end,
                        by_call[name]["id"],
                        "\n".join(lines[node.lineno - 1:end]),
                    )
                )
    return out


def scan_repo(root, rules):
    findings = []
    for p in Path(root).rglob("*.py"):
        if any(x in p.parts for x in (".git", "venv", ".venv", "node_modules")):
            continue
        findings += scan_source(p.read_text(errors="ignore"), str(p), rules)
    return findings
