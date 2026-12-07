"""Command line entry point: python -m apifix.cli scan|fix <repo>"""
import argparse
import json
import time
from collections import defaultdict
from pathlib import Path

from .patcher import make_diff, patch_source
from .scanner import load_rules, scan_repo
from .validator import check_patch, run_tests


def main():
    ap = argparse.ArgumentParser(prog="apifix")
    ap.add_argument("cmd", choices=["scan", "fix"])
    ap.add_argument("repo")
    ap.add_argument("--rules", default="rules/openai_v1.json")
    ap.add_argument("--tests", action="store_true", help="run repo tests after fixing")
    a = ap.parse_args()

    rules = load_rules(a.rules)
    findings = scan_repo(a.repo, rules)
    print(f"{len(findings)} deprecated call(s) found")
    for f in findings:
        print(f"  {f.file}:{f.line}  [{f.rule_id}]")
    if a.cmd == "scan" or not findings:
        return

    from .fixer import fix_block

    rule_by_id = {r["id"]: r for r in rules}
    per_file = defaultdict(list)
    for f in findings:
        per_file[f.file].append(f)

    log = []
    for file, fs in per_file.items():
        src = Path(file).read_text()
        try:
            new = patch_source(src, fs, rule_by_id, fix_block)
            ok, why = check_patch(new, file, rules)
        except Exception as e:
            new, ok, why = src, False, f"error: {e}"
        log.append({"file": file, "ok": ok, "reason": why, "time": time.time()})
        print(f"{file}: {'PATCHED' if ok else 'REJECTED'} ({why})")
        if ok:
            print(make_diff(src, new, file))
            Path(file).write_text(new)

    if a.tests:
        try:
            ok, out = run_tests(a.repo)
        except FileNotFoundError:
            ok, out = False, "pytest is not installed"
        log.append({"tests_pass": ok})
        print("tests:", "PASS" if ok else "FAIL")
        if not ok:
            print(out)

    Path("apifix_log.json").write_text(json.dumps(log, indent=2))


if __name__ == "__main__":
    main()
