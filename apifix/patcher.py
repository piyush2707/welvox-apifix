"""Patch only the code blocks that contain deprecated calls, not the whole file."""
import ast
import difflib

# Lines that must exist at module level once the new SDK style is used.
SETUP = {"openai": ["from openai import OpenAI", "client = OpenAI()"]}


def _find_span(tree, finding):
    """Smallest function containing the finding, else the top-level statement."""
    best = None
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            start = min([node.lineno] + [d.lineno for d in node.decorator_list])
            if start <= finding.line and finding.end_line <= node.end_lineno:
                if best is None or node.end_lineno - start < best[1] - best[0]:
                    best = (start, node.end_lineno)
    if best:
        return best
    for node in tree.body:
        if node.lineno <= finding.line and finding.end_line <= node.end_lineno:
            return (node.lineno, node.end_lineno)
    return (finding.line, finding.end_line)


def _merged_spans(tree, findings):
    spans = sorted(
        (*_find_span(tree, f), f.rule_id) for f in findings
    )
    merged = []
    for start, end, rid in spans:
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
            merged[-1][2].add(rid)
        else:
            merged.append([start, end, {rid}])
    return merged


def _add_setup(source, sdks):
    tree = ast.parse(source)
    existing = {line.strip() for line in source.splitlines()}
    needed = []
    for sdk in sorted(sdks):
        for line in SETUP.get(sdk, []):
            if line not in existing:
                needed.append(line)
    if not needed:
        return source

    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "client":
                    raise ValueError("file already defines a different `client`")

    insert_after = 0
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            insert_after = node.end_lineno
    lines = source.splitlines(keepends=True)
    lines[insert_after:insert_after] = [n + "\n" for n in needed]
    return "".join(lines)


def patch_source(source, findings, rules_by_id, fix_block):
    """Return new source where only blocks with findings were rewritten."""
    tree = ast.parse(source)
    lines = source.splitlines(keepends=True)
    for start, end, rids in reversed(_merged_spans(tree, findings)):
        block = "".join(lines[start - 1:end])
        new_block = fix_block(block, [rules_by_id[r] for r in sorted(rids)])
        lines[start - 1:end] = [new_block.rstrip("\n") + "\n"]
    new_source = "".join(lines)
    sdks = {rules_by_id[f.rule_id]["sdk"] for f in findings}
    return _add_setup(new_source, sdks)


def make_diff(old, new, name):
    return "".join(
        difflib.unified_diff(
            old.splitlines(keepends=True),
            new.splitlines(keepends=True),
            fromfile=f"a/{name}",
            tofile=f"b/{name}",
        )
      )
