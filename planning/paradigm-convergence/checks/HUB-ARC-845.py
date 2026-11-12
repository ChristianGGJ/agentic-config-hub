"""Acceptance check for HUB-ARC-845 (paradigm-convergence W4, amendment A-W4-2). Exit 0 only when A1..A2 hold.

Usage: py planning/paradigm-convergence/checks/HUB-ARC-845.py [--json]
Imports checks/verify_return.py and calls outside_scope on fixed path lists. Nothing is written.
"""
import argparse
import importlib.util
import json
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CK = os.path.join(ROOT, "planning", "paradigm-convergence", "checks")
P = "planning/paradigm-convergence/"
ITEM = "HUB-SEC-843"
# path -> True when outside_scope must flag it for a return of ITEM (SEC842-01).
CASES = {
    P + "audits/HUB-SEC-843-report.md": False,
    P + "audits/HUB-SEC-843-snap-before.json": False,
    P + "audits/HUB-SEC-843-evidence-c2.md": True,
    P + "audits/HUB-AGT-843-asset-hashes.json": True,
    P + "audits/HUB-SEC-842-verdict.md": True,
    P + "audits/HUB-SEC-8430-report.md": True,
    P + "manifest-w4.md": True,
    P + "manifest.md": True,
    P + "handoff-w4.md": True,
    P + "checks/HUB-X.py": True,
    P + "specs/HUB-X.md": True,
    P + "baseline-w4c/checks/verify_return.py": True,
    "skills/x/SKILL.md": True,
    "skills/x/__pycache__/y.pyc": False,
}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    res = []
    try:
        spec = importlib.util.spec_from_file_location("verify_return", os.path.join(CK, "verify_return.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        # A-W4-3: exact names; the snapshot is passed and sha-checked, a cycle suffix must match.
        out = set(mod.outside_scope(list(CASES), [], ITEM, P + "audits/HUB-SEC-843-snap-before.json"))
        wrong = [k for k, v in CASES.items() if (k in out) != v]
        scoped = mod.outside_scope(["skills/x/SKILL.md"], ["skills/x/SKILL.md"], ITEM, None) == []
        src = open(os.path.join(CK, "verify_return.py"), encoding="utf-8").read()
        wired = "outside_scope(touched, a.scope, a.item, a.snapshot, a.suffix)" in src
        a1 = not wrong and scoped and wired
        detail = "wrong: %s; scope path exempt %s; main passes the item %s" % (wrong, scoped, wired)
    except Exception as exc:  # noqa: BLE001 - any failure to import or call is a FAIL row
        a1, detail = False, "error: %s" % exc
    res.append(("A1", a1, "SEC842-01: only audits/<ITEM>-* is the parent's; manifests, other audits, checks, specs, baselines flagged (%s)" % detail))
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    py = [sys.executable, "-I", "-B"]
    c843 = subprocess.call(py + [os.path.join(CK, "HUB-ARC-843.py")], cwd=ROOT, env=env,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    lint = subprocess.call(py + [os.path.join(ROOT, "scripts", "script_contract_linter.py"),
                                 os.path.join(CK, "verify_return.py"), os.path.abspath(__file__), "--strict"],
                           cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    res.append(("A2", c843 == 0 and lint == 0, "guard: HUB-ARC-843.py exit %d; linter --strict exit %d" % (c843, lint)))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-ARC-845", "pass": ok,
                          "rows": [{"id": i, "pass": q, "what": w} for i, q, w in res]}, indent=1))
    else:
        for i, q, w in res:
            print("%s %s - %s" % (i, "PASS" if q else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
