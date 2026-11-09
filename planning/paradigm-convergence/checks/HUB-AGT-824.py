"""Acceptance check for HUB-AGT-824 (paradigm-convergence W2, amendment A-W2-3). Exit 0 only when A1..A5 hold.

Usage: py planning/paradigm-convergence/checks/HUB-AGT-824.py [--child] [--json]
--child skips A5 (validate_repo.py depends on the registration the parent recompiles; D-ESC-1).
Compares each file line by line with planning/paradigm-convergence/baseline-w2c/. Nothing is written.
"""
import argparse
import json
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PC = os.path.join(ROOT, "planning", "paradigm-convergence")
TPL = "templates/work-item-spec.md"
TOOL = "agents/cs-tooling-engineer.md"
LOOP = os.path.join(ROOT, "skills", "agentic-system-architect", "scripts", "loop_auditor.py")
OLD = "when the spec names an observation, the child runs it on the real input itself"


def lines(rel, base=False):
    path = os.path.join(PC, "baseline-w2c", rel) if base else os.path.join(ROOT, rel)
    # W3 (gate 3, HUB-AGT-831) adds the Work class and Delegation reason header rows; dropped from both sides
    return [ln for ln in open(path, encoding="utf-8").read().replace("\r\n", "\n").split("\n")
            if not ln.startswith(("| Work class | ", "| Delegation reason | "))]


def changed(rel):
    cur, old = lines(rel), lines(rel, True)
    if len(cur) != len(old):
        return None
    return [i for i, (a, b) in enumerate(zip(cur, old)) if a != b]


def non_ascii(rel, base=False):
    return set(ln for ln in lines(rel, base) if any(ord(ch) > 127 for ch in ln))


def frontmatter(rel, base=False):
    m = re.match(r"---\n(.*?)\n---\n", "\n".join(lines(rel, base)), re.S)
    return m.group(1) if m else None


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    return subprocess.call(cmd, cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--child", action="store_true", help="skip the registration-dependent row (A5)")
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    res = []
    ct = changed(TPL)
    row = lines(TPL)[ct[0]] if ct else ""
    res.append(("A1", ct is not None and len(ct) == 1 and row.startswith("| Observation |")
                and "`child`" in row and "`parent (dispatch)`" in row and "runner" in row,
                "template: only the Observation row changed, and it names its runner (child / parent (dispatch))"))
    cl = changed(TOOL)
    sp = lines(TOOL)[cl[0]] if cl else ""
    res.append(("A2", cl is not None and len(cl) == 1 and sp.startswith("| `success_predicate` |")
                and "assigns the observation to the child" in sp and "checks_run" in sp and "D-OBS-1" in sp
                and OLD not in sp,
                "tooling engineer: only the success_predicate row changed; it applies D-OBS-1 when the spec assigns the observation to the child"))
    lt = run([sys.executable, "-I", LOOP, os.path.join(ROOT, TOOL), "--min-score", "90"])
    res.append(("A3", lt == 0 and frontmatter(TOOL) == frontmatter(TOOL, True)
                and non_ascii(TOOL) <= non_ascii(TOOL, True) and non_ascii(TPL) <= non_ascii(TPL, True),
                "loop_auditor >= 90 (%d); frontmatter unchanged; no new non-ASCII line" % lt))
    codes = [run([sys.executable, "-I", os.path.join(PC, "checks", "HUB-AGT-%s.py" % n), "--child"]) for n in ("821", "822", "823")]
    res.append(("A4", codes == [0, 0, 0], "earlier checks still pass: HUB-AGT-821/822/823 --child %s" % codes))
    if args.child:
        res.append(("A5", True, "skipped in --child mode"))
    else:
        v = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "validate_repo.py")])
        res.append(("A5", v == 0, "validate_repo.py exit 0 (%d)" % v))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-AGT-824", "pass": ok,
                          "rows": [{"id": i, "pass": p, "what": w} for i, p, w in res]}, indent=1))
    else:
        for i, p, w in res:
            print("%s %s - %s" % (i, "PASS" if p else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
