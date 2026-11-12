"""Acceptance check for HUB-ARC-846 (paradigm-convergence W4, amendment A-W4-3). Exit 0 only when A1..A5 hold.

Usage: py planning/paradigm-convergence/checks/HUB-ARC-846.py [--json]
Imports checks/verify_return.py and calls its functions on fixed inputs; writes only a temporary file
outside the repository. Nothing in the repository is written.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CK = os.path.join(ROOT, "planning", "paradigm-convergence", "checks")
P = "planning/paradigm-convergence/"
ITEM = "HUB-SEC-844"
SNAPF = P + "audits/HUB-SEC-844-snap-before.json"
# path -> True when outside_scope must flag it (SEC843-01, SEC843-02).
CASES = {
    SNAPF: False,
    P + "audits/HUB-SEC-844-report.md": False,
    P + "audits/HUB-SEC-844-evidence.md": False,
    P + "audits/HUB-SEC-844-evidence-c2.md": True,
    P + "audits/HUB-SEC-844-red.txt": True,
    P + "audits/HUB-SEC-844-verdict.md": True,
    P + "audits/HUB-SEC-844-brief.md": True,
    P + "audits/HUB-SEC-844-other-snap.json": True,
    P + "audits/HUB-AGT-843-asset-hashes.json": True,
    P + "manifest-w4.md": True,
    P + "checks/HUB-X.py": True,
    P + "checks/x__pycache__y.md": True,
    P + "checks/__pycache__/notes.md": True,
    P + "checks/__pycache__/verify_return.cpython-312.pyc": False,
    "skills/x/SKILL.md": True,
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
        src = open(os.path.join(CK, "verify_return.py"), encoding="utf-8").read()
        out = set(mod.outside_scope(list(CASES), [], ITEM, SNAPF, ""))
        wrong = [k for k, v in CASES.items() if (k in out) != v]
        sfx = mod.outside_scope([P + "audits/HUB-SEC-844-evidence-c2.md", P + "audits/HUB-SEC-844-report-c2.md"],
                                [], ITEM, SNAPF, "-c2") == []
        res.append(("A1", not wrong and sfx, "SEC843-01/02: exact-name exemption (wrong: %s; suffix names exempt %s)" % (wrong, sfx)))
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".json")
        tmp.write(b'{"head": "x"}')
        tmp.close()
        good = hashlib.sha256(b'{"head": "x"}').hexdigest()
        a2 = (mod.snapshot_ok(tmp.name, good) and not mod.snapshot_ok(tmp.name, "0" * 64)
              and not mod.snapshot_ok(tmp.name + ".missing", good)
              and '"--snapshot-sha256", required=True' in src and "if not snapshot_ok(" in src)
        os.unlink(tmp.name)
        res.append(("A2", a2, "SEC843-01: a required --snapshot-sha256; a mismatch or a missing file refuses before anything else"))
        code, outp = mod.run([sys.executable, "-c", "import os; print(os.environ.get('PYTHONPYCACHEPREFIX', ''))"])
        pref = outp.strip()
        a3 = (code == 0 and bool(pref) and not os.path.abspath(pref).startswith(ROOT)
              and (not os.path.exists(pref) or not os.listdir(pref)))
        res.append(("A3", a3, "SEC843-02: every command runs with PYTHONPYCACHEPREFIX outside the repository (%s)" % pref))
        a4 = '"--expect-phase", str(a.phase)' in src and 'ap.add_argument("--phase"' in src
        res.append(("A4", a4, "SEC843-03: --phase is passed to the envelope validator"))
    except Exception as exc:  # noqa: BLE001 - any failure to import or call is a FAIL row
        res.append(("A1", False, "error: %s" % exc))
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    py = [sys.executable, "-I", "-B"]
    rc = [subprocess.call(py + [os.path.join(CK, c)], cwd=ROOT, env=env, stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL) for c in ("HUB-ARC-843.py", "HUB-ARC-845.py")]
    lint = subprocess.call(py + [os.path.join(ROOT, "scripts", "script_contract_linter.py"),
                                 os.path.join(CK, "verify_return.py"), os.path.abspath(__file__), "--strict"],
                           cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    res.append(("A5", rc == [0, 0] and lint == 0, "guard: HUB-ARC-843.py and HUB-ARC-845.py exit %s; linter --strict exit %d" % (rc, lint)))
    ok = all(r[1] for r in res) and len(res) == 5
    if args.json:
        print(json.dumps({"work_item": "HUB-ARC-846", "pass": ok,
                          "rows": [{"id": i, "pass": q, "what": w} for i, q, w in res]}, indent=1))
    else:
        for i, q, w in res:
            print("%s %s - %s" % (i, "PASS" if q else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
