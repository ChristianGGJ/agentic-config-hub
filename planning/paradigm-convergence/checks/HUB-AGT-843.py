"""Acceptance check for HUB-AGT-843 (paradigm-convergence W4, amendment A-W4-1). Exit 0 only when A1..A7 hold.

Usage: py planning/paradigm-convergence/checks/HUB-AGT-843.py [--child] [--json]
--child skips A7 (validate_repo.py depends on the registration the parent recompiles; D-ESC-1).
Compares with planning/paradigm-convergence/baseline-w4b/. Nothing is written.
"""
import argparse
import json
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PC = os.path.join(ROOT, "planning", "paradigm-convergence")
CK = os.path.join(PC, "checks")
AS = "skills/agentic-system-architect/assets/"
WC = AS + "work-classes-pack-template.md"
OE = AS + "operating-envelope-template.md"
HO = AS + "ecosystem-handoff-template.md"
WF = "workflows/design-ecosystem.md"
CMD = "commands/scaffold-ecosystem.md"
SCOPE = (WC, OE, HO, WF, CMD)
# SEC841-03: the section 11 clauses that stop self-classification and class lowering.
CLAUSES = ("never lowers", "orchestrator owns is never class S", "words of record", "never decide a class",
           "inline manifest")


def flat(rel, base=False):
    path = os.path.join(PC, "baseline-w4b", rel.replace(AS, "assets/")) if base else os.path.join(ROOT, rel)
    if not os.path.exists(path):
        return ""
    return " ".join(open(path, "rb").read().decode("utf-8", "replace").split())


def lines(rel, base=False):
    path = os.path.join(PC, "baseline-w4b", rel.replace(AS, "assets/")) if base else os.path.join(ROOT, rel)
    return open(path, "rb").read().decode("utf-8", "replace").replace("\r\n", "\n").split("\n")


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run(cmd, cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return p.returncode, p.stdout.decode("utf-8", "replace")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--child", action="store_true", help="skip the registration-dependent row (A7)")
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    py = [sys.executable, "-I", "-B"]
    c841, o841 = run(py + [os.path.join(CK, "HUB-AGT-841.py"), "--child"])
    res = [("A1", c841 == 0, "SEC841-01: widened HUB-AGT-841.py --child exit %d (contract resume test; templates complete, ASCII, only __NAME__)"
            % c841)]
    wc = flat(WC)
    miss = [c for c in CLAUSES if c not in wc]
    res.append(("A2", not miss, "SEC841-03: work-classes template carries the section 11 guards (missing: %s)" % miss))
    oe = flat(OE)
    res.append(("A3", "clearly safe" not in oe and "Minimal-risk condition" in oe,
                "SEC841-04: no discretionary escape ('clearly safe') from the minimal-risk condition"))
    res.append(("A4", "PASS_WITH_RISKS" in flat(HO), "SEC841-11: handoff ledger verdict column offers PASS_WITH_RISKS"))
    c842, _ = run(py + [os.path.join(CK, "HUB-AGT-842.py"), "--child"])
    res.append(("A5", c842 == 0, "SEC841-02: widened HUB-AGT-842.py --child exit %d (no git write verb anywhere; step flags frozen; hitl PASS)"
                % c842))
    hl = [ln for ln in lines(CMD) if "hitl_gate_validator.py" in ln and "python" in ln]
    c = flat(CMD)
    a6 = bool(hl) and all("--json" in ln for ln in hl) and "result" in c
    na = [r for r in SCOPE if set(l for l in lines(r) if any(ord(ch) > 127 for ch in l))
          - set(l for l in lines(r, True) if any(ord(ch) > 127 for ch in l))]
    res.append(("A6", a6 and not na, "SEC841-13: command runs the validator with --json and says to read result; no new non-ASCII line (%s)" % na))
    if args.child:
        res.append(("A7", True, "skipped in --child mode"))
    else:
        v, _ = run(py + [os.path.join(ROOT, "scripts", "validate_repo.py")])
        res.append(("A7", v == 0, "validate_repo.py exit 0 (%d)" % v))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-AGT-843", "pass": ok,
                          "rows": [{"id": i, "pass": q, "what": w} for i, q, w in res]}, indent=1))
    else:
        for i, q, w in res:
            print("%s %s - %s" % (i, "PASS" if q else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
