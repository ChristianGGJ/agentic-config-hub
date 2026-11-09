"""Acceptance check for HUB-TLG-824 (paradigm-convergence W2, amendment A-W2-2). Exit 0 only when A1..A9 hold.

Usage: py planning/paradigm-convergence/checks/HUB-TLG-824.py [--child] [--json]
--child runs A8 tolerating only the registration-drift test and skips A9 (D-ESC-1).
Probes run the real builder and the stale-rule guard on temporary copies; nothing in the repo is written.
"""
import argparse
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PC = os.path.join(ROOT, "planning", "paradigm-convergence")
SK = os.path.join(ROOT, "skills", "subagent-briefing")
BUILDER = os.path.join(SK, "scripts", "spawn_brief_builder.py")
AUDITOR = os.path.join(SK, "scripts", "spawn_prompt_auditor.py")
SPEC_SRC = os.path.join(PC, "specs", "HUB-AGT-822.md")
T_BRIEF = os.path.join(ROOT, "tests", "test_subagent_briefing.py")
T_STALE = os.path.join(ROOT, "tests", "test_stale_rules.py")
BASE = os.path.join(PC, "baseline-w2b", "tests")
NL = chr(10)
NEW_REQUIRED = [
    ("context/spawn-contract.md", "D-OBS-1"),
    ("context/spawn-contract.md", "D-HASH-1"),
    ("standards/spec-lifecycle.md", "D-CLOSE-1"),
    ("agents/cs-agent-security-auditor.md", "D-HASH-1"),
    ("agents/cs-agent-security-auditor.md", "D-CLOSE-1"),
    ("agents/cs-tooling-engineer.md", "D-OBS-1"),
]
NEW_FORBIDDEN = ("Filled when the item closes", "templates/work-item-spec.md")


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
    return p.returncode, p.stdout.decode("utf-8", "replace")


def build(spec, out):
    return run([sys.executable, "-I", BUILDER, "--parent", "cs-agentic-system-architect", "--role", "cs-agent-designer",
                "--work-item", "HUB-AGT-822", "--spec", spec, "--phase", "4",
                "--paths", "agents/cs-agentic-system-architect.md", "--task", "probe", "--out", out])


def put(path, text):
    with open(path, "w", encoding="utf-8", newline=NL) as fh:
        fh.write(text)


def tests_of(path):
    return set(re.findall(r"^\s+def (test_\w+)", open(path, encoding="utf-8").read(), re.M)) if os.path.isfile(path) else set()


def load_stale():
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("test_stale_rules", T_STALE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--child", action="store_true", help="tolerate only registration drift in A8; skip A9")
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    res = []
    spec = open(SPEC_SRC, encoding="utf-8").read().replace(chr(13) + NL, NL)
    s1_cell = re.search(r'^\| S1 \| "[^"]*" \|', spec, re.M).group(0)  # the spec's real S1 quote cell
    m0 = re.search(r"^## 0\. Original request\n(.*?)(?=^## 1\. )", spec, re.M | re.S)
    tmp = tempfile.mkdtemp(prefix="tlg824-")
    try:
        empty = spec.replace(m0.group(1), NL + "Quoted verbatim from the owner, in the owner's language; immutable after issue." + NL + NL, 1)
        holder = spec.replace(m0.group(1), NL + "> `<the owner's words, exactly as given>`" + NL
                              + "> - `<YYYY-MM-DD>`, `<chat | gate | ticket>`" + NL + NL, 1)
        codes = []
        for name, text in (("e.md", empty), ("h.md", holder)):
            put(os.path.join(tmp, name), text)
            c, o = build(os.path.join(tmp, name), os.path.join(tmp, "b-" + name))
            codes.append((c, "0. Original request" in o))
        res.append(("A1", all(c == 2 and named for c, named in codes),
                    "a section 0 with no owner quote, or only a placeholder quote, is refused naming section 0 (%s)"
                    % ", ".join(str(c) for c, _ in codes)))
        bare = spec.replace(s1_cell, "| S1 | improve the hub standards |", 1)
        curly = spec.replace(s1_cell, "| S1 | " + chr(0x201C) + "improve the hub" + chr(0x201D) + " |", 1)
        place = spec.replace(s1_cell, "| S1 | `<fragment of the quote above>` |", 1)
        out = []
        for name, text in (("bare.md", bare), ("curly.md", curly), ("place.md", place)):
            put(os.path.join(tmp, name), text)
            out.append(build(os.path.join(tmp, name), os.path.join(tmp, "b-" + name)))
        res.append(("A2", bool(s1_cell) and out[0][0] == 2 and "S1" in out[0][1] and out[1][0] == 2 and "S1" in out[1][1]
                    and out[2][0] == 0,
                    "an S# cell without straight double quotes is a quote claim: bare and typographic refused naming S1; "
                    "a <...> placeholder is not (%d %d %d)" % (out[0][0], out[1][0], out[2][0])))
        good = os.path.join(tmp, "good.md")
        put(good, spec)
        bg = os.path.join(tmp, "bg.md")
        cg, _ = build(good, bg)
        ca, _ = run([sys.executable, "-I", AUDITOR, bg, "--strict", "--role", "cs-agent-designer", "--spec", good]) if cg == 0 else (9, "")
        res.append(("A3", cg == 0 and ca == 0, "a valid spec still builds (%d) and passes the strict audit (%d)" % (cg, ca)))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    mod = load_stale()
    lit = "A finding never widens a grant"
    tmp = tempfile.mkdtemp(prefix="tlg824s-")
    try:
        mod._mirror(tmp)
        path = os.path.join(tmp, "context", "spawn-contract.md")
        text = open(path, encoding="utf-8").read().replace(chr(13) + NL, NL)
        moved = text.replace(lit, "A finding is reported", 1).replace("| 1.0.0 |", "| 0.9.9 | 2026-01-01 | " + lit + " | x |" + NL + "| 1.0.0 |", 1)
        put(path, moved)
        found = mod.scan(tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    res.append(("A4", lit in text and any(lit in f for f in found),
                "a REQUIRED clause kept only in a Change Log table row is reported (SEC822-03)"))
    req = set((f, " ".join(l.split())) for f, l in getattr(mod, "REQUIRED", []))
    miss = [r for r in NEW_REQUIRED if r not in req]
    forb = any(lit_ == NEW_FORBIDDEN[0] and NEW_FORBIDDEN[1] in pats for lit_, pats, _ in getattr(mod, "FORBIDDEN", []))
    res.append(("A5", not miss and forb and mod.scan(ROOT) == [],
                "REQUIRED guards the A-W2-2 decision ids; FORBIDDEN the old template sentence; the real tree scans clean (missing: %s)"
                % (miss or "none")))
    lint = [BUILDER, os.path.join(SK, "scripts", "briefing_lib.py"), T_BRIEF, T_STALE]
    code_l, out_l = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "script_contract_linter.py")] + lint + ["--strict"])
    findings = [ln for ln in out_l.splitlines() if ln.strip().startswith(("ERROR", "WARNI"))]
    old_b, new_b = tests_of(os.path.join(BASE, "test_subagent_briefing.py")), tests_of(T_BRIEF)
    old_s, new_s = tests_of(os.path.join(BASE, "test_stale_rules.py")), tests_of(T_STALE)
    code_t, _ = run([sys.executable, "-B", "-m", "unittest", "tests.test_subagent_briefing", "tests.test_stale_rules"])
    res.append(("A6", code_l == 0 and not findings and code_t == 0 and old_b <= new_b and old_s <= new_s
                and len(new_b - old_b) >= 2 and len(new_s - old_s) >= 1,
                "linter zero findings (%d, %d); both modules green (%d); no test removed; new tests: briefing %d, stale %d"
                % (code_l, len(findings), code_t, len(new_b - old_b), len(new_s - old_s))))
    c_o, _ = run([sys.executable, "-I", BUILDER, "--parent", "cs-agentic-system-architect", "--role", "cs-agent-designer",
                  "--work-item", "HUB-AGT-823", "--spec", os.path.join(PC, "specs", "HUB-AGT-823.md"), "--phase", "4",
                  "--paths", "agents/cs-agent-security-auditor.md", "--task", "observe"])
    res.append(("A7", c_o == 0, "observation: the builder briefs the real spec HUB-AGT-823 (exit %d)" % c_o))
    code_u, out_u = run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"])
    failed = re.findall(r"^(?:FAIL|ERROR): (\S+) \(", out_u, re.M)
    others = [f for f in failed if f != "test_real_tree_has_no_drift"]
    a8 = code_u == 0 or (args.child and failed and not others)
    res.append(("A8", a8, "full suite green%s (failures outside it: %d)" % (" except registration drift" if args.child else "", len(others))))
    if args.child:
        res.append(("A9", True, "skipped in --child mode"))
    else:
        code_v, _ = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "validate_repo.py")])
        res.append(("A9", code_v == 0, "validate_repo.py exit 0 (%d)" % code_v))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-TLG-824", "pass": ok,
                          "rows": [{"id": i, "pass": p, "what": w} for i, p, w in res]}, indent=1))
    else:
        for i, p, w in res:
            print("%s %s - %s" % (i, "PASS" if p else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
