"""Acceptance check for HUB-AGT-841 (paradigm-convergence W4). Exit 0 only when A1..A4 hold.

Usage: py planning/paradigm-convergence/checks/HUB-AGT-841.py [--child] [--json]
--child skips A4 (validate_repo.py depends on the registration the parent recompiles; D-ESC-1).
Compares with planning/paradigm-convergence/baseline-w4/. Nothing is written.
"""
import argparse
import json
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PC = os.path.join(ROOT, "planning", "paradigm-convergence")
AS = "skills/agentic-system-architect/assets/"
SKILL = "skills/agentic-system-architect/SKILL.md"
TPL = AS + "agent-spec-template.md"
LOOP = os.path.join(ROOT, "skills", "agentic-system-architect", "scripts", "loop_auditor.py")
NEW = {
    "operating-envelope-template.md": ("## Design conditions", "## Exit signals", "## Minimal-risk condition",
                                       "## Ties", "escalation_trigger", "boundaries"),
    "ecosystem-manifest-template.md": ("status: draft", "## 0. Original request", "## Component inventory",
                                       "Work class", "S#", "## Design decisions", "Rationale",
                                       "## Fitness criteria", "## Budget", "## Rollback", "## Words of record"),
    "ecosystem-handoff-template.md": ("## 1. Summary", "## 2. Gate status", "## 3. Manifest diff",
                                      "## 4. Verification results", "## 5. Ledger", "## 6. Budget",
                                      "## 7. Open risks", "## 8. Observation",
                                      "## 9. Items awaiting a human order", "## 10. Proposed atomic commits"),
    "work-classes-pack-template.md": ("**S**", "**M**", "**L**", "**IRREVERSIBLE**", "resume test",
                                      "L1 -> S# -> A# -> dod_rows -> verdict", "Conformance",
                                      "Independent verdict", "Observation", "gated per action",
                                      "nobody audits their own work"),
}
HANDOFF_ORDER = NEW["ecosystem-handoff-template.md"]
FORBIDDEN = ("../", "spawn-contract", "ecosystems/", "agentic/")


def read(rel, base=False):
    path = os.path.join(PC, "baseline-w4", rel) if base else os.path.join(ROOT, rel)
    if not os.path.exists(path):
        return None
    return open(path, "rb").read().decode("utf-8", "replace").replace("\r\n", "\n")


def non_ascii(t):
    return set(ln for ln in t.split("\n") if any(ord(ch) > 127 for ch in ln))


def kept(new, old):
    have = set(new.split("\n"))
    return all(ln in have for ln in old.split("\n") if ln.strip())


def score(path):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([sys.executable, "-I", LOOP, path, "--json"], cwd=ROOT, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    try:
        return json.loads(p.stdout.decode("utf-8", "replace"))["score"]
    except (ValueError, KeyError):
        return -1


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--child", action="store_true", help="skip the registration-dependent row (A4)")
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    texts = {n: read(AS + n) for n in NEW}
    miss = [n for n, t in texts.items() if t is None or not all(x in t for x in NEW[n])]
    h = texts["ecosystem-handoff-template.md"] or ""
    pos = [h.find(x) for x in HANDOFF_ORDER]
    order_ok = all(p >= 0 for p in pos) and pos == sorted(pos)
    hi = texts["work-classes-pack-template.md"] or ""
    six = all(re.search(r"^\s*%d\. " % i, hi, re.M) for i in range(1, 7))
    # A-W4-1 (SEC841-01): the contract's resume test, not just its name - someone not in the session,
    # from the owner's request and the diff alone; work needing the session's reasoning fails it.
    hflat = " ".join(hi.split())
    resume = all(x in hflat for x in ("not in the session", "diff", "session's reasoning"))
    res = [("A1", not miss and order_ok and six and resume,
            "templates complete (missing or short: %s); handoff order %s; six high-risk items %s; contract resume test %s"
            % (miss, order_ok, six, resume))]
    bad = []
    for n, t in texts.items():
        if t is None:
            bad.append(n)
            continue
        raw = open(os.path.join(ROOT, AS + n), "rb").read()
        tokens = set(re.findall(r"__[A-Z][A-Z0-9_]*__", t))
        if (any(b > 127 for b in raw) or "__NAME__" not in tokens or tokens != {"__NAME__"}
                or any(f in t for f in FORBIDDEN)):
            bad.append(n)
    res.append(("A2", not bad, "ASCII, only __NAME__, no hub or layout path (failing: %s)" % bad))
    t, tb, s, sb = read(TPL), read(TPL, True), read(SKILL), read(SKILL, True)
    tl = (t or "").lower()
    a3 =(t is not None and "Rationale" in t and "lossless" in tl and ("read back" in tl or "read-back" in tl)
          and kept(t, tb) and kept(s, sb) and non_ascii(t) <= non_ascii(tb) and non_ascii(s) <= non_ascii(sb)
          and all(n in s for n in NEW))
    base_score = score(os.path.join(PC, "baseline-w4", TPL))
    cur = score(os.path.join(ROOT, TPL))
    a3 = a3 and cur >= base_score
    res.append(("A3", a3, "agent template: Rationale, lossless relay, read-back; additions only; loop_auditor %d >= %d; SKILL.md lists the new assets"
                % (cur, base_score)))
    if args.child:
        res.append(("A4", True, "skipped in --child mode"))
    else:
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        v = subprocess.call([sys.executable, "-I", os.path.join(ROOT, "scripts", "validate_repo.py")], cwd=ROOT,
                            env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        res.append(("A4", v == 0, "validate_repo.py exit 0 (%d)" % v))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-AGT-841", "pass": ok,
                          "rows": [{"id": i, "pass": p, "what": w} for i, p, w in res]}, indent=1))
    else:
        for i, p, w in res:
            print("%s %s - %s" % (i, "PASS" if p else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
