"""Acceptance check for HUB-AGT-821 (paradigm-convergence W2). Exit 0 only when A1..A9 hold.

Usage: py planning/paradigm-convergence/checks/HUB-AGT-821.py [--child] [--json]
--child skips A6 (validate_repo.py depends on the registration the parent recompiles; D-ESC-1).
HTML comments are stripped and whitespace collapsed; phrases are searched only in the named section.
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
BASE = os.path.join(ROOT, "planning", "paradigm-convergence", "baseline-w2")
HEADINGS = ["## 0. Original request", "## 1. Scope", "## 2. Content", "## 3. Acceptance",
            "## 4. Rollback", "## 5. Risks", "## 6. Revisions", "## 7. Closure"]


def load(path):
    raw = open(path, "rb").read()
    return raw, re.sub(r"<!--.*?-->", "", raw.decode("utf-8").replace("\r\n", "\n"), flags=re.S)


def section(text, heading):
    m = re.search(r"^%s\s*\n(.*?)(?=^#{1,2} |\Z)" % re.escape(heading), text, re.M | re.S)
    return " ".join(m.group(1).lower().split()) if m else ""


def non_ascii(raw):
    return set(ln for ln in raw.splitlines() if any(b > 127 for b in ln))


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    return subprocess.call(cmd, cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--child", action="store_true", help="skip the registration-dependent row (A6)")
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    raw_t, t = load(TEMPLATE)
    raw_s, s = load(SKILL)
    raw_bs, _ = load(os.path.join(BASE, "skills", "spec-driven-workflow", "SKILL.md"))
    res = []
    pos = [t.find("\n" + h + "\n") for h in HEADINGS]
    nl, cr = chr(10), chr(13)
    base_t = open(os.path.join(BASE, "templates", "work-item-spec.md"), encoding="utf-8").read().replace(cr + nl, nl)
    cur_t = raw_t.decode("utf-8").replace(cr + nl, nl)
    # W3 (gate 3, HUB-AGT-831) adds the Work class and Delegation reason header rows; dropped from both sides
    w3_rows = re.compile(r"^\| (Work class|Delegation reason) \|.*\n", re.M)
    base_t, cur_t = w3_rows.sub("", base_t), w3_rows.sub("", cur_t)

    def part(text, start, end):
        a = text.find(nl + start)
        b = text.find(nl + end) if end else len(text)
        return text[a:b].rstrip() if a >= 0 and b >= 0 else None

    # sections 0-2 and 4-6 byte for byte; section 3 may gain the Observation row (A-W2-1)
    same_0_6 = (cur_t.split(nl + "## 3. Acceptance")[0] == base_t.split(nl + "## 3. Acceptance")[0]
                and part(cur_t, "## 4. Rollback", "## 7. Closure") == part(base_t, "## 4. Rollback", None))
    res.append(("A1", all(p >= 0 for p in pos) and pos == sorted(pos) and same_0_6,
                "template headings 0-7 in order; the text before section 3 is byte for byte the baseline (SEC821-10)"))
    c = section(t, "## 7. Closure")
    res.append(("A2", all(w in c for w in ("s#", "test", "validator", "context/", "adr", "none")),
                "Closure records, per S#, where its durable knowledge went: test, validator rule, context/ row, ADR, or none"))
    res.append(("A3", "planning/" in c and "product ecosystem" in c and "purge" in c,
                "Closure states the D-5 rule: hub specs stay under planning/; product ecosystems may purge under their own manifest"))
    skill_closure = re.search(r"^#{2,4} [^\n]*closure[^\n]*\n(.*?)(?=^#{2,4} |\Z)", s, re.M | re.S | re.I)
    sc = " ".join(skill_closure.group(1).lower().split()) if skill_closure else ""
    base_s = load(os.path.join(BASE, "skills", "spec-driven-workflow", "SKILL.md"))[1]
    res.append(("A4", bool(skill_closure) and "durable knowledge" in sc
                and s.count("templates/") <= base_s.count("templates/") and s.count("../") <= base_s.count("../"),
                "skill: a Closure step that says where durable knowledge goes; no hub path"))
    s3 = section(t, "## 3. Acceptance")
    res.append(("A7", "observation" in s3 and "exempt: <class>" in s3,
                "template section 3 has an Observation row: command, input, output path, or exempt: <class> (SEC821-05)"))
    res.append(("A8", "exempted" not in c and "exited" in c and "lasting home" in c,
                "Closure: purge only once the spec is exited; a none row needs a reason saying why no lasting home is needed (SEC821-07, 08)"))
    res.append(("A9", "exited" in sc and "lasting home" in sc,
                "skill Closure step: archive or purge only once exited; none needs a no-lasting-home reason"))
    code_811 = run([sys.executable, "-I", os.path.join(ROOT, "planning", "paradigm-convergence", "checks", "HUB-AGT-811.py"), "--child"])
    res.append(("A5", all(b < 128 for b in raw_t) and non_ascii(raw_s) <= non_ascii(raw_bs) and code_811 == 0,
                "template ASCII; skill adds no non-ASCII line; the W1 check HUB-AGT-811 --child still passes (%d)" % code_811))
    if args.child:
        res.append(("A6", True, "skipped in --child mode"))
    else:
        code = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "validate_repo.py")])
        res.append(("A6", code == 0, "validate_repo.py exit 0 (%d)" % code))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-AGT-821", "pass": ok,
                          "rows": [{"id": i, "pass": p, "what": w} for i, p, w in res]}, indent=1))
    else:
        for i, p, w in res:
            print("%s %s - %s" % (i, "PASS" if p else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
