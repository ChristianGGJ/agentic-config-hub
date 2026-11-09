"""Acceptance check for HUB-ARC-824 (paradigm-convergence W2, amendment A-W2-2). Exit 0 only when A1..A7 hold.

Usage: py planning/paradigm-convergence/checks/HUB-ARC-824.py [--json]
Reads the contract, the standard and the W2 specs; runs tests.test_stale_rules and validate_repo.py.
Nothing in the repository is written.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PC = os.path.join(ROOT, "planning", "paradigm-convergence")
CONTRACT = os.path.join(ROOT, "context", "spawn-contract.md")
STANDARD = os.path.join(ROOT, "standards", "spec-lifecycle.md")
BASE = os.path.join(PC, "baseline-w2b")


def flat(text):
    return " ".join(re.sub(r"<!--.*?-->", "", text, flags=re.S).split())


def read(path):
    return open(path, encoding="utf-8").read().replace("\r\n", "\n")


def step(text, n):
    m = re.search(r"^%d\. (.*?)(?=^\d\. |^\*\*Checking order)" % n, text, re.M | re.S)
    return flat(m.group(1)) if m else ""


def non_ascii(path):
    return set(ln for ln in open(path, "rb").read().splitlines() if any(b > 127 for b in ln))


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    return subprocess.call(cmd, cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def closure_ok(path):
    text = read(path)
    m0 = re.search(r"^## 0\. Original request\n(.*?)(?=^## )", text, re.M | re.S)
    m7 = re.search(r"^## 7\. Closure\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m0 or not m7:
        return False
    sids = re.findall(r"^\| (S\d+) \|", m0.group(1), re.M)
    rows = dict(re.findall(r"^\| (S\d+) \| ([^|]+) \|", m7.group(1), re.M))
    return bool(sids) and all(s in rows and rows[s].strip() not in ("", "-") and "<" not in rows[s] for s in sids)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    c = read(CONTRACT)
    s = read(STANDARD)
    res = []
    s4 = step(c, 4)
    res.append(("A1", "checks_run" in s4 and "D-OBS-1" in s4 and "re-runs it" in s4,
                "contract step 4: the writing child runs the observation and lists it in checks_run; the parent re-runs it (D-OBS-1)"))
    s5 = step(c, 5)
    res.append(("A2", "NOT PROVIDED" in s5 and "-evidence.md" in s5 and "D-HASH-1" in s5 and "never into the stored verdict" in s5,
                "contract step 5: NOT PROVIDED hashes go to the evidence file, never into the stored verdict (D-HASH-1)"))
    # 1.4.0 or later (A-W2-3 raised it to 1.4.1, W3 to 1.5.0); the frontmatter equals the newest log row
    fm = re.search(r'^version: "(1\.(?:4|[5-9])\.\d+)"$', c, re.M)
    top = re.search(r"^\| (\d+\.\d+\.\d+) \| \d{4}-", c, re.M)
    res.append(("A3", fm is not None and top is not None and fm.group(1) == top.group(1)
                and re.search(r"^\| 1\.4\.0 \| ", c, re.M) is not None,
                "contract frontmatter version (1.4.x) equals the newest Change Log row; the 1.4.0 row exists"))
    done_row = next((flat(ln) for ln in s.splitlines() if ln.startswith("| **done** |")), "")
    closed_row = next((flat(ln) for ln in s.splitlines() if ln.startswith("| **closed** |")), "")
    res.append(("A4", "section 7" in done_row and "verdict" in closed_row and "D-CLOSE-1" in flat(s)
                and "reads every section 7" in flat(s) and re.search(r"^\| 1\.1\.0 \| ", s, re.M) is not None,
                "standard: done carries section 7, closed follows the verdict, the final verdict reads every section 7 (D-CLOSE-1), 1.1.0"))
    base_c = os.path.join(BASE, "context", "spawn-contract.md")
    base_s = os.path.join(BASE, "standards", "spec-lifecycle.md")
    t = run([sys.executable, "-B", "-m", "unittest", "tests.test_stale_rules"])
    res.append(("A5", non_ascii(CONTRACT) <= non_ascii(base_c) and non_ascii(STANDARD) <= non_ascii(base_s) and t == 0,
                "no new non-ASCII line; tests.test_stale_rules green (%d)" % t))
    specs = [p for p in sorted(glob.glob(os.path.join(PC, "specs", "HUB-*-82*.md")))
             if os.path.basename(p) != "HUB-SEC-823.md"]
    bad = [os.path.basename(p) for p in specs if not closure_ok(p)]
    res.append(("A6", bool(specs) and not bad,
                "every W2 spec except HUB-SEC-823 has a section 7 row per S# (%d specs; missing: %s)" % (len(specs), ", ".join(bad) or "none")))
    v = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "validate_repo.py")])
    res.append(("A7", v == 0, "validate_repo.py exit 0 (%d)" % v))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-ARC-824", "pass": ok,
                          "rows": [{"id": i, "pass": p, "what": w} for i, p, w in res]}, indent=1))
    else:
        for i, p, w in res:
            print("%s %s - %s" % (i, "PASS" if p else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
