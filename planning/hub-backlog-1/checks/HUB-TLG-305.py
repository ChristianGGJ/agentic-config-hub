"""Acceptance check of HUB-TLG-305 (SEC301-08..11). Run from the hub root. Stdlib only; writes only in temp folders.

A1  an unknown --rule id (wrong case, or not a rule) exits 2; a known one still runs
A2  an empty target is listed under "empty_targets" in the --json result, and --strict-warnings fails on it alone
A3  skills/subagent-briefing/SKILL.md says SB4 fires when the section is missing or appears more than once, and that
    paragraph wraps like the rest of the file (no line over 115 characters)
A4  each of the five test modules passes PYTHONDONTWRITEBYTECODE to the Python subprocesses it starts, and the
    HUB-TLG-303 acceptance (hardened: new or rewritten caches) still passes
A5  the linter suite is green, gained tests over the cycle-2 baseline, and fails against the cycle-2 baseline linter
A6  script contract (--strict) on the linter and the six test files
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HUB = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
LINTER = os.path.join(HUB, "scripts", "script_contract_linter.py")
BASE = os.path.join(HUB, "planning", "hub-backlog-1", "baseline", "c2")
MODULES = ["test_approval_binding.py", "test_gate_conformance.py", "test_mcp_servers.py",
           "test_contract_check.py", "test_engine_preflight.py"]  # the last two: Q-5 (D-3), untracked
PYCACHE = tempfile.mkdtemp(prefix="hub-tlg-305-pycache-")
TOOL = ('"""Tool."""\nimport argparse\n\n\ndef main():\n    p = argparse.ArgumentParser(description="t")\n'
        '    p.add_argument("--json", action="store_true", help="json")\n    p.parse_args()\n\n\n'
        'if __name__ == "__main__":\n    main()\n')


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPYCACHEPREFIX=PYCACHE)
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=HUB)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def main():
    tmp = tempfile.mkdtemp(prefix="hub-tlg-305-")
    results = []
    try:
        real = os.path.join(tmp, "real")
        empty = os.path.join(tmp, "empty")
        os.makedirs(real)
        os.makedirs(empty)
        open(os.path.join(real, "tool.py"), "w").write(TOOL)
        codes = {r: run([sys.executable, "-B", LINTER, real, "--rule", r])[0] for r in ("c4", "C99", "C4")}
        results.append(("A1", codes["c4"] == 2 and codes["C99"] == 2 and codes["C4"] in (0, 1),
                        "exit codes for --rule c4 / C99 / C4: %s (expected 2, 2, 0 or 1)" % codes))
        c, out, err = run([sys.executable, "-B", LINTER, empty, real, "--json"])
        try:
            listed = json.loads(out).get("empty_targets")
        except ValueError:
            listed = None
        listed_ok = isinstance(listed, list) and any("empty" in str(t) for t in listed)
        cs, _, _ = run([sys.executable, "-B", LINTER, empty, real, "--strict-warnings"])
        cr, _, _ = run([sys.executable, "-B", LINTER, real, "--strict-warnings"])
        results.append(("A2", listed_ok and cs != 0 and cr == 0,
                        "empty_targets %s; --strict-warnings exit %d with the empty target, %d without (expected non-zero, 0)"
                        % (listed, cs, cr)))
        text = open(os.path.join(HUB, "skills", "subagent-briefing", "SKILL.md"), encoding="utf-8").read()
        paras = [p for p in re.split(r"\n\s*\n", text) if "### Granted paths" in p and "SB4" in p]
        dup = any(re.search(r"more than once|duplicat|twice", p) for p in paras)
        longest = max((len(l) for p in paras for l in p.split("\n")), default=0)
        results.append(("A3", bool(paras) and dup and longest <= 115,
                        "paragraphs %d, names the duplicated case %s, longest line %d (expected <= 115)" % (len(paras), dup, longest)))
        env_ok = {m: "PYTHONDONTWRITEBYTECODE" in open(os.path.join(HUB, "tests", m), encoding="utf-8").read() for m in MODULES}
        c303, out303, _ = run([sys.executable, "-B", os.path.join(HUB, "planning", "hub-backlog-1", "checks", "HUB-TLG-303.py")])
        results.append(("A4", all(env_ok.values()) and c303 == 0,
                        "PYTHONDONTWRITEBYTECODE in %s; HUB-TLG-303 acceptance exit %d" % (env_ok, c303)))
        tests = os.path.join(HUB, "tests", "test_script_contract_linter.py")
        now = open(tests, encoding="utf-8").read()
        base = open(os.path.join(BASE, "test_script_contract_linter.py"), encoding="utf-8").read()
        c5, _, _ = run([sys.executable, "-B", "-m", "unittest", "tests.test_script_contract_linter"])
        line = 'SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")'
        rcodes = {}
        if now.count(line) == 1:
            for label, linter in (("control", LINTER), ("baseline", os.path.join(BASE, "script_contract_linter.py"))):
                scripts = os.path.join(tmp, label, "scripts")
                os.makedirs(scripts)
                shutil.copy(linter, os.path.join(scripts, "script_contract_linter.py"))
                tdir = os.path.join(tmp, label, "tests")
                os.makedirs(tdir)
                path = os.path.join(tdir, "test_retargeted.py")
                with open(path, "w", encoding="utf-8", newline="\n") as handle:
                    handle.write(now.replace('REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))',
                                             "REPO_ROOT = %r" % HUB).replace(line, "SCRIPTS_DIR = %r" % scripts))
                rcodes[label] = run([sys.executable, "-B", path])[0]
        n_now, n_base = now.count("    def test_"), base.count("    def test_")
        results.append(("A5", c5 == 0 and n_now > n_base and rcodes.get("control") == 0 and rcodes.get("baseline", 0) != 0,
                        "linter suite exit %d; tests %d now / %d at the cycle-2 baseline; retargeted %s" % (c5, n_now, n_base, rcodes)))
        files = [LINTER, tests] + [os.path.join(HUB, "tests", m) for m in MODULES]
        c6 = run([sys.executable, "-B", LINTER] + files + ["--strict"])[0]
        results.append(("A6", c6 == 0, "script contract --strict exit %d" % c6))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        shutil.rmtree(PYCACHE, ignore_errors=True)
    ok = all(r[1] for r in results)
    for rid, good, msg in results:
        print("%s %s - %s" % (rid, "PASS" if good else "FAIL", msg))
    print("HUB-TLG-305: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
