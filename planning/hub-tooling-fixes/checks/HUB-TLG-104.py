"""Acceptance check of HUB-TLG-104 (linter C2 on ArgumentParser subclasses; validate_repo lints skills).

Run from the hub root: py planning/hub-tooling-fixes/checks/HUB-TLG-104.py [--json]
Parts A-E map to the spec's A1-A5. Exit 0 only when every part passes. Stdlib only.
"""
import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile

HUB = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
LINTER = os.path.join(HUB, "scripts", "script_contract_linter.py")
BASELINE = os.path.join(HUB, "planning", "hub-tooling-fixes", "baseline", "HUB-TLG-104")

MAIN = '\nif __name__ == "__main__":\n    main()\n'
JSON_FLAG = '    p.add_argument("--json", action="store_true", help="json")\n    p.parse_args()\n'
FIXTURES = {
    # name: (source, C2 expected)
    "sub_dotted.py": ('"""Tool."""\nimport argparse\n\n\nclass P(argparse.ArgumentParser):\n    pass\n\n\n'
                      'def main():\n    p = P(description="x")\n' + JSON_FLAG + MAIN, False),
    "sub_from_import.py": ('"""Tool."""\nfrom argparse import ArgumentParser\n\n\nclass P(ArgumentParser):\n    pass\n\n\n'
                           'def main():\n    p = P(description="x")\n' + JSON_FLAG + MAIN, False),
    "sub_two_levels.py": ('"""Tool."""\nimport argparse\n\n\nclass A(argparse.ArgumentParser):\n    pass\n\n\n'
                          'class B(A):\n    pass\n\n\ndef main():\n    p = B(description="x")\n' + JSON_FLAG + MAIN, False),
    "sub_nested.py": ('"""Tool."""\nimport argparse\n\n\ndef main():\n    class _P(argparse.ArgumentParser):\n'
                      '        pass\n    p = _P(description="x")\n' + JSON_FLAG + MAIN, False),
    "neg_plain_class.py": ('"""Tool."""\nimport sys\n\n\nclass P(object):\n    def add_argument(self, *a, **k):\n'
                           '        pass\n\n\ndef main():\n    p = P()\n    p.add_argument("--json")\n    sys.exit(0)\n' + MAIN, True),
    "neg_never_instantiated.py": ('"""Tool."""\nimport argparse\nimport sys\n\n\nclass P(argparse.ArgumentParser):\n'
                                  '    pass\n\n\ndef main():\n    print("--json")\n    sys.exit(0)\n' + MAIN, True),
}


PYCACHE = tempfile.mkdtemp(prefix="hub-tlg-104-pycache-")


def run(cmd):
    # validate_repo.py byte-compiles every script with py_compile, which ignores -B and
    # PYTHONDONTWRITEBYTECODE; PYTHONPYCACHEPREFIX sends those caches out of the tree.
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPYCACHEPREFIX=PYCACHE)
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=HUB)
    return proc.returncode, proc.stdout.decode("utf-8", "replace"), proc.stderr.decode("utf-8", "replace")


def lint(paths, linter=LINTER):
    code, out, err = run([sys.executable, linter] + list(paths) + ["--json"])
    try:
        return code, json.loads(out)
    except ValueError:
        return code, {"unparsed": (out or err)[-300:]}


def rules_of(report, suffix):
    for r in report.get("results", []):
        if r["file"].replace("\\", "/").endswith(suffix):
            return sorted(set(f["rule"] for f in r["findings"]))
    return ["NOT CHECKED"]


def part_a(tmp):
    msgs, ok = [], True
    for name, (src, c2) in sorted(FIXTURES.items()):
        with open(os.path.join(tmp, name), "w", encoding="utf-8", newline="\n") as handle:
            handle.write(src)
    _, report = lint([tmp])
    for name, (_, c2) in sorted(FIXTURES.items()):
        rules = rules_of(report, "/" + name)
        good = ("C2" in rules) == c2 and "NOT CHECKED" not in rules
        ok = ok and good
        msgs.append("%s -> %s (C2 expected: %s) %s" % (name, rules, c2, "ok" if good else "WRONG"))
    return ok, msgs


def skill_script_dirs():
    return sorted(d.replace(os.sep, "/") for d in glob.glob(os.path.join("skills", "*", "scripts"))
                  if os.path.isdir(os.path.join(HUB, d)))


def part_b(tmp):
    dirs = skill_script_dirs()
    _, report = lint([os.path.join(HUB, d) for d in dirs])
    c2 = report.get("by_rule", {}).get("C2", 0)
    gates = [os.path.join("skills", "agentic-system-architect", "scripts", n)
             for n in ("loop_auditor.py", "hitl_gate_validator.py", "react_trace_analyzer.py")]
    code_g, report_g = lint([os.path.join(HUB, g) for g in gates])
    return c2 == 0 and report_g.get("errors") == 0, [
        "C2 findings over %d skill script folders: %d (expected 0; 14 at baseline, all subclasses)" % (len(dirs), c2),
        "the three gate tools of agentic-system-architect lint exit %d errors %s (expected 0 errors)"
        % (code_g, report_g.get("errors"))]


def part_c(tmp):
    targets = [d for d in ("scripts", "mcp_servers", "tests") if os.path.isdir(os.path.join(HUB, d))]
    targets += skill_script_dirs()
    _, direct = lint([os.path.join(HUB, d) for d in targets])
    code, out, err = run([sys.executable, os.path.join(HUB, "scripts", "validate_repo.py"), "--json"])
    try:
        details = json.loads(out)["script_contract"]["results"]
    except (ValueError, KeyError, TypeError):
        return False, ["validate_repo --json has no script_contract.results: %s" % (out or err)[-300:]]
    files_v, errors_v = details.get("files_checked"), details.get("errors")
    files_d, errors_d = direct.get("files_checked"), direct.get("errors")
    # SEC101-11: errors must fail the gate (script_contract.passed False and exit 1 while errors > 0);
    # warnings alone must not (the passed flag follows errors only).
    sc_passed = json.loads(out)["script_contract"].get("passed")
    gate_ok = (sc_passed is False and code == 1) if errors_d else (sc_passed is True)
    warn_ok = sc_passed == (errors_v == 0)
    ok = files_v == files_d and errors_v == errors_d and files_d is not None and gate_ok and warn_ok
    return ok, ["validate_repo script contract: %s files, %s errors, %s warnings, passed=%s"
                % (files_v, errors_v, details.get("warnings"), sc_passed),
                "errors fail the gate: %s; the passed flag follows errors only: %s" % (gate_ok, warn_ok),
                "direct linter over scripts, mcp_servers, tests and %d skill script folders: %s files, %s errors"
                % (len(skill_script_dirs()), files_d, errors_d),
                "validate_repo exit %d (a FAIL is expected while the Q-1 findings stand)" % code]


def part_d(tmp):
    msgs = []
    code, out, err = run([sys.executable, "-m", "unittest", "tests.test_script_contract_linter"])
    msgs.append("linter suite exit %d: %s" % (code, (err.strip().split("\n") or [""])[-1]))
    now_path = os.path.join(HUB, "tests", "test_script_contract_linter.py")
    with open(now_path, encoding="utf-8") as handle:
        text = handle.read()
    with open(os.path.join(BASELINE, "test_script_contract_linter.py"), encoding="utf-8") as handle:
        base = handle.read()
    n_now, n_base = text.count("    def test_"), base.count("    def test_")
    a_now, a_base = text.count("self.assert"), base.count("self.assert")
    msgs.append("tests %d now / %d baseline; assertions %d now / %d baseline" % (n_now, n_base, a_now, a_base))
    ok = code == 0 and n_now > n_base and a_now >= a_base
    line = 'SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")'
    if text.count(line) != 1:
        return False, msgs + ["cannot retarget the test file: SCRIPTS_DIR line changed"]
    results = {}
    for label, linter in (("control", LINTER), ("baseline", os.path.join(BASELINE, "script_contract_linter.py"))):
        scripts = os.path.join(tmp, label, "scripts")
        os.makedirs(scripts)
        shutil.copy(linter, os.path.join(scripts, "script_contract_linter.py"))
        tests = os.path.join(tmp, label, "tests")
        os.makedirs(tests)
        retarget = os.path.join(tests, "test_retargeted.py")
        with open(retarget, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text.replace('REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))',
                                      "REPO_ROOT = %r" % HUB).replace(line, "SCRIPTS_DIR = %r" % scripts))
        code_r, _, err_r = run([sys.executable, retarget])
        results[label] = code_r
        msgs.append("suite against the %s linter exit %d: %s" % (label, code_r, (err_r.strip().split("\n") or [""])[-1]))
    return ok and results["control"] == 0 and results["baseline"] != 0, msgs


def part_e(tmp):
    code, report = lint([LINTER, os.path.join(HUB, "scripts", "validate_repo.py")])
    return report.get("errors") == 0, ["script contract of the linter and validate_repo exit %d errors %s (expected 0 errors)" % (code, report.get("errors"))]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    args = ap.parse_args()
    tmp = tempfile.mkdtemp(prefix="hub-tlg-104-")
    results = {}
    try:
        for name, fn in (("A", part_a), ("B", part_b), ("C", part_c), ("D", part_d), ("E", part_e)):
            sub = os.path.join(tmp, name)
            os.makedirs(sub)
            try:
                ok, msgs = fn(sub)
            except Exception as exc:  # a crash of the check is a FAIL with its reason
                ok, msgs = False, ["check crashed: %r" % exc]
            results[name] = {"pass": ok, "detail": msgs}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        shutil.rmtree(PYCACHE, ignore_errors=True)
    passed = all(r["pass"] for r in results.values())
    if args.json:
        print(json.dumps({"passed": passed, "parts": results}, indent=1))
    else:
        for name, r in results.items():
            print("part %s: %s" % (name, "PASS" if r["pass"] else "FAIL"))
            for m in r["detail"]:
                print("  " + m.encode("ascii", "replace").decode("ascii"))
        print("HUB-TLG-104: %s" % ("PASS" if passed else "FAIL"))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
