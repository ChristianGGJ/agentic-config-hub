"""Acceptance check for HUB-AGT-812 (paradigm-convergence W1). Exit 0 only when A1..A8 hold.

Usage: py planning/paradigm-convergence/checks/HUB-AGT-812.py [--child] [--json]
--child skips A8 (validate_repo.py depends on the registration the parent recompiles; D-ESC-1).
HTML comments are stripped and whitespace is collapsed before any phrase is searched; each phrase is
searched only inside the section named for it (HUB-SEC-811 F6). Reads only.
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
BASE = os.path.join(ROOT, "planning", "paradigm-convergence", "baseline", "agents")
LOOP = os.path.join(ROOT, "skills", "agentic-system-architect", "scripts", "loop_auditor.py")


def load(path):
    raw = open(path, "rb").read()
    text = re.sub(r"<!--.*?-->", "", raw.decode("utf-8").replace("\r\n", "\n"), flags=re.S)
    return raw, text


def section(text, heading):
    m = re.search(r"^(#{2,3}) %s\s*\n(.*?)(?=^#{2,3} |\Z)" % re.escape(heading), text, re.M | re.S)
    return " ".join(m.group(2).lower().split()) if m else ""


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    return m.group(1) if m else None


def non_ascii_lines(raw):
    return set(ln for ln in raw.splitlines() if any(b > 127 for b in ln))


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    return subprocess.call(cmd, cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--child", action="store_true", help="skip the registration-dependent row (A8)")
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    raw_a, a = load(ARCH)
    raw_u, u = load(AUD)
    raw_ba, ba = load(os.path.join(BASE, "cs-agentic-system-architect.md"))
    raw_bu, bu = load(os.path.join(BASE, "cs-agent-security-auditor.md"))
    res = []
    relay = section(a, "Approval and Irreversibility") + " " + section(a, "The 5-Phase Protocol")
    res.append(("A1", "never summarized, reordered, merged or omitted" in relay,
                "architect: lossless gate relay in Approval and Irreversibility or The 5-Phase Protocol"))
    sentences = re.split(r"(?<=[.;])\s+", section(a, "The 5-Phase Protocol") + " " + section(a, "Subagent Delegation"))
    res.append(("A2", any("reads back" in s and "ledger" in s and "spec" in s for s in sentences),
                "architect: one sentence makes the orchestrator read back every ledger and spec write"))
    oc = section(a, "Output Contract")
    res.append(("A3", re.search(r"9\. \*\*proposed atomic commits.*?work unit", oc) is not None,
                "architect: Output Contract item 9 proposes commit cuts per work unit"))
    uoc = section(u, "Output Contract")
    res.append(("A4", "audited files" in uoc and "sha256" in uoc and "malformed" in uoc,
                "auditor: Output Contract requires an audited-files table with sha256; a verdict without it is malformed"))
    s_a = run([sys.executable, "-I", LOOP, ARCH, "--min-score", "90"])
    s_u = run([sys.executable, "-I", LOOP, AUD, "--min-score", "90"])
    res.append(("A5", s_a == 0 and s_u == 0, "loop_auditor --min-score 90 on both (%d, %d)" % (s_a, s_u)))
    res.append(("A6", non_ascii_lines(raw_a) <= non_ascii_lines(raw_ba) and non_ascii_lines(raw_u) <= non_ascii_lines(raw_bu),
                "no new non-ASCII line in either file (set of lines is a subset of the baseline's, N9)"))
    res.append(("A7", frontmatter(a) == frontmatter(ba) and frontmatter(u) == frontmatter(bu) and frontmatter(a) is not None,
                "frontmatter of both agents unchanged (tools, model, skills)"))
    if args.child:
        res.append(("A8", True, "skipped in --child mode (parent re-runs after the recompile)"))
    else:
        code = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "validate_repo.py")])
        res.append(("A8", code == 0, "validate_repo.py exit 0 (%d)" % code))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-AGT-812", "pass": ok,
                          "rows": [{"id": i, "pass": p, "what": w} for i, p, w in res]}, indent=1))
    else:
        for i, p, w in res:
            print("%s %s - %s" % (i, "PASS" if p else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
