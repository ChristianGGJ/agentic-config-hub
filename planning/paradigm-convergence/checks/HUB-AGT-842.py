"""Acceptance check for HUB-AGT-842 (paradigm-convergence W4). Exit 0 only when A1..A4 hold.

Usage: py planning/paradigm-convergence/checks/HUB-AGT-842.py [--child] [--json]
--child skips A4 (validate_repo.py; D-ESC-1). Compares with planning/paradigm-convergence/baseline-w4/.
Nothing is written.
"""
import argparse
import json
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PC = os.path.join(ROOT, "planning", "paradigm-convergence")
WF = "workflows/design-ecosystem.md"
CMD = "commands/scaffold-ecosystem.md"
HITL = os.path.join(ROOT, "skills", "agentic-system-architect", "scripts", "hitl_gate_validator.py")
NEW4 = ("MANIFEST.md", "HANDOFF.md", "operating-envelope.md", "work-classes.md")
FLAGS = ("id", "type", "irreversible", "requires_approval", "depends_on")


def read(rel, base=False):
    path = os.path.join(PC, "baseline-w4", rel) if base else os.path.join(ROOT, rel)
    return open(path, "rb").read().decode("utf-8", "replace").replace("\r\n", "\n")


def steps(text):
    m = re.search(r"```json\n(.*?)\n```", text, re.S)
    try:
        return json.loads(m.group(1)).get("steps", []) if m else []
    except ValueError:
        return []


def non_ascii(t):
    return set(ln for ln in t.split("\n") if any(ord(ch) > 127 for ch in ln))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--child", action="store_true", help="skip the registration-dependent row (A4)")
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    w, wb, c, cb = read(WF), read(WF, True), read(CMD), read(CMD, True)
    st = {s.get("id"): s for s in steps(w)}
    desc = lambda i: (st.get(i) or {}).get("description", "")
    review = " ".join(desc(i) for i in ("audit-safety", "validate-workflow", "verify-repo"))
    manifest_line = [ln for ln in c.split("\n") if "MANIFEST.md" in ln and "hitl_defensive_architectures.md" in ln]
    a1 = (all(n in desc("scaffold") for n in NEW4) and "MANIFEST.md" in desc("manifest")
          and "operating-envelope.md" in review and all(n in c for n in NEW4) and not manifest_line)
    res = [("A1", a1, "scaffold step names the 4 files; manifest step names MANIFEST.md; a review step names the envelope; command updated")]
    low = " ".join(w.lower().split())
    # A-W4-1 (SEC841-02): every git write verb, anywhere in the file (prose and the JSON block).
    verbs = ("git checkout", "git restore", "git reset", "git clean", "git revert", "git commit", "git push",
             "git stash")
    found = [v for v in verbs if v in low]
    a2 = not found and "owner's order" in w
    res.append(("A2", a2, "no git write verb anywhere in the workflow (found: %s); rollback awaits the owner's order" % found))
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([sys.executable, "-I", "-B", HITL, os.path.join(ROOT, WF), "--json"], cwd=ROOT, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    try:
        hres = json.loads(p.stdout.decode("utf-8", "replace")).get("result")
    except ValueError:
        hres = None
    flags = lambda t: [tuple(json.dumps(s.get(k), sort_keys=True) for k in FLAGS) for s in steps(t)]
    same = flags(w) == flags(wb) and bool(flags(wb))
    asc = non_ascii(w) <= non_ascii(wb) and non_ascii(c) <= non_ascii(cb)
    res.append(("A3", hres == "PASS" and same and asc,
                "hitl result %s; step flags unchanged %s; no new non-ASCII line %s" % (hres, same, asc)))
    if args.child:
        res.append(("A4", True, "skipped in --child mode"))
    else:
        v = subprocess.call([sys.executable, "-I", "-B", os.path.join(ROOT, "scripts", "validate_repo.py")], cwd=ROOT,
                            env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        res.append(("A4", v == 0, "validate_repo.py exit 0 (%d)" % v))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-AGT-842", "pass": ok,
                          "rows": [{"id": i, "pass": p_, "what": w_} for i, p_, w_ in res]}, indent=1))
    else:
        for i, p_, w_ in res:
            print("%s %s - %s" % (i, "PASS" if p_ else "FAIL", w_))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
