"""Acceptance check for HUB-ARC-811 (paradigm-convergence W1). Exit 0 only when A1..A8 hold.

Usage: py planning/paradigm-convergence/checks/HUB-ARC-811.py [--json]
Reads only; writes nothing.
"""
import argparse
import json
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SC = os.path.join(ROOT, "context", "spawn-contract.md")
AG = os.path.join(ROOT, "AGENTS.md")


def section(text, num):
    m = re.search(r"^## %d\. .*?\n(.*?)(?=^## |\Z)" % num, text, re.M | re.S)
    return m.group(1) if m else ""


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    return subprocess.call(cmd, cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    raw = open(SC, "rb").read()
    t = re.sub(r"<!--.*?-->", "", raw.decode("utf-8").replace("\r\n", "\n"), flags=re.S)
    ag = open(AG, encoding="utf-8").read()
    s5, s6, s7, s3 = section(t, 5), section(t, 6), section(t, 7), section(t, 3)
    res = []
    s9 = [ln for ln in s5.splitlines() if ln.startswith("| S9 |")]
    res.append(("A1", bool(s9) and "finding" in s9[0].lower() and "grant" in s9[0].lower(),
                "section 5 has S9: a finding never widens a grant"))
    esc = [ln for ln in s6.splitlines() if ln.startswith("| `escalation_trigger` |")]
    need = ["scope", "irreversible", "security", "budget", "external", "residual risk", "delivery",
            "outside the grant", "red line", "ambiguous", "contradiction"]
    res.append(("A2", bool(esc) and all(n in esc[0].lower() for n in need) and "closed" in esc[0].lower(),
                "section 6 escalation_trigger is a closed list with the eleven triggers"))
    low7 = " ".join(s7.lower().split())
    sent7 = re.split(r"(?<=[.;])\s+", low7)
    res.append(("A3", any("sha256 of every file it audited" in x for x in sent7)
                and any("stale" in x and "re-audited" in x for x in sent7),
                "section 7: verdict lists audited sha256; parent compares; mismatch = stale verdict"))
    co = re.search(r"\*\*checking order\.\*\*(.*?)(?:\n\n|$)", s7.lower(), re.S)
    res.append(("A4", co is not None and "before verification" in " ".join(co.group(1).split())
                and "every byte unchanged" in " ".join(co.group(1).split()),
                "section 7 states the checking order (generate before verify; later checks byte-neutral)"))
    res.append(("A5", "S1-S8" not in t and "S1-S8" not in ag and "S1-S9" in s3 and "S1-S9" in ag,
                "S1-S8 replaced by S1-S9 in section 3 and AGENTS.md"))
    res.append(("A6", re.search(r"^\| 1\.2\.0 \| 2026-11-08 \|", t, re.M) is not None and "original request" in s3.lower(),
                "Change Log 1.2.0; section 3 element 6 names the original request"))
    res.append(("A7", all(b < 128 for b in raw),
                "spawn-contract.md ASCII"))
    code_t = run([sys.executable, "-B", "-m", "unittest", "tests.test_subagent_briefing"])
    code_v = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "validate_repo.py")])
    res.append(("A8", code_t == 0 and code_v == 0,
                "briefing suite (%d) and validate_repo.py (%d) green" % (code_t, code_v)))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-ARC-811", "pass": ok,
                          "rows": [{"id": i, "pass": p, "what": w} for i, p, w in res]}, indent=1))
    else:
        for i, p, w in res:
            print("%s %s - %s" % (i, "PASS" if p else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
