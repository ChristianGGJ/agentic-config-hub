"""Acceptance check for HUB-AGT-832 (paradigm-convergence W3, amendment A-W3-1). Exit 0 only when A1..A4 hold.

Usage: py planning/paradigm-convergence/checks/HUB-AGT-832.py [--child] [--json]
--child skips A4 (validate_repo.py depends on the registration the parent recompiles; D-ESC-1).
Compares with planning/paradigm-convergence/baseline-w3b/. Nothing is written.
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
TPL = "templates/work-item-spec.md"
LOOP = os.path.join(ROOT, "skills", "agentic-system-architect", "scripts", "loop_auditor.py")
ON_RETURN = re.compile(r"^\*\*On return - the half that matters\.\*\*.*?(?=\n\s*\n)", re.M | re.S)


def text(rel, base=False):
    path = os.path.join(PC, "baseline-w3b", rel) if base else os.path.join(ROOT, rel)
    return open(path, encoding="utf-8").read().replace("\r\n", "\n")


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
    ap.add_argument("--child", action="store_true", help="skip the registration-dependent row (A4)")
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    a, ab = text(ARCH), text(ARCH, True)
    m = ON_RETURN.search(a)
    para = " ".join(m.group(0).split()) if m else ""
    same_a = ON_RETURN.sub("", a) == ON_RETURN.sub("", ab)
    res = [("A1", "class S" in para and "D-4" in para and same_a,
            "architect On return: class S exception with D-4; nothing else changed")]
    t, tb = text(TPL), text(TPL, True)
    row = next((ln for ln in t.split("\n") if ln.startswith("| Work class | ")), "")
    drop = lambda s: "\n".join(ln for ln in s.split("\n") if not ln.startswith("| Work class | "))
    res.append(("A2", "sections 0 to 3" in row and "orchestrator" in row and "0, 1 and 3" not in row and drop(t) == drop(tb),
                "template Work class row: sections 0 to 3, the orchestrator's items excluded; nothing else changed"))
    la = run([sys.executable, "-I", LOOP, os.path.join(ROOT, ARCH), "--min-score", "90"])
    prev = [run([sys.executable, "-I", os.path.join(PC, "checks", "HUB-AGT-%s.py" % n), "--child"]) for n in ("821", "822", "823", "824", "831")]
    res.append(("A3", la == 0 and frontmatter(a) == frontmatter(ab) and non_ascii(a) <= non_ascii(ab)
                and non_ascii(t) <= non_ascii(tb) and prev == [0, 0, 0, 0, 0],
                "loop_auditor %d; frontmatter unchanged; no new non-ASCII; earlier checks %s" % (la, prev)))
    if args.child:
        res.append(("A4", True, "skipped in --child mode"))
    else:
        v = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "validate_repo.py")])
        res.append(("A4", v == 0, "validate_repo.py exit 0 (%d)" % v))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-AGT-832", "pass": ok,
                          "rows": [{"id": i, "pass": p, "what": w} for i, p, w in res]}, indent=1))
    else:
        for i, p, w in res:
            print("%s %s - %s" % (i, "PASS" if p else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
