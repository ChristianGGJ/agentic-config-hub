"""Acceptance check for HUB-TLG-832 (paradigm-convergence W3, amendment A-W3-1). Exit 0 only when A1..A4 hold.

Usage: py planning/paradigm-convergence/checks/HUB-TLG-832.py [--child] [--json]
--child runs A3 tolerating only the registration-drift test and skips A4 (D-ESC-1).
Probes run the real builder on temporary copies of a real spec; nothing in the repo is written.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PC = os.path.join(ROOT, "planning", "paradigm-convergence")
BUILDER = os.path.join(ROOT, "skills", "subagent-briefing", "scripts", "spawn_brief_builder.py")
SPEC_SRC = os.path.join(PC, "specs", "HUB-AGT-831.md")
TEST = os.path.join(ROOT, "tests", "test_subagent_briefing.py")
BASE_TEST = os.path.join(PC, "baseline-w3b", "tests", "test_subagent_briefing.py")
NL = chr(10)
FENCE = chr(96) * 3


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
    return p.returncode, p.stdout.decode("utf-8", "replace")


def put(path, text):
    with open(path, "w", encoding="utf-8", newline=NL) as fh:
        fh.write(text)


def build(spec):
    return run([sys.executable, "-B", BUILDER, "--parent", "cs-agentic-system-architect", "--role", "cs-agent-designer",
                "--work-item", "HUB-AGT-831", "--spec", spec, "--phase", "4",
                "--paths", "agents/cs-agentic-system-architect.md", "--task", "probe"])[0]


def tests_of(path):
    return set(re.findall(r"^\s+def (test_\w+)", open(path, encoding="utf-8").read(), re.M)) if os.path.isfile(path) else set()


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--child", action="store_true", help="tolerate only registration drift in A3; skip A4")
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    spec = open(SPEC_SRC, encoding="utf-8").read().replace(chr(13) + NL, NL)
    s = re.sub(r"^\| Work class \|.*$", "| Work class | S (reversible, one lane, no high-risk item) |", spec, count=1, flags=re.M)
    block = re.search(r"\*\*Acceptance command\*\*[^\n]*\n\n" + FENCE + r"bash\n.*?\n" + FENCE + r"\n", s, re.S)
    head = "**Acceptance command** (the parent re-runs this, never the child's own list):" + NL + NL
    variants = {
        "label_only": (s.replace(block.group(0), head) if block else s, 2),
        "empty_block": (s.replace(block.group(0), head + FENCE + "bash" + NL + NL + FENCE + NL) if block else s, 2),
        "placeholder": (s.replace(block.group(0), head + FENCE + "bash" + NL + "<one command, run from the repository root>" + NL + FENCE + NL) if block else s, 2),
        "real": (s, 0),
        "l_unchanged": (spec, 0),
    }
    tmp = tempfile.mkdtemp(prefix="tlg832-")
    try:
        got = {}
        for name, (text, want) in variants.items():
            path = os.path.join(tmp, name + ".md")
            put(path, text)
            got[name] = build(path)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    wrong = [n for n, (_, want) in variants.items() if got[n] != want]
    res = [("A1", block is not None and not wrong, "class S acceptance rules on fixtures (wrong: %s; codes %s)" % (wrong or "none", got))]
    old, new = tests_of(BASE_TEST), tests_of(TEST)
    code_l, out_l = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "script_contract_linter.py"), BUILDER, TEST, "--strict"])
    findings = [ln for ln in out_l.splitlines() if ln.strip().startswith(("ERROR", "WARNI"))]
    res.append(("A2", old <= new and len(new - old) >= 3 and code_l == 0 and not findings,
                "%d new tests; none removed: %s; linter (%d, %d)" % (len(new - old), old <= new, code_l, len(findings))))
    code_u, out_u = run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"])
    failed = re.findall(r"^(?:FAIL|ERROR): (\S+) \(", out_u, re.M)
    others = [f for f in failed if f != "test_real_tree_has_no_drift"]
    res.append(("A3", code_u == 0 or (args.child and failed and not others),
                "full suite green%s (failures outside it: %d)" % (" except registration drift" if args.child else "", len(others))))
    if args.child:
        res.append(("A4", True, "skipped in --child mode"))
    else:
        code_v, _ = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "validate_repo.py")])
        res.append(("A4", code_v == 0, "validate_repo.py exit 0 (%d)" % code_v))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-TLG-832", "pass": ok,
                          "rows": [{"id": i, "pass": p, "what": w} for i, p, w in res]}, indent=1))
    else:
        for i, p, w in res:
            print("%s %s - %s" % (i, "PASS" if p else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
