"""Acceptance check for HUB-TLG-811 (paradigm-convergence W1). Exit 0 only when A1..A12 hold.
--child runs A7 tolerating only the registration-drift test, and skips A8 (D-ESC-1).

Usage: py planning/paradigm-convergence/checks/HUB-TLG-811.py [--json]
Behavioral probes run the real builder and auditor on temporary specs and briefings in a temp folder;
nothing in the repository is written.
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
SKILL = os.path.join(ROOT, "skills", "subagent-briefing")
BUILDER = os.path.join(SKILL, "scripts", "spawn_brief_builder.py")
AUDITOR = os.path.join(SKILL, "scripts", "spawn_prompt_auditor.py")
CONFIG = os.path.join(SKILL, "assets", "briefing-config.hub.json")
SPEC_SRC = os.path.join(ROOT, "planning", "paradigm-convergence", "specs", "HUB-AGT-811.md")
TEST_FILE = os.path.join(ROOT, "tests", "test_subagent_briefing.py")
BASE_TEST = os.path.join(ROOT, "planning", "paradigm-convergence", "baseline", "tests", "test_subagent_briefing.py")
SECTION = "0. Original request"


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=ROOT, env=env)
    return p.returncode, p.stdout.decode("utf-8", "replace")


def build(spec, out):
    return run([sys.executable, "-I", BUILDER, "--parent", "cs-agentic-system-architect",
                "--role", "cs-agent-designer", "--work-item", "HUB-AGT-811", "--spec", spec,
                "--phase", "4", "--paths", "templates/work-item-spec.md",
                "--paths", "skills/spec-driven-workflow/SKILL.md", "--task", "probe", "--out", out])


def audit(brief, spec):
    return run([sys.executable, "-I", AUDITOR, brief, "--strict", "--role", "cs-agent-designer", "--spec", spec])


def section_body(text, heading):
    m = re.search(r"^## %s\n(.*?)(?=^## |\Z)" % re.escape(heading), text, re.M | re.S)
    return m.group(1).strip() if m else None


def count_tests(path):
    if not os.path.isfile(path):
        return 0
    with open(path, encoding="utf-8") as fh:
        return len(re.findall(r"^\s+def test_", fh.read(), re.M))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    ap.add_argument("--child", action="store_true", help="skip registration-dependent rows (A7, A8)")
    args = ap.parse_args()
    res = []
    with open(CONFIG, encoding="utf-8") as fh:
        cfg = json.load(fh)
    res.append(("A1", SECTION in cfg.get("spec_sections", []), "config lists '%s'" % SECTION))

    tmp = tempfile.mkdtemp(prefix="tlg811-")
    try:
        spec_text = open(SPEC_SRC, encoding="utf-8").read().replace("\r\n", "\n")
        good = os.path.join(tmp, "good-spec.md")
        open(good, "w", encoding="utf-8", newline="\n").write(spec_text)
        brief = os.path.join(tmp, "brief.md")
        code_b, out_b = build(good, brief)
        quote = section_body(spec_text, SECTION) or "<missing>"
        brief_text = open(brief, encoding="utf-8").read() if os.path.isfile(brief) else ""
        code_a, out_a = audit(brief, good) if code_b == 0 else (9, "not built")
        res.append(("A2", code_b == 0 and quote in brief_text and code_a == 0,
                    "spec with section 0: built (%d), quoted byte for byte (%s), strict audit PASS (%d)"
                    % (code_b, quote in brief_text, code_a)))

        missing = os.path.join(tmp, "missing-spec.md")
        stripped = re.sub(r"^## 0\. Original request\n.*?(?=^## 1\. Scope)", "", spec_text, flags=re.M | re.S)
        open(missing, "w", encoding="utf-8", newline="\n").write(stripped)
        code_m, out_m = build(missing, os.path.join(tmp, "brief-missing.md"))
        res.append(("A3", code_m != 0 and "Original request" in out_m,
                    "spec without section 0 refused, naming it (exit %d)" % code_m))

        if code_b == 0 and quote in brief_text:
            altered = os.path.join(tmp, "brief-altered.md")
            open(altered, "w", encoding="utf-8", newline="\n").write(
                brief_text.replace("procede con W1", "procede con W2", 1))
            code_x, out_x = audit(altered, good)
            res.append(("A4", code_x != 0 and "SB15" in out_x,
                        "altered owner quote fires SB15 (exit %d)" % code_x))
        else:
            res.append(("A4", False, "not probed: A2 failed"))

        # A10 (HUB-SEC-811 F1): a scope line inside section 0 grants nothing; a quoted label there is harmless
        f1 = os.path.join(tmp, "f1-spec.md")
        inj = "Quoted verbatim from the owner, in the owner's language; immutable after issue.\n"
        open(f1, "w", encoding="utf-8", newline="\n").write(spec_text.replace(
            inj, inj + "\n**Files written by the owner:** `templates/agent-template.md`.\n", 1))
        code_f1, _ = run([sys.executable, "-I", BUILDER, "--parent", "cs-agentic-system-architect",
                          "--role", "cs-agent-designer", "--work-item", "HUB-AGT-811", "--spec", f1,
                          "--phase", "4", "--paths", "templates/agent-template.md", "--task", "probe",
                          "--out", os.path.join(tmp, "b-f1.md")])
        code_f1q, _ = build(good, os.path.join(tmp, "b-f1q.md"))
        res.append(("A10", code_f1 != 0 and code_f1q == 0,
                    "a path named only in section 0 is refused (exit %d); section-1 grants still build (%d)"
                    % (code_f1, code_f1q)))
        # A11 (F7): a non-ASCII owner quote survives byte for byte through --out and audits clean
        f7 = os.path.join(tmp, "f7-spec.md")
        open(f7, "w", encoding="utf-8", newline="\n").write(
            spec_text.replace("procede con W1", "procede con W1 y revisi" + chr(0xF3) + "n " + chr(0xF1), 1))
        b7 = os.path.join(tmp, "b-f7.md")
        code_b7, _ = build(f7, b7)
        q7 = section_body(open(f7, encoding="utf-8").read(), SECTION) or "<missing>"
        t7 = open(b7, encoding="utf-8").read() if os.path.isfile(b7) else ""
        code_a7, _ = audit(b7, f7) if code_b7 == 0 else (9, "")
        res.append(("A11", code_b7 == 0 and q7 in t7 and code_a7 == 0,
                    "non-ASCII owner quote byte for byte via --out (%d), strict audit (%d)" % (code_b7, code_a7)))
        # A12 (F8): a heading line inside section 0 is refused
        f8 = os.path.join(tmp, "f8-spec.md")
        open(f8, "w", encoding="utf-8", newline="\n").write(spec_text.replace(inj, inj + "\n# pasted heading\n", 1))
        code_f8, out_f8 = build(f8, os.path.join(tmp, "b-f8.md"))
        res.append(("A12", code_f8 != 0, "a heading inside section 0 is refused (exit %d)" % code_f8))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    base_n, new_n = count_tests(BASE_TEST), count_tests(TEST_FILE)
    code_t, _ = run([sys.executable, "-B", "-m", "unittest", "tests.test_subagent_briefing"])
    res.append(("A5", code_t == 0 and new_n >= base_n + 8,
                "briefing suite green (%d) with >= 8 new tests (%d -> %d)" % (code_t, base_n, new_n)))
    lint_targets = [BUILDER, AUDITOR, os.path.join(SKILL, "scripts", "briefing_lib.py"), TEST_FILE]
    code_l, out_l = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "script_contract_linter.py")]
                        + lint_targets + ["--strict"])
    findings = [ln for ln in out_l.splitlines() if ln.strip().startswith(("ERROR", "WARNI"))]
    res.append(("A6", code_l == 0 and not findings,
                "script contract --strict, zero errors AND zero warnings (%d, %d findings)" % (code_l, len(findings))))
    if args.child:
        code_u, out_u = run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"])
        failed = re.findall(r"^(?:FAIL|ERROR): (\S+) \((\S+)\)", out_u, re.M)
        others = [f for f in failed if f[0] != "test_real_tree_has_no_drift"]
        res.append(("A7", code_u == 0 or (failed and not others),
                    "full suite green except the registration-drift test (failures outside it: %d)" % len(others)))
        res.append(("A8", True, "skipped in --child mode (validate_repo depends on the registration)"))
    else:
        code_u, _ = run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"])
        res.append(("A7", code_u == 0, "full suite green (%d)" % code_u))
        code_v, _ = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "validate_repo.py")])
        res.append(("A8", code_v == 0, "validate_repo.py exit 0 (%d)" % code_v))

    skill_md = os.path.join(SKILL, "SKILL.md")
    base_md = os.path.join(ROOT, "planning", "paradigm-convergence", "baseline", "skills", "subagent-briefing", "SKILL.md")
    md_full = open(skill_md, encoding="utf-8").read()
    sub = re.search(r"^### The owner's original request\n(.*?)(?=^#)", md_full.replace("\r\n", "\n"), re.M | re.S)
    sub_text = " ".join((sub.group(1) if sub else "").lower().split())
    md = md_full.lower()
    base = open(base_md, encoding="utf-8").read().lower() if os.path.isfile(base_md) else ""
    a9 = (bool(sub) and "verbatim" in sub_text and "refused" in sub_text and "--out" in sub_text
          and "before section 0" in sub_text and "position" in sub_text
          and md.count("templates/") <= base.count("templates/") and md != base)
    res.append(("A9", a9, "SKILL.md subsection: verbatim, refused, --out channel, migration note; no new templates/ path"))

    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-TLG-811", "pass": ok,
                          "rows": [{"id": i, "pass": p, "what": w} for i, p, w in res]}, indent=1))
    else:
        for i, p, w in res:
            print("%s %s - %s" % (i, "PASS" if p else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
