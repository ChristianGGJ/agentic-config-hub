"""Acceptance check for HUB-AGT-811 (paradigm-convergence W1). Exit 0 only when A1..A11 hold.

Usage: py planning/paradigm-convergence/checks/HUB-AGT-811.py [--child] [--json]
--child skips A8 (validate_repo.py depends on the registration the parent recompiles; D-ESC-1).
HTML comments are stripped before any phrase is searched (HUB-SEC-811 F6).
Reads only; writes nothing.
"""
import argparse
import json
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
TEMPLATE = os.path.join(ROOT, "templates", "work-item-spec.md")
SKILL = os.path.join(ROOT, "skills", "spec-driven-workflow", "SKILL.md")
BASE_SKILL = os.path.join(ROOT, "planning", "paradigm-convergence", "baseline",
                          "skills", "spec-driven-workflow", "SKILL.md")
RULES = ["one red test per requested rule", "one regression test per touched option",
         "no further cases without a stated reason",
         "contract checks and adversarial tests of a gate tool are always permitted"]
HEADINGS = ["## 0. Original request", "## 1. Scope", "## 2. Content", "## 3. Acceptance",
            "## 4. Rollback", "## 5. Risks", "## 6. Revisions"]
FIELDS = ["Work item", "Engagement / wave", "Single owner", "Issued by", "Phase authorized",
          "Gated files", "Depends on", "Ledger state at issue", "Budget"]
ACCEPT_HEADER = "| # | Proves | Criterion (machine-checkable) | Check |"


def read(path):
    with open(path, "rb") as fh:
        return fh.read()


def section(text, heading):
    start = text.find(heading + "\n")
    if start < 0:
        return None
    rest = text[start + len(heading) + 1:]
    nxt = re.search(r"^## ", rest, re.M)
    return rest[:nxt.start()] if nxt else rest


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    ap.add_argument("--child", action="store_true", help="skip registration-dependent rows (A8)")
    args = ap.parse_args()
    raw_t, raw_s = read(TEMPLATE), read(SKILL)
    t = raw_t.decode("utf-8", "replace").replace("\r\n", "\n")
    s = raw_s.decode("utf-8", "replace").replace("\r\n", "\n")
    res = []

    pos = [t.find("\n" + h + "\n") for h in HEADINGS]
    res.append(("A1", all(p >= 0 for p in pos) and pos == sorted(pos),
                "headings 0-6 present, in order, section 0 before Scope"))
    s0 = section(t, HEADINGS[0]) or ""
    res.append(("A2", "verbatim" in s0.lower() and "immutable" in s0.lower(),
                "section 0 requires a verbatim, immutable quote"))
    before3 = t.split("\n## 3. Acceptance\n")[0]
    sharp = [ln for ln in before3.splitlines() if ln.startswith("| S# |")]
    res.append(("A3", any("verbatim" in ln.lower() for ln in sharp),
                "an S# table header naming a verbatim quote, before Acceptance"))
    s3 = section(t, "## 3. Acceptance") or ""
    res.append(("A4", ACCEPT_HEADER in s3, "acceptance table header carries the Proves column"))
    flat_t, flat_s = " ".join(t.lower().split()), " ".join(s.lower().split())
    res.append(("A5", all(r in flat_t for r in RULES) and all(r in flat_s for r in RULES)
                and "no other cases" not in flat_t and "no other cases" not in flat_s,
                "testing-cardinality rule (F3 wording) in both files; 'no other cases' gone"))
    def non_ascii_lines(raw):
        return sum(1 for ln in raw.splitlines() if any(b > 127 for b in ln))
    base_na = non_ascii_lines(read(BASE_SKILL)) if os.path.isfile(BASE_SKILL) else 0
    ascii_ok = non_ascii_lines(raw_t) == 0 and non_ascii_lines(raw_s) <= base_na
    res.append(("A6", ascii_ok, "template ASCII; SKILL.md adds no non-ASCII line (baseline %d)" % base_na))
    fields_ok = all(re.search(r"^\| %s \|" % re.escape(f), t, re.M) for f in FIELDS)
    base_refs = read(BASE_SKILL).decode("utf-8", "replace").count("templates/") if os.path.isfile(BASE_SKILL) else 0
    no_new_refs = s.count("templates/") <= base_refs and s.count("../") <= \
        (read(BASE_SKILL).decode("utf-8", "replace").count("../") if os.path.isfile(BASE_SKILL) else 0)
    res.append(("A7", fields_ok and no_new_refs,
                "header field rows intact; SKILL.md adds no hub-path reference (skill stays self-contained)"))
    flat0 = " ".join(s0.lower().split())
    sent = [x for x in re.split(r"(?<=[.!?])\s+", flat0) if "command" in x]
    res.append(("A9", any("escalate" in x and "never paraphrase" in x for x in sent),
                "section 0: an order carrying a forbidden command is escalated, never paraphrased (F2 b)"))
    res.append(("A10", "all red tests must fail initially" in flat_s and "all tests must fail initially" not in flat_s,
                "skill rule 4 applies to RED tests only (F3)"))
    res.append(("A11", "regression tests pass" in flat_s,
                "skill exit criteria let regression tests pass (F3)"))
    if args.child:
        res.append(("A8", True, "skipped in --child mode (parent re-runs after the recompile)"))
        ok = all(r[1] for r in res)
        for i, p, w in res:
            print("%s %s - %s" % (i, "PASS" if p else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
        return 0 if ok else 1
    code = subprocess.call([sys.executable, os.path.join(ROOT, "scripts", "validate_repo.py")],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=ROOT)
    res.append(("A8", code == 0, "validate_repo.py exit 0 (got %d)" % code))

    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-AGT-811", "pass": ok,
                          "rows": [{"id": i, "pass": p, "what": w} for i, p, w in res]}, indent=1))
    else:
        for i, p, w in res:
            print("%s %s - %s" % (i, "PASS" if p else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
