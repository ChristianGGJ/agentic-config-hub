"""Acceptance check for HUB-AGT-822 (paradigm-convergence W2). Exit 0 only when A1..A8 hold.

Usage: py planning/paradigm-convergence/checks/HUB-AGT-822.py [--child] [--json]
--child skips A7 (validate_repo.py depends on the registration the parent recompiles; D-ESC-1).
HTML comments stripped, whitespace collapsed; each phrase searched in one sentence of its section.
"""
import argparse
import json
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
ARCH = os.path.join(ROOT, "agents", "cs-agentic-system-architect.md")
AUD = os.path.join(ROOT, "agents", "cs-agent-security-auditor.md")
BASE = os.path.join(ROOT, "planning", "paradigm-convergence", "baseline-w2", "agents")
LOOP = os.path.join(ROOT, "skills", "agentic-system-architect", "scripts", "loop_auditor.py")


def load(path):
    raw = open(path, "rb").read()
    return raw, re.sub(r"<!--.*?-->", "", raw.decode("utf-8").replace("\r\n", "\n"), flags=re.S)


def section(text, heading):
    m = re.search(r"^(#{2,3}) %s\s*\n(.*?)(?=^#{2,3} |\Z)" % re.escape(heading), text, re.M | re.S)
    return " ".join(m.group(2).lower().split()) if m else ""


def sentences(text):
    return re.split(r"(?<=[.;:])\s+", text)


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    return m.group(1) if m else None


def non_ascii(raw):
    return set(ln for ln in raw.splitlines() if any(b > 127 for b in ln))


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    return subprocess.call(cmd, cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--child", action="store_true", help="skip the registration-dependent row (A7)")
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    raw_a, a = load(ARCH)
    raw_u, u = load(AUD)
    raw_ba, ba = load(os.path.join(BASE, "cs-agentic-system-architect.md"))
    raw_bu, bu = load(os.path.join(BASE, "cs-agent-security-auditor.md"))
    res = []
    uoc = sentences(section(u, "Output Contract"))
    res.append(("A1", any("staleness" in s and "not coverage" in s for s in uoc)
                and any("not provided" in s for s in uoc),
                "auditor item 3: the table binds staleness, not coverage; unattached ruled-on files are listed NOT PROVIDED (N2)"))
    relay = sentences(section(a, "Approval and Irreversibility"))
    res.append(("A2", any("verbatim" in s and "stored" in s and "verdict" in s and ("cite" in s or "cites" in s) for s in relay),
                "architect: a gate presentation cites the stored verbatim file of every child report or verdict it relays (N3)"))
    rb = sentences(section(a, "The 5-Phase Protocol") + " " + section(a, "Subagent Delegation"))
    res.append(("A3", any("reads back" in s and "verdict" in s for s in rb)
                and any("harness" in s and "overrid" in s for s in rb)
                and any("intended text" in s for s in rb),
                "architect: read-back covers verdict files, overrides the harness default, and defines a match as the intended text (N4)"))
    s_a = run([sys.executable, "-I", LOOP, ARCH, "--min-score", "90"])
    s_u = run([sys.executable, "-I", LOOP, AUD, "--min-score", "90"])
    res.append(("A4", s_a == 0 and s_u == 0, "loop_auditor --min-score 90 on both (%d, %d)" % (s_a, s_u)))
    res.append(("A5", non_ascii(raw_a) <= non_ascii(raw_ba) and non_ascii(raw_u) <= non_ascii(raw_bu),
                "no new non-ASCII line in either file"))
    keep_w1 = ("never summarized, reordered, merged or omitted" in " ".join(a.split())
               and "audited files" in u.lower() and "work unit" in a)
    res.append(("A6", frontmatter(a) == frontmatter(ba) and frontmatter(u) == frontmatter(bu) and keep_w1,
                "frontmatters unchanged; the W1 clauses (lossless relay, audited files, work unit) still present"))
    tool = os.path.join(ROOT, "agents", "cs-tooling-engineer.md")
    raw_tl, tl = load(tool)
    raw_btl, btl = load(os.path.join(BASE, "cs-tooling-engineer.md"))
    sp_rows = [ln for ln in tl.splitlines() if ln.startswith("| `success_predicate` |")]
    sp = " ".join(sp_rows[0].lower().split()) if sp_rows else ""
    s_t = run([sys.executable, "-I", LOOP, tool, "--min-score", "90"])
    res.append(("A8", "observation" in sp and "real input" in sp and frontmatter(tl) == frontmatter(btl)
                and non_ascii(raw_tl) <= non_ascii(raw_btl) and s_t == 0,
                "cs-tooling-engineer: success_predicate names the observation on real input; frontmatter unchanged; loop_auditor %d (SEC821-12)" % s_t))
    if args.child:
        res.append(("A7", True, "skipped in --child mode"))
    else:
        code = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "validate_repo.py")])
        res.append(("A7", code == 0, "validate_repo.py exit 0 (%d)" % code))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-AGT-822", "pass": ok,
                          "rows": [{"id": i, "pass": p, "what": w} for i, p, w in res]}, indent=1))
    else:
        for i, p, w in res:
            print("%s %s - %s" % (i, "PASS" if p else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
