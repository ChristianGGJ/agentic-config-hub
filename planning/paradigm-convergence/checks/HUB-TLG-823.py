"""Acceptance check for HUB-TLG-823 (paradigm-convergence W2). Exit 0 only when A1..A8 hold.

Usage: py planning/paradigm-convergence/checks/HUB-TLG-823.py [--child] [--json]
--child runs A7 tolerating only the registration-drift test and skips A8 (D-ESC-1).
Probes run the real builder, auditor and owner-words tool on temporary files; nothing in the repo is written.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SK = os.path.join(ROOT, "skills", "subagent-briefing")
BUILDER = os.path.join(SK, "scripts", "spawn_brief_builder.py")
AUDITOR = os.path.join(SK, "scripts", "spawn_prompt_auditor.py")
OWC = os.path.join(SK, "scripts", "owner_words_check.py")
SPEC_SRC = os.path.join(ROOT, "planning", "paradigm-convergence", "specs", "HUB-AGT-822.md")
TEST = os.path.join(ROOT, "tests", "test_subagent_briefing.py")
BASE_TEST = os.path.join(ROOT, "planning", "paradigm-convergence", "baseline-w2", "tests", "test_subagent_briefing.py")
INJ = "Quoted verbatim from the owner, in the owner's language; immutable after issue.\n"


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
    return p.returncode, p.stdout.decode("utf-8", "replace")


def build(spec, out):
    return run([sys.executable, "-I", BUILDER, "--parent", "cs-agentic-system-architect", "--role", "cs-agent-designer",
                "--work-item", "HUB-AGT-822", "--spec", spec, "--phase", "4",
                "--paths", "agents/cs-agentic-system-architect.md", "--task", "probe", "--out", out])


def put(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def count_tests(path):
    return len(re.findall(r"^\s+def test_", open(path, encoding="utf-8").read(), re.M)) if os.path.isfile(path) else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--child", action="store_true", help="tolerate only registration drift in A7; skip A8")
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    res = []
    spec = open(SPEC_SRC, encoding="utf-8").read().replace("\r\n", "\n")
    tmp = tempfile.mkdtemp(prefix="tlg823-")
    try:
        f8 = os.path.join(tmp, "f8.md")
        put(f8, spec.replace(INJ, INJ + "\n## pasted same-level heading\n", 1))
        c8, o8 = build(f8, os.path.join(tmp, "b8.md"))
        res.append(("A1", c8 == 2 and "0. Original request" in o8,
                    "a same-level heading between section 0 and section 1 is refused, naming section 0 (exit %d)" % c8))
        f5 = os.path.join(tmp, "f5.md")
        s1_cell = re.search(r'^\| S1 \| "[^"]*" \|', spec, re.M).group(0)  # the spec's real S1 quote cell
        put(f5, spec.replace(s1_cell, '| S1 | "words the owner never said" |', 1))
        c5, o5 = build(f5, os.path.join(tmp, "b5.md"))
        res.append(("A2", c5 == 2 and "S1" in o5,
                    "an S# owner-quote cell that is not in a section 0 quote is refused, naming the S# (exit %d)" % c5))
        good = os.path.join(tmp, "good.md")
        put(good, spec)
        bg = os.path.join(tmp, "bg.md")
        cg, _ = build(good, bg)
        ca, _ = run([sys.executable, "-I", AUDITOR, bg, "--strict", "--role", "cs-agent-designer", "--spec", good]) if cg == 0 else (9, "")
        res.append(("A3", cg == 0 and ca == 0, "a valid spec still builds (%d) and passes the strict audit (%d)" % (cg, ca)))
        if os.path.isfile(OWC):
            rec = os.path.join(tmp, "manifest.md")
            # the record is this engagement's real words of record (section 0a), copied, not retyped
            real = open(os.path.join(ROOT, "planning", "paradigm-convergence", "manifest.md"), encoding="utf-8").read()
            sec0a = re.search(r"^## 0a\. Owner's words of record.*?(?=^## )", real.replace("\r\n", "\n"), re.M | re.S).group(0)
            put(rec, sec0a + "## 1. Next\n")
            sd = os.path.join(tmp, "specs")
            os.makedirs(sd)
            put(os.path.join(sd, "A.md"), spec)
            c_ok, _ = run([sys.executable, "-I", OWC, "--record", rec, "--specs", sd, "--json"])
            put(os.path.join(sd, "B.md"), "# B\n\n## 0. Original request\n\n> 2026-11-08, chat: \"nunca dicho\"\n\n## 1. Scope\n")
            c_miss, _ = run([sys.executable, "-I", OWC, "--record", rec, "--specs", sd])
            os.remove(os.path.join(sd, "B.md"))
            put(os.path.join(sd, "C.md"), "# C\n\n## 0. Original request\n\nThe owner wants it.\n\n## 1. Scope\n")
            c_zero, _ = run([sys.executable, "-I", OWC, "--record", rec, "--specs", sd])
            os.remove(os.path.join(sd, "C.md"))
            put(os.path.join(sd, "D.md"), "# D\n\n## 0. Original request\n\n> ok aprobado, procede con W2\n> - 2026-11-08, gate\n\n## 1. Scope\n")
            c_tpl, _ = run([sys.executable, "-I", OWC, "--record", rec, "--specs", sd])
            c_help, _ = run([sys.executable, "-I", OWC, "--help"])
            res.append(("A4", c_ok == 0 and c_miss == 1 and c_zero == 1 and c_tpl == 0 and c_help == 0,
                        "owner_words_check: on record 0, missing quote 1, no quote 1, template form 0, --help 0 (%d %d %d %d %d)"
                        % (c_ok, c_miss, c_zero, c_tpl, c_help)))
        else:
            res.append(("A4", False, "skills/subagent-briefing/scripts/owner_words_check.py does not exist"))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    md = " ".join(open(os.path.join(SK, "SKILL.md"), encoding="utf-8").read().lower().split())
    res.append(("A5", "owner_words_check.py" in md and "same-level" in md and "s#" in md,
                "SKILL.md documents the owner-words tool, the heading refusal and the S# refusal"))
    lint = [BUILDER, os.path.join(SK, "scripts", "briefing_lib.py"), OWC, TEST]
    code_l, out_l = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "script_contract_linter.py")] + lint + ["--strict"])
    findings = [ln for ln in out_l.splitlines() if ln.strip().startswith(("ERROR", "WARNI"))]
    code_t, _ = run([sys.executable, "-B", "-m", "unittest", "tests.test_subagent_briefing"])
    res.append(("A6", code_l == 0 and not findings and code_t == 0 and count_tests(TEST) >= count_tests(BASE_TEST) + 3,
                "linter zero findings (%d, %d); briefing suite green (%d); at least 3 new tests (%d -> %d)"
                % (code_l, len(findings), code_t, count_tests(BASE_TEST), count_tests(TEST))))
    code_u, out_u = run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"])
    failed = re.findall(r"^(?:FAIL|ERROR): (\S+) \(", out_u, re.M)
    others = [f for f in failed if f != "test_real_tree_has_no_drift"]
    a7 = code_u == 0 or (args.child and failed and not others)
    res.append(("A7", a7, "full suite green%s (failures outside it: %d)" % (" except registration drift" if args.child else "", len(others))))
    if args.child:
        res.append(("A8", True, "skipped in --child mode"))
    else:
        code_v, _ = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "validate_repo.py")])
        res.append(("A8", code_v == 0, "validate_repo.py exit 0 (%d)" % code_v))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-TLG-823", "pass": ok,
                          "rows": [{"id": i, "pass": p, "what": w} for i, p, w in res]}, indent=1))
    else:
        for i, p, w in res:
            print("%s %s - %s" % (i, "PASS" if p else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
