"""Acceptance check of HUB-TLG-111 (SEC102-06, -07, -09, -10: the gate fails closed, the linter refuses a
missing target, a neutral marker in retrieval_evaluator.py).

Run from the hub root: py planning/hub-tooling-fixes/checks/HUB-TLG-111.py [--json]
Parts map to the spec's A1-A6. Exit 0 only when every part passes. Stdlib only.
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
from pathlib import Path

HUB = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
VALIDATE = os.path.join(HUB, "scripts", "validate_repo.py")
LINTER = os.path.join(HUB, "scripts", "script_contract_linter.py")
EVALUATOR = os.path.join(HUB, "skills", "rag-architect", "scripts", "retrieval_evaluator.py")
BASELINE = os.path.join(HUB, "planning", "hub-tooling-fixes", "baseline", "HUB-TLG-111")


def run(cmd, extra=None, cwd=HUB):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPYCACHEPREFIX=PYCACHE)
    env.update(extra or {})
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=cwd)
    return proc.returncode, proc.stdout.decode("utf-8", "replace"), proc.stderr.decode("utf-8", "replace")


def load(path):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("validate_repo_%d" % abs(hash(path)), path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def contract_verdicts(path, tmp):
    """check_script_contract under four conditions; returns {label: passed}."""
    module = load(path)
    verdicts = {}
    empty_root = Path(tmp) / "no-linter"
    (empty_root / "scripts").mkdir(parents=True)
    verdicts["linter missing"] = module.check_script_contract(empty_root)[0]
    original = module.run_command
    try:
        for label, result in (("linter exit 1, errors 0", (1, '{"files_checked": 3, "errors": 0, "results": []}', "")),
                              ("0 files checked", (0, '{"files_checked": 0, "errors": 0, "results": []}', "")),
                              ("clean run (control)", (0, '{"files_checked": 3, "errors": 0, "warnings": 2, "results": []}', ""))):
            module.run_command = lambda cmd, capture_output=True, _r=result: _r
            verdicts[label] = module.check_script_contract(Path(HUB))[0]
    finally:
        module.run_command = original
    return verdicts


EXPECTED_A = {"linter missing": False, "linter exit 1, errors 0": False, "0 files checked": False,
              "clean run (control)": True}


def part_a(tmp):
    """A1 (SEC102-06): the script-contract gate fails when the linter is missing, exits non-zero or checks 0 files."""
    verdicts = contract_verdicts(VALIDATE, tmp)
    return verdicts == EXPECTED_A, ["verdicts %s" % verdicts, "expected %s" % EXPECTED_A]


def syntax_result(path, tmp):
    module = load(path)
    root = Path(tmp) / "repo"
    folder = root / "skills" / "demo" / "scripts"
    folder.mkdir(parents=True)
    (folder / "ok_tool.py").write_text('print("ok")\n', encoding="utf-8")
    (folder / "deep_tool.py").write_text("x = 1" + " + 1" * 200000 + "\n", encoding="utf-8")
    try:
        passed, results = module.check_python_syntax(root)
    except BaseException as exc:  # the defect: the gate crashes instead of reporting
        return None, "crashed: %s" % type(exc).__name__
    named = [r["file"] for r in results if not r.get("passed")]
    return passed, named


def part_b(tmp):
    """A2 (SEC102-07): a file whose compilation raises RecursionError fails the syntax check and is named; no
    crash. The module docstring no longer says py_compile."""
    passed, named = syntax_result(VALIDATE, tmp)
    with open(VALIDATE, encoding="utf-8") as handle:
        head = handle.read(1500)
    stale = "(py_compile)" in head
    ok = passed is False and isinstance(named, list) and len(named) == 1 and "deep_tool.py" in named[0] and not stale
    return ok, ["RecursionError file: passed=%s, named=%s (expected False, the one file)" % (passed, named),
                "docstring still says '(py_compile)': %s (expected False)" % stale]


def part_c(tmp):
    """A3 (SEC102-09): the linter refuses a target that does not exist (exit 2), and an unexpanded
    'skills/*/scripts/' argument is either expanded by the linter or refused - never silently dropped."""
    code_m, out_m, err_m = run([sys.executable, LINTER, "no/such/folder/", "--json"])
    code_g, out_g, err_g = run([sys.executable, LINTER, "skills/*/scripts/", "--json"])
    try:
        files_g = json.loads(out_g).get("files_checked", 0)
    except ValueError:
        files_g = None
    glob_ok = code_g == 2 or (isinstance(files_g, int) and files_g >= 30)
    return code_m == 2 and glob_ok, [
        "missing target: exit %d (expected 2)" % code_m,
        "literal 'skills/*/scripts/': exit %d, files_checked %s (expected exit 2, or the skill scripts linted)"
        % (code_g, files_g)]


def part_d(tmp):
    """A4 (SEC102-10): retrieval_evaluator.py reports good precision/recall with a neutral marker, never [WARN];
    its regression test still passes and the script lints clean."""
    with open(EVALUATOR, encoding="utf-8") as handle:
        text = handle.read()
    warn_good = re.findall(r"\[WARN\][^\"'\n]*Good", text)
    code_t, _, err_t = run([sys.executable, os.path.join(HUB, "tests", "test_skill_cli_research_rag.py")])
    code_l, out_l, _ = run([sys.executable, LINTER, EVALUATOR, "--json"])
    try:
        errors = json.loads(out_l).get("errors")
    except ValueError:
        errors = None
    ok = not warn_good and code_t == 0 and errors == 0
    return ok, ["'[WARN] ... Good' strings left: %s (expected none)" % warn_good,
                "tests/test_skill_cli_research_rag.py exit %d: %s" % (code_t, (err_t.strip().split("\n") or [""])[-1]),
                "script contract errors on retrieval_evaluator.py: %s" % errors]


def count(path, pattern):
    with open(path, encoding="utf-8") as handle:
        return len(re.findall(pattern, handle.read(), re.M))


def part_e(tmp):
    """A5: the two test files are green, gained tests, and the new tests fail against the cycle-1 copies."""
    msgs, ok = [], True
    gates = os.path.join(HUB, "tests", "test_validate_repo_gates.py")
    code, _, err = run([sys.executable, gates])
    code_b, _, err_b = run([sys.executable, gates], {"HUB_VALIDATE_REPO": os.path.join(BASELINE, "validate_repo.py")})
    n_now, n_base = count(gates, r"^    def test_"), count(os.path.join(BASELINE, "test_validate_repo_gates.py"), r"^    def test_")
    ok = ok and code == 0 and code_b != 0 and n_now > n_base
    msgs.append("test_validate_repo_gates: exit %d, against the cycle-1 validate_repo exit %d (expected non-zero), "
                "tests %d now / %d" % (code, code_b, n_now, n_base))
    lint_tests = os.path.join(HUB, "tests", "test_script_contract_linter.py")
    with open(lint_tests, encoding="utf-8") as handle:
        text = handle.read()
    line = 'SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")'
    if text.count(line) != 1:
        return False, msgs + ["cannot retarget test_script_contract_linter.py: SCRIPTS_DIR line changed"]
    codes = {}
    for label, linter in (("control", LINTER), ("cycle-1", os.path.join(BASELINE, "script_contract_linter.py"))):
        scripts = os.path.join(tmp, label, "scripts")
        os.makedirs(scripts)
        shutil.copy(linter, os.path.join(scripts, "script_contract_linter.py"))
        tests = os.path.join(tmp, label, "tests")
        os.makedirs(tests)
        retarget = os.path.join(tests, "test_retargeted.py")
        with open(retarget, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text.replace('REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))',
                                      "REPO_ROOT = %r" % HUB).replace(line, "SCRIPTS_DIR = %r" % scripts))
        codes[label], _, _ = run([sys.executable, retarget])
    n_now, n_base = count(lint_tests, r"^    def test_"), count(os.path.join(BASELINE, "test_script_contract_linter.py"), r"^    def test_")
    ok = ok and codes["control"] == 0 and codes["cycle-1"] != 0 and n_now > n_base
    msgs.append("test_script_contract_linter: control exit %d, against the cycle-1 linter exit %d (expected non-zero), "
                "tests %d now / %d" % (codes["control"], codes["cycle-1"], n_now, n_base))
    code_r, _, _ = run([sys.executable, "-m", "unittest", "tests.test_validate_repo_registration"])
    ok = ok and code_r == 0
    msgs.append("tests.test_validate_repo_registration exit %d" % code_r)
    return ok, msgs


def part_f(tmp):
    """A6: the changed scripts have 0 script-contract errors; parts A-C fail against the cycle-1 copies."""
    code, out, _ = run([sys.executable, LINTER, VALIDATE, LINTER, EVALUATOR, "--json"])
    try:
        errors = json.loads(out).get("errors")
    except ValueError:
        errors = None
    base_a = contract_verdicts(os.path.join(BASELINE, "validate_repo.py"), os.path.join(tmp, "a")) != EXPECTED_A
    os.makedirs(os.path.join(tmp, "b"))
    passed_b, _ = syntax_result(os.path.join(BASELINE, "validate_repo.py"), os.path.join(tmp, "b"))
    code_c, _, _ = run([sys.executable, os.path.join(BASELINE, "script_contract_linter.py"), "no/such/folder/", "--json"])
    base_fails = base_a and passed_b is None and code_c != 2
    return errors == 0 and base_fails, [
        "script contract errors on the three scripts: %s" % errors,
        "cycle-1 copies: part A fails %s, part B crashes %s, missing target not refused %s (all expected True)"
        % (base_a, passed_b is None, code_c != 2)]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    args = ap.parse_args()
    tmp = tempfile.mkdtemp(prefix="hub-tlg-111-")
    results = {}
    try:
        for name, fn in (("A", part_a), ("B", part_b), ("C", part_c), ("D", part_d), ("E", part_e), ("F", part_f)):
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
                print("  " + str(m).encode("ascii", "replace").decode("ascii"))
        print("HUB-TLG-111: %s" % ("PASS" if passed else "FAIL"))
    return 0 if passed else 1


PYCACHE = tempfile.mkdtemp(prefix="hub-tlg-111-pycache-")

if __name__ == "__main__":
    sys.exit(main())
