"""Acceptance check for HUB-TLG-831 (paradigm-convergence W3). Exit 0 only when A1..A7 hold.

Usage: py planning/paradigm-convergence/checks/HUB-TLG-831.py [--child] [--json]
--child runs A6 tolerating only the registration-drift test and skips A7 (D-ESC-1).
Probes run the real builder, gate validator, guard and bench on temporary copies; nothing in the repo is written.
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
SK = os.path.join(ROOT, "skills", "subagent-briefing", "scripts")
BUILDER = os.path.join(SK, "spawn_brief_builder.py")
HITL = os.path.join(ROOT, "skills", "agentic-system-architect", "scripts", "hitl_gate_validator.py")
SPEC_SRC = os.path.join(PC, "specs", "HUB-AGT-831.md")
TESTS = ["tests/test_subagent_briefing.py", "tests/test_gate_conformance.py", "tests/test_stale_rules.py", "tests/test_friction_bench.py"]
LINT = [BUILDER, os.path.join(SK, "briefing_lib.py"), os.path.join(ROOT, "scripts", "friction_bench.py")] + [os.path.join(ROOT, t) for t in TESTS]
CLAUSES = [("context/spawn-contract.md", "names the child as its runner"),
           ("context/spawn-contract.md", "never into the stored verdict"),
           ("context/spawn-contract.md", "When unclear, the higher class"),
           ("context/spawn-contract.md", "An S item never closes without the second party"),
           ("standards/spec-lifecycle.md", "before the wave's final verdict, so that verdict can read it")]
NL = chr(10)


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
    return p.returncode, p.stdout.decode("utf-8", "replace")


def put(path, text):
    with open(path, "w", encoding="utf-8", newline=NL) as fh:
        fh.write(text)


def build(spec):
    return run([sys.executable, "-B", BUILDER, "--parent", "cs-agentic-system-architect", "--role", "cs-agent-designer",
                "--work-item", "HUB-AGT-831", "--spec", spec, "--phase", "4",
                "--paths", "agents/cs-agentic-system-architect.md", "--task", "probe"])


def row(text, field, value):
    return re.sub(r"^\| %s \|.*$" % re.escape(field), "| %s | %s |" % (field, value), text, count=1, flags=re.M)


def tests_of(path):
    return set(re.findall(r"^\s+def (test_\w+)", open(path, encoding="utf-8").read(), re.M)) if os.path.isfile(path) else set()


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--child", action="store_true", help="tolerate only registration drift in A6; skip A7")
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    res = []
    spec = open(SPEC_SRC, encoding="utf-8").read().replace(chr(13) + NL, NL)
    s_ok = row(spec, "Work class", "S (reversible, one lane, no high-risk item)")
    cases = {
        "bad_class": (row(spec, "Work class", "XL"), 2),
        "s_gated": (row(s_ok, "Gated files", "`context/spawn-contract.md`"), 2),
        "s_risk": (row(spec, "Work class", "S (3) contracts others consume"), 2),
        "s_no_accept": (s_ok.replace("**Acceptance command**", "**Command**"), 2),
        "irr_ungated": (row(spec, "Work class", "IRREVERSIBLE (1) data or irreversible effects"), 2),
        "bad_reason": (row(spec, "Delegation reason", "because it is faster"), 2),
        "s_valid": (s_ok, 0),
        "l_valid": (spec, 0),
    }
    tmp = tempfile.mkdtemp(prefix="tlg831-")
    try:
        got = {}
        for name, (text, want) in cases.items():
            path = os.path.join(tmp, name + ".md")
            put(path, text)
            got[name] = build(path)[0]
        nocls = re.sub(r"^\| Work class \|.*\n", "", spec, count=1, flags=re.M)
        put(os.path.join(tmp, "nocls.md"), nocls)
        c_n, o_n = build(os.path.join(tmp, "nocls.md"))
        bad = [n for n, (_, want) in cases.items() if got[n] != want]
        res.append(("A1", not bad and c_n == 0 and "Work class: not declared" in o_n,
                    "builder class and reason rules (wrong: %s); a spec without a class builds and says so (%d)" % (bad or "none", c_n)))
        wf = open(os.path.join(ROOT, "workflows", "design-ecosystem.md"), encoding="utf-8").read()
        # remove the gate: the gate step becomes an action without approval; tag the irreversible step as class S
        ungated = wf.replace('"type": "gate"', '"type": "action"').replace('"requires_approval": true', '"requires_approval": false').replace(
            '"id": "scaffold",', '"id": "scaffold",\n      "work_class": "S",')
        put(os.path.join(tmp, "ungated.md"), ungated)

        def verdict(path):
            # the validator exits 0 whenever it runs; the result is in its JSON
            code, out = run([sys.executable, "-I", HITL, path, "--json"])
            try:
                return json.loads(out).get("result")
            except ValueError:
                return "ERROR %d" % code
        r_u = verdict(os.path.join(tmp, "ungated.md"))
        r_g = verdict(os.path.join(ROOT, "workflows", "design-ecosystem.md"))
        conf = open(os.path.join(ROOT, "tests", "test_gate_conformance.py"), encoding="utf-8").read().lower()
        res.append(("A2", r_u == "FAIL" and r_g == "PASS" and "work_class" in conf,
                    "an irreversible class-S step with no gate is FAIL (%s), the real workflow PASS (%s); conformance test covers work_class" % (r_u, r_g)))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    sys.dont_write_bytecode = True
    sp = importlib.util.spec_from_file_location("test_stale_rules", os.path.join(ROOT, "tests", "test_stale_rules.py"))
    mod = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(mod)
    req = set((f, " ".join(l.split())) for f, l in mod.REQUIRED)
    miss = [c for c in CLAUSES if c not in req]
    res.append(("A3", not miss and mod.scan(ROOT) == [], "REQUIRED carries the clause rows; the real tree scans clean (missing: %s)" % (miss or "none")))
    c_b, o_b = run([sys.executable, "-B", os.path.join(ROOT, "scripts", "friction_bench.py"), "--planning", "planning",
                    "--engagement", "paradigm-convergence", "--json"])
    wc = {}
    try:
        wc = json.loads(o_b)["engagements"][0]["metrics"].get("work_classes") or {}
    except (ValueError, KeyError, IndexError):
        wc = {}
    res.append(("A4", c_b == 0 and isinstance(wc, dict) and wc.get("L", 0) >= 3 and "undeclared" in wc,
                "bench reports work_classes for this engagement: %s" % wc))
    code_l, out_l = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "script_contract_linter.py")] + LINT + ["--strict"])
    findings = [ln for ln in out_l.splitlines() if ln.strip().startswith(("ERROR", "WARNI"))]
    old = [tests_of(os.path.join(PC, "baseline-w3", t)) for t in TESTS]
    new = [tests_of(os.path.join(ROOT, t)) for t in TESTS]
    added = sum(len(n - o) for o, n in zip(old, new))
    res.append(("A5", code_l == 0 and not findings and all(o <= n for o, n in zip(old, new)) and added >= 6,
                "linter zero findings (%d, %d); no test removed; %d new tests" % (code_l, len(findings), added)))
    code_u, out_u = run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"])
    failed = re.findall(r"^(?:FAIL|ERROR): (\S+) \(", out_u, re.M)
    others = [f for f in failed if f != "test_real_tree_has_no_drift"]
    res.append(("A6", code_u == 0 or (args.child and failed and not others),
                "full suite green%s (failures outside it: %d)" % (" except registration drift" if args.child else "", len(others))))
    if args.child:
        res.append(("A7", True, "skipped in --child mode"))
    else:
        code_v, _ = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "validate_repo.py")])
        res.append(("A7", code_v == 0, "validate_repo.py exit 0 (%d)" % code_v))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-TLG-831", "pass": ok,
                          "rows": [{"id": i, "pass": p, "what": w} for i, p, w in res]}, indent=1))
    else:
        for i, p, w in res:
            print("%s %s - %s" % (i, "PASS" if p else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
