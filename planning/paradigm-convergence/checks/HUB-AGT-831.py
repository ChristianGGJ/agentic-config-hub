"""Acceptance check for HUB-AGT-831 (paradigm-convergence W3). Exit 0 only when A1..A7 hold.

Usage: py planning/paradigm-convergence/checks/HUB-AGT-831.py [--child] [--json]
--child skips A7 (validate_repo.py depends on the registration the parent recompiles; D-ESC-1).
HTML comments stripped, whitespace collapsed; phrases searched in one paragraph of the named section.
Compares with planning/paradigm-convergence/baseline-w3/. Nothing is written.
"""
import argparse
import json
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PC = os.path.join(ROOT, "planning", "paradigm-convergence")
ARCH = "agents/cs-agentic-system-architect.md"
AUD = "agents/cs-agent-security-auditor.md"
TPL = "templates/work-item-spec.md"
WF = "workflows/design-ecosystem.md"
LOOP = os.path.join(ROOT, "skills", "agentic-system-architect", "scripts", "loop_auditor.py")
HITL = os.path.join(ROOT, "skills", "agentic-system-architect", "scripts", "hitl_gate_validator.py")


def text(rel, base=False):
    path = os.path.join(PC, "baseline-w3", rel) if base else os.path.join(ROOT, rel)
    return re.sub(r"<!--.*?-->", "", open(path, encoding="utf-8").read().replace("\r\n", "\n"), flags=re.S)


def section(t, heading):
    m = re.search(r"^(#{2,3}) %s\s*\n(.*?)(?=^#{2,3} |\Z)" % re.escape(heading), t, re.M | re.S)
    return m.group(2) if m else ""


def paragraphs(s):
    return [" ".join(p.split()).lower() for p in re.split(r"\n\s*\n|\n(?=- \*\*)", s)]


def has(paras, words):
    return any(all(w.lower() in p for w in words) for p in paras)


def frontmatter(t):
    m = re.match(r"---\n(.*?)\n---\n", t, re.S)
    return m.group(1) if m else None


def non_ascii(t):
    return set(ln for ln in t.split("\n") if any(ord(ch) > 127 for ch in ln))


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    return subprocess.call(cmd, cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--child", action="store_true", help="skip the registration-dependent row (A7)")
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    a, u = text(ARCH), text(AUD)
    res = []
    proto = paragraphs(section(a, "The 5-Phase Protocol"))
    res.append(("A1", has(proto, ["phase 2", "work class", "section 11", "higher class"])
                and has(proto, ["inline", "explicit reply", "d-1"]),
                "architect Phase 2: work class per item (section 11), owner confirms, higher class; S inline manifest and explicit reply (D-1)"))
    deleg = paragraphs(section(a, "Subagent Delegation"))
    res.append(("A2", has(deleg, ["delegation reason"]) and has(deleg, ["second party", "d-2"]) and has(deleg, ["d-4"]),
                "architect Subagent Delegation: named delegation reason; S delegated with a second-party re-run (D-2); S closes without an auditor (D-4)"))
    depth = paragraphs(section(u, "Audit depth"))
    res.append(("A3", has(depth, ["focused"]) and has(depth, ["full adversarial"]) and has(depth, ["passive", "d-4"])
                and has(depth, ["own work"]),
                "auditor Audit depth: focused for M, full adversarial for L and IRREVERSIBLE, passive for S (D-4), never its own work"))
    cur, old = text(TPL).split("\n"), text(TPL, True).split("\n")
    added = [ln for ln in cur if ln.startswith(("| Work class | ", "| Delegation reason | "))]
    rest = [ln for ln in cur if not ln.startswith(("| Work class | ", "| Delegation reason | "))]
    idx = [i for i, ln in enumerate(cur) if ln.startswith(("| Single owner |", "| Work class | ", "| Delegation reason | "))]
    res.append(("A4", len(added) == 2 and rest == old and idx == list(range(idx[0], idx[0] + 3)) if idx else False,
                "template: the Work class and Delegation reason rows follow Single owner; no other line changed"))
    w, wb = text(WF), text(WF, True)
    blk = re.search(r'"id": "manifest".*?"depends_on"', w, re.S)
    gates = lambda t: (len(re.findall(r'"irreversible": true', t)), len(re.findall(r'"requires_approval": true', t)))
    hv = run([sys.executable, "-I", HITL, os.path.join(ROOT, WF)])
    res.append(("A5", blk is not None and "work class" in blk.group(0).lower() and gates(w) == gates(wb) and hv == 0,
                "workflow: manifest step names the work class; irreversible steps and approvals unchanged %s; hitl %d" % (gates(w), hv)))
    la = run([sys.executable, "-I", LOOP, os.path.join(ROOT, ARCH), "--min-score", "90"])
    lu = run([sys.executable, "-I", LOOP, os.path.join(ROOT, AUD), "--min-score", "90"])
    prev = [run([sys.executable, "-I", os.path.join(PC, "checks", "HUB-AGT-%s.py" % n), "--child"]) for n in ("821", "822", "823", "824")]
    same_fm = all(frontmatter(text(f)) == frontmatter(text(f, True)) for f in (ARCH, AUD))
    ascii_ok = all(non_ascii(text(f)) <= non_ascii(text(f, True)) for f in (ARCH, AUD, TPL, WF))
    res.append(("A6", la == 0 and lu == 0 and same_fm and ascii_ok and prev == [0, 0, 0, 0],
                "loop_auditor (%d, %d); frontmatters unchanged; no new non-ASCII; earlier checks 821-824 %s" % (la, lu, prev)))
    if args.child:
        res.append(("A7", True, "skipped in --child mode"))
    else:
        v = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "validate_repo.py")])
        res.append(("A7", v == 0, "validate_repo.py exit 0 (%d)" % v))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-AGT-831", "pass": ok,
                          "rows": [{"id": i, "pass": p, "what": w2} for i, p, w2 in res]}, indent=1))
    else:
        for i, p, w2 in res:
            print("%s %s - %s" % (i, "PASS" if p else "FAIL", w2))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
