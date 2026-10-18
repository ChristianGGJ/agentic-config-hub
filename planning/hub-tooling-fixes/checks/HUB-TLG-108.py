"""Acceptance check of HUB-TLG-108 (validate_repo.py leaves no file behind and fails closed).

Run from the hub root: py planning/hub-tooling-fixes/checks/HUB-TLG-108.py [--json]
Parts map to the spec's A1-A5. Exit 0 only when every part passes. Stdlib only.
Part A runs validate_repo.py WITHOUT PYTHONPYCACHEPREFIX or PYTHONDONTWRITEBYTECODE on purpose: it
measures what a plain run leaves in the tree.
"""
import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w2_scope  # noqa: E402

HUB = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
SNAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "snap.py")
VALIDATE = os.path.join(HUB, "scripts", "validate_repo.py")
BASELINE = os.path.join(HUB, "planning", "hub-tooling-fixes", "baseline", "HUB-TLG-108")
TEST = os.path.join(HUB, "tests", "test_validate_repo_gates.py")


def run(cmd, extra=None, plain=False):
    if plain:
        env = dict((k, v) for k, v in os.environ.items()
                   if k not in ("PYTHONPYCACHEPREFIX", "PYTHONDONTWRITEBYTECODE"))
    else:
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPYCACHEPREFIX=PYCACHE)
    env.update(extra or {})
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=HUB)
    return proc.returncode, proc.stdout.decode("utf-8", "replace"), proc.stderr.decode("utf-8", "replace")


def load(path):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("validate_repo_under_check", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def part_a(tmp):
    before = os.path.join(tmp, "before.json")
    run([sys.executable, SNAP, "take", before])
    code, out, err = run([sys.executable, VALIDATE, "--json"], plain=True)
    _, diff_out, _ = run([sys.executable, SNAP, "diff", before])
    diff = json.loads(diff_out[diff_out.index("{"):])
    touched = [p for p in diff["touched"] if not w2_scope.ignorable(p)]
    # Measure first, then undo: remove only the byte-code caches this run created (absent before).
    with open(before, encoding="utf-8") as handle:
        existed = json.load(handle)["files"]
    for rel in touched:
        if "/__pycache__/" in rel and rel.endswith(".pyc") and rel not in existed:
            path = os.path.join(HUB, *rel.split("/"))
            os.remove(path)
            if not os.listdir(os.path.dirname(path)):
                os.rmdir(os.path.dirname(path))
    try:
        compiled = json.loads(out)["python_compilation"]
        covered = set(r["file"] for r in compiled.get("results", []))
    except (ValueError, KeyError, TypeError):
        covered = set()
    # SEC102-08: the covered set must equal what the baseline's own collection code selects on this tree.
    # The baseline module runs with run_command replaced, so its py_compile subprocesses never execute.
    baseline = load(os.path.join(BASELINE, "validate_repo.py"))
    baseline.run_command = lambda cmd, capture_output=True: (0, "", "")
    expected = set(r["file"] for r in baseline.check_python_syntax(Path(HUB))[1])
    ok = not touched and diff["git_unchanged"] and covered and covered == expected
    return bool(ok), ["plain validate_repo.py run exit %d, python_compilation covered %d files; the baseline "
                      "collection selects %d; missing %s, extra %s" % (code, len(covered), len(expected),
                                                                      sorted(expected - covered)[:5],
                                                                      sorted(covered - expected)[:5]),
                      "paths created or changed in the tree: %d %s (expected 0)" % (len(touched), touched[:5])]


def part_b(tmp):
    module = load(VALIDATE)
    root = Path(tmp) / "repo"
    good = root / "skills" / "demo" / "scripts"
    good.mkdir(parents=True)
    (good / "ok_tool.py").write_text('print("ok")\n', encoding="utf-8")
    passed_ok, _ = module.check_python_syntax(root)
    (good / "bad_tool.py").write_text("def broken(:\n    pass\n", encoding="utf-8")
    passed_bad, res = module.check_python_syntax(root)
    left = [str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() and p.suffix == ".pyc"]
    named = [r for r in res if not r.get("passed")]
    ok = passed_ok is True and passed_bad is False and len(named) == 1 and "bad_tool.py" in named[0]["file"] and not left
    return ok, ["clean tree passes: %s; a syntax error fails: %s, named %s" % (passed_ok, not passed_bad,
                                                                               [r["file"] for r in named]),
                ".pyc files left in the scratch tree: %s (expected none)" % left]


def part_c(tmp):
    module = load(VALIDATE)
    original = module.run_command
    verdicts = {}
    try:
        for label, stdout in (("no errors key", '{"files_checked": 3, "results": []}'),
                              ("errors 0", '{"files_checked": 3, "errors": 0, "warnings": 2, "results": []}'),
                              ("errors 2", '{"files_checked": 3, "errors": 2, "results": []}')):
            module.run_command = lambda cmd, capture_output=True, _s=stdout: (0, _s, "")
            verdicts[label] = module.check_script_contract(Path(HUB))[0]
    finally:
        module.run_command = original
    ok = verdicts == {"no errors key": False, "errors 0": True, "errors 2": False}
    return ok, ["check_script_contract verdicts: %s (expected no-errors-key False, 0 True, 2 False)" % verdicts]


def part_d(tmp):
    msgs = []
    if not os.path.isfile(TEST):
        return False, ["tests/test_validate_repo_gates.py does not exist"]
    code, out, err = run([sys.executable, TEST])
    msgs.append("tests/test_validate_repo_gates.py exit %d: %s" % (code, (err.strip().split("\n") or [""])[-1]))
    with open(TEST, encoding="utf-8") as handle:
        body = handle.read()
    msgs.append("reads HUB_VALIDATE_REPO: %s" % ("HUB_VALIDATE_REPO" in body))
    code_b, _, err_b = run([sys.executable, TEST], {"HUB_VALIDATE_REPO": os.path.join(BASELINE, "validate_repo.py")})
    msgs.append("against the baseline validate_repo.py exit %d (expected non-zero): %s"
                % (code_b, (err_b.strip().split("\n") or [""])[-1]))
    code_r, _, err_r = run([sys.executable, "-m", "unittest", "tests.test_validate_repo_registration"])
    msgs.append("tests.test_validate_repo_registration exit %d" % code_r)
    return code == 0 and "HUB_VALIDATE_REPO" in body and code_b != 0 and code_r == 0, msgs


def part_e(tmp):
    code, out, err = run([sys.executable, os.path.join(HUB, "scripts", "script_contract_linter.py"),
                          VALIDATE, TEST, "--json"])
    try:
        errors = json.loads(out).get("errors")
    except ValueError:
        errors = None
    return errors == 0, ["script contract errors on validate_repo.py and its test: %s" % errors]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    args = ap.parse_args()
    tmp = tempfile.mkdtemp(prefix="hub-tlg-108-")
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
                print("  " + str(m).encode("ascii", "replace").decode("ascii"))
        print("HUB-TLG-108: %s" % ("PASS" if passed else "FAIL"))
    return 0 if passed else 1


PYCACHE = tempfile.mkdtemp(prefix="hub-tlg-108-pycache-")

if __name__ == "__main__":
    sys.exit(main())
