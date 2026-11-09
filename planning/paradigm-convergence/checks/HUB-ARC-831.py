"""Acceptance check for HUB-ARC-831 (paradigm-convergence W3). Exit 0 only when A1..A5 hold.

Usage: py planning/paradigm-convergence/checks/HUB-ARC-831.py [--json]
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
BASE = os.path.join(ROOT, "planning", "paradigm-convergence", "baseline-w3", "context", "spawn-contract.md")
HEADS = ["## 1. Who may spawn", "## 2. Depth is capped at one", "## 3. Every spawn carries a generated briefing",
         "## 4. The phase write model", "## 5. Rules every child obeys", "## 6. A child's exit conditions",
         "## 7. The parent verifies; it does not trust", "## 8. The return envelope",
         "## 9. The ledger has one writer", "## 10. When the briefing tooling is unavailable"]
A2 = ["**S**", "**M**", "**L**", "**IRREVERSIBLE**", "resume test", "when unclear", "higher class",
      "irreversible effects", "security", "contracts others consume", "concurrency", "delivery or environment",
      "no test would catch a regression"]
A3 = ["D-1", "D-2", "D-4", "second party", "inline manifest", "explicit reply", "per action"]
A4 = ["named reason", "lane ownership", "auditor independence", "disjoint files", "evidence budget", "context backstop"]


def read(path):
    return open(path, encoding="utf-8").read().replace("\r\n", "\n")


def flat(text):
    return " ".join(text.split())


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
    m = re.search(r"^## 11\. Work classes.*?(?=^## )", c, re.M | re.S)
    s11 = flat(m.group(0)) if m else ""
    pos = [c.find(h + "\n") for h in HEADS]
    ordered = all(p >= 0 for p in pos) and pos == sorted(pos) and m is not None and m.start() > pos[-1]
    res = [("A1", ordered, "section 11 follows section 10; sections 1-10 keep their headings and order")]
    miss2 = [k for k in A2 if k.lower() not in s11.lower()]
    res.append(("A2", m is not None and not miss2, "classes, resume test, six high-risk items, when unclear (missing: %s)" % (miss2 or "none")))
    miss3 = [k for k in A3 if k.lower() not in s11.lower()]
    res.append(("A3", m is not None and not miss3, "D-1 (a), D-2 (b), D-4, second party, per-action gate (missing: %s)" % (miss3 or "none")))
    miss4 = [k for k in A4 if k.lower() not in s11.lower()]
    res.append(("A4", m is not None and not miss4, "named delegation reasons (missing: %s)" % (miss4 or "none")))
    fm = re.search(r'^version: "(\d+\.\d+\.\d+)"$', c, re.M)
    top = re.search(r"^\| (\d+\.\d+\.\d+) \| \d{4}-", c, re.M)
    t = run([sys.executable, "-B", "-m", "unittest", "tests.test_stale_rules"])
    v = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "validate_repo.py")])
    # 1.5.0 or later (A-W3-1 raised it to 1.5.1): the 1.5.0 row exists and the frontmatter equals the newest log row
    ok5 = (fm is not None and top is not None and fm.group(1) == top.group(1)
           and tuple(int(x) for x in fm.group(1).split(".")) >= (1, 5, 0) and re.search(r"^\| 1\.5\.0 \| ", c, re.M) is not None
           and non_ascii(CONTRACT) <= non_ascii(BASE) and t == 0 and v == 0)
    res.append(("A5", ok5, "version 1.5.0 = newest log row; no new non-ASCII; stale rules %d; validate_repo %d" % (t, v)))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-ARC-831", "pass": ok,
                          "rows": [{"id": i, "pass": p, "what": w} for i, p, w in res]}, indent=1))
    else:
        for i, p, w in res:
            print("%s %s - %s" % (i, "PASS" if p else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
