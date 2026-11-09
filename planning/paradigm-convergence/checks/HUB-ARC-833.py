"""Acceptance check for HUB-ARC-833 (paradigm-convergence W3, amendment A-W3-1). Exit 0 only when A1..A5 hold.

Usage: py planning/paradigm-convergence/checks/HUB-ARC-833.py [--json]
Reads the contract, AGENTS.md, the HUB-ARC-832 spec and manifest-w3.md; runs tests.test_stale_rules and
validate_repo.py. Nothing is written.
"""
import argparse
import json
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PC = os.path.join(ROOT, "planning", "paradigm-convergence")
BASE = os.path.join(PC, "baseline-w3b")


def read(rel, base=False):
    return open(os.path.join(BASE if base else ROOT, rel), encoding="utf-8").read().replace("\r\n", "\n")


def flat(text):
    return " ".join(text.split())


def non_ascii(text):
    return set(ln for ln in text.split("\n") if any(ord(ch) > 127 for ch in ln))


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    return subprocess.call(cmd, cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    c = read("context/spawn-contract.md")
    a = flat(read("AGENTS.md"))
    m5 = re.search(r"^5\. (.*?)(?=^\*\*Checking order)", c, re.M | re.S)
    s5 = flat(m5.group(1)) if m5 else ""
    m11 = re.search(r"^## 11\. Work classes.*?(?=^## )", c, re.M | re.S)
    s11 = flat(m11.group(0)) if m11 else ""
    res = [("A1", "class S" in s5 and "D-4" in s5 and "class S" in a and "D-4" in a,
            "step 5 and AGENTS.md carry the class S exception (D-4)")]
    res.append(("A2", "orchestrator owns is never class S" in s11, "section 11: an item the orchestrator owns is never class S"))
    srow = next((flat(ln) for ln in c.split("\n") if ln.startswith("| **S** |")), "")
    res.append(("A3", "sections 0 to 3" in srow and "builder" in srow and "sections 0, 1 and 3" not in flat(c),
                "S row: sections 0 to 3 and the builder's briefing; the old wording is gone"))
    spec = read("planning/paradigm-convergence/specs/HUB-ARC-832.md")
    # only the success_predicate (section 1); the approved item rows stay as the record (DV-W3-1)
    m1 = re.search(r"^## 1\. Objective and exit condition.*?(?=^## )", read("planning/paradigm-convergence/manifest-w3.md"), re.M | re.S)
    man = flat(m1.group(0)) if m1 else ""
    res.append(("A4", re.search(r"^\| Work class \| [SMLI]", spec, re.M) is not None
                and "an S item never closes without a second-party acceptance run" not in man,
                "HUB-ARC-832 has a Work class row; the success_predicate no longer claims tests prove closure"))
    fm = re.search(r'^version: "(\d+\.\d+\.\d+)"$', c, re.M)
    top = re.search(r"^\| (\d+\.\d+\.\d+) \| \d{4}-", c, re.M)
    t = run([sys.executable, "-B", "-m", "unittest", "tests.test_stale_rules"])
    v = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "validate_repo.py")])
    ok5 = (fm is not None and top is not None and fm.group(1) == top.group(1)
           and tuple(int(x) for x in fm.group(1).split(".")) >= (1, 5, 1)
           and re.search(r"^\| 1\.5\.1 \| ", c, re.M) is not None
           and non_ascii(c) <= non_ascii(read("context/spawn-contract.md", True))
           and non_ascii(read("AGENTS.md")) <= non_ascii(read("AGENTS.md", True)) and t == 0 and v == 0)
    res.append(("A5", ok5, "version >= 1.5.1 equals the newest log row; no new non-ASCII; stale rules %d; validate_repo %d" % (t, v)))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-ARC-833", "pass": ok,
                          "rows": [{"id": i, "pass": p, "what": w} for i, p, w in res]}, indent=1))
    else:
        for i, p, w in res:
            print("%s %s - %s" % (i, "PASS" if p else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
