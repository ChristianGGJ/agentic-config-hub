"""Acceptance check for HUB-ARC-826 (paradigm-convergence W2, amendment A-W2-3). Exit 0 only when A1..A4 hold.

Usage: py planning/paradigm-convergence/checks/HUB-ARC-826.py [--json]
Reads context/spawn-contract.md; runs tests.test_stale_rules and validate_repo.py. Nothing is written.
"""
import argparse
import json
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CONTRACT = os.path.join(ROOT, "context", "spawn-contract.md")
BASE = os.path.join(ROOT, "planning", "paradigm-convergence", "baseline-w2c", "context", "spawn-contract.md")
NEEDED = ["names the child as its runner", "names the parent as its runner", "does not wait for it",
          "lists it in `checks_run`", "D-OBS-1", "a script or tool"]


def read(path):
    return open(path, encoding="utf-8").read().replace("\r\n", "\n")


def non_ascii(path):
    return set(ln for ln in read(path).split("\n") if any(ord(ch) > 127 for ch in ln))


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    return subprocess.call(cmd, cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    c = read(CONTRACT)
    m = re.search(r"^4\. (.*?)(?=^5\. )", c, re.M | re.S)
    s4 = " ".join(m.group(1).split()) if m else ""
    miss = [n for n in NEEDED if n not in s4]
    res = [("A1", not miss, "step 4 names both runners, the default, D-OBS-1 and the parent-run dispatch (missing: %s)" % (miss or "none"))]
    # 1.4.1 or later (W3 raised it to 1.5.0): the 1.4.1 row exists and the frontmatter equals the newest log row
    fm = re.search(r'^version: "(\d+\.\d+\.\d+)"$', c, re.M)
    top = re.search(r"^\| (\d+\.\d+\.\d+) \| \d{4}-", c, re.M)
    res.append(("A2", fm is not None and top is not None and fm.group(1) == top.group(1)
                and tuple(int(x) for x in fm.group(1).split(".")) >= (1, 4, 1)
                and re.search(r"^\| 1\.4\.1 \| ", c, re.M) is not None,
                "frontmatter equals the newest Change Log row, at 1.4.1 or later; the 1.4.1 row exists"))
    t = run([sys.executable, "-B", "-m", "unittest", "tests.test_stale_rules"])
    res.append(("A3", non_ascii(CONTRACT) <= non_ascii(BASE) and t == 0, "no new non-ASCII line; tests.test_stale_rules green (%d)" % t))
    v = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "validate_repo.py")])
    res.append(("A4", v == 0, "validate_repo.py exit 0 (%d)" % v))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-ARC-826", "pass": ok,
                          "rows": [{"id": i, "pass": p, "what": w} for i, p, w in res]}, indent=1))
    else:
        for i, p, w in res:
            print("%s %s - %s" % (i, "PASS" if p else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
