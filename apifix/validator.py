"""Reject bad patches: syntax, old call gone, then repo tests."""
import ast
import subprocess

from .scanner import scan_source


def check_patch(new_source, name, rules):
    try:
        ast.parse(new_source)
    except SyntaxError as e:
        return False, f"syntax error: {e}"
    if scan_source(new_source, name, rules):
        return False, "deprecated call still present"
    return True, "ok"


def run_tests(repo, cmd="pytest -x -q"):
    r = subprocess.run(cmd.split(), cwd=repo, capture_output=True, text=True)
    return r.returncode == 0, (r.stdout + r.stderr)[-2000:]
