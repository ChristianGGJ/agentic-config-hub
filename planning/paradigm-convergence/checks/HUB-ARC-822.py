"""Acceptance check for HUB-ARC-822 (paradigm-convergence W2). Exit 0 only when A1..A8 hold.

Usage: py planning/paradigm-convergence/checks/HUB-ARC-822.py [--json]
Reads only. HTML comments stripped; each phrase searched in its own row or paragraph.
"""
import argparse
import json
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SC = os.path.join(ROOT, "context", "spawn-contract.md")
STD = os.path.join(ROOT, "standards", "spec-lifecycle.md")


def flat(s):
    return " ".join(s.lower().split())


def section(text, num):
    m = re.search(r"^## %d\. .*?\n(.*?)(?=^## |\Z)" % num, text, re.M | re.S)
    return m.group(1) if m else ""


def row(sec, key):
    rows = [ln for ln in sec.splitlines() if ln.startswith("| `%s` |" % key)]
    return flat(rows[0]) if rows else ""


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    return subprocess.call(cmd, cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    raw = open(SC, "rb").read()
    t = re.sub(r"<!--.*?-->", "", raw.decode("utf-8").replace("\r\n", "\n"), flags=re.S)
    s6, s8 = section(t, 6), section(t, 8)
    res = []
    sp = row(s6, "success_predicate")
    res.append(("A1", all(w in sp for w in ("observation", "real input", "ledger", "exempt", "d-3")),
                "success_predicate row: an observation of a runnable artifact on real input, recorded in the ledger; exempt classes; D-3"))
    after_table = flat(s8.split("| `awaiting_human_order` |")[-1]) if "| `awaiting_human_order` |" in s8 else ""
    res.append(("A2", "never declares `success_predicate`" in after_table and "deviations" in after_table and "fail" in after_table
                and "escalation_trigger" in after_table,
                "section 8: a non-empty deviations list or a FAIL row never declares success_predicate (IMP-24)"))
    esc = row(s6, "escalation_trigger")
    res.append(("A3", "fires first" in esc and "for which `success_predicate` fired" in esc
                and "the stricter wins" not in esc and "completed deliverable" not in esc,
                "C1 wording: the threshold that fires first; a deliverable for which success_predicate fired"))
    res.append(("A4", re.search(r"^\| 1\.3\.0 \| 2026-11-08 \|", t, re.M) is not None
                and re.search(r"^\| 1\.3\.1 \| 2026-11-08 \|", t, re.M) is not None, "Change Log 1.3.0 and 1.3.1"))
    s7f = flat(section(t, 7))
    res.append(("A8", "declares the exit condition that stopped the work" in after_table
                and "complete while a fail row or a deviation remains" in esc
                and "observation column" in s7f and "exempt: <class>" in s7f,
                "r2 (A-W2-1): section 8 names the condition that stopped the work; that case is on the closed list; section 7 step 4 records the observation"))
    std = flat(open(STD, encoding="utf-8").read()) if os.path.isfile(STD) else ""
    res.append(("A5", all(w in std for w in ("open", "approved", "closed", "exited", "section 7", "purge", "planning/")),
                "standards/spec-lifecycle.md: open -> approved -> closed -> exited, section 7, the D-5 purge rule"))
    std_raw = open(STD, "rb").read() if os.path.isfile(STD) else b"x\xff"
    res.append(("A6", all(b < 128 for b in raw) and all(b < 128 for b in std_raw), "both files ASCII"))
    code_t = run([sys.executable, "-B", "-m", "unittest", "tests.test_subagent_briefing", "tests.test_stale_rules"])
    code_c = run([sys.executable, "-I", os.path.join(ROOT, "planning", "paradigm-convergence", "checks", "HUB-ARC-811.py")])
    res.append(("A7", code_t == 0 and code_c == 0, "briefing and stale-rule suites green (%d); W1 contract check still passes (%d)" % (code_t, code_c)))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-ARC-822", "pass": ok,
                          "rows": [{"id": i, "pass": p, "what": w} for i, p, w in res]}, indent=1))
    else:
        for i, p, w in res:
            print("%s %s - %s" % (i, "PASS" if p else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
