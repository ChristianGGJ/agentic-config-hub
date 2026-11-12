"""Acceptance check for HUB-ARC-843 (paradigm-convergence W4, amendment A-W4-1). Exit 0 only when A1..A4 hold.

Usage: py planning/paradigm-convergence/checks/HUB-ARC-843.py [--json]
Compares with planning/paradigm-convergence/baseline-w4b/. Nothing is written.
"""
import argparse
import importlib.util
import json
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PC = os.path.join(ROOT, "planning", "paradigm-convergence")
CK = os.path.join(PC, "checks")
STD = "standards/ecosystem-standard.md"
CLAUSES = ("never lowers one without the owner", "An item the orchestrator owns is never class S",
           "recorded in the words of record")
GIT_VERBS = ("git checkout", "git restore", "git reset", "git clean", "git revert", "git commit", "git push",
             "git stash")


def lf(path):
    if not os.path.exists(path):
        return ""
    return open(path, "rb").read().decode("utf-8", "replace").replace("\r\n", "\n")


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    return subprocess.call(cmd, cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    t, tb = lf(os.path.join(ROOT, STD)), lf(os.path.join(PC, "baseline-w4b", STD))
    s4 = " ".join(t.split("## 4. Work classes")[-1].split("## 5.")[0].split())
    head, _, tail = tb.partition("## 4. Work classes")
    restb = head + "## 5." + tail.partition("## 5.")[2]
    have = set(t.split("\n"))
    kept = all(ln in have for ln in restb.split("\n") if ln.strip())
    a1 = (all(c in s4 for c in CLAUSES) and "| 1.0.1 |" in t and "| 1.0.0 |" in t
          and all(ord(ch) < 128 for ch in t) and kept and bool(restb))
    res = [("A1", a1, "standard section 4 has the three class guards; Change Log 1.0.1; ASCII; lines outside section 4 kept")]
    a841, a842, t841 = lf(os.path.join(CK, "HUB-AGT-841.py")), lf(os.path.join(CK, "HUB-AGT-842.py")), lf(os.path.join(CK, "HUB-TLG-841.py"))
    src_ok = (all(x in a841 for x in ("not in the session", "diff", "session's reasoning"))
              and all(v in a842 for v in GIT_VERBS) and "HUB-AGT-843-asset-hashes.json" in t841)
    frozen843 = os.path.exists(os.path.join(PC, "audits", "HUB-AGT-843-asset-hashes.json"))
    py = [sys.executable, "-I", "-B"]
    r841 = run(py + [os.path.join(CK, "HUB-AGT-841.py"), "--child"])
    r842 = run(py + [os.path.join(CK, "HUB-AGT-842.py"), "--child"])
    power = frozen843 or (r841 == 1 and r842 == 1)
    res.append(("A2", src_ok and power, "widened rows present %s; detection: 841 exit %d, 842 exit %d before HUB-AGT-843, or 843 hashes frozen %s"
                % (src_ok, r841, r842, frozen843)))
    flags = None
    try:
        spec = importlib.util.spec_from_file_location("verify_return", os.path.join(CK, "verify_return.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        p = "planning/paradigm-convergence/"
        # A-W4-2 (SEC842-01): the signature takes the item; only audits/<item>-* stays the parent's.
        cases = {p + "checks/HUB-X.py": True, p + "specs/HUB-X.md": True, p + "baseline-w4b/checks/x.py": True,
                 p + "audits/HUB-X-report.md": False, p + "manifest-w4.md": True, p + "handoff-w4.md": True,
                 p + "audits/HUB-Y-report.md": True, "skills/x/SKILL.md": True}
        flags = {k: k in mod.outside_scope(list(cases), [], "HUB-X") for k in cases}
        a3 = (all(flags[k] == v for k, v in cases.items())
              and mod.outside_scope(["skills/x/SKILL.md"], ["skills/x/SKILL.md"], "HUB-X") == [])
    except Exception as exc:  # noqa: BLE001 - any failure to import or call is a FAIL row
        a3, flags = False, str(exc)
    res.append(("A3", a3, "verify_return.outside_scope flags checks/, specs/, baseline*/, manifests and other items' audits; exempts the item's own audits (%s)" % flags))
    a4 = run(py + [os.path.join(CK, "HUB-ARC-841.py")]) == 0 and "A1..A4" in lf(os.path.join(CK, "HUB-ARC-841.py")).split("\n")[0]
    res.append(("A4", a4, "HUB-ARC-841.py exit 0 and its docstring names A1..A4"))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-ARC-843", "pass": ok,
                          "rows": [{"id": i, "pass": q, "what": w} for i, q, w in res]}, indent=1))
    else:
        for i, q, w in res:
            print("%s %s - %s" % (i, "PASS" if q else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
