"""Acceptance check of HUB-TLG-302 (the contract linter refuses a run that checked nothing; the hub SKILL.md sentence).
Run from the hub root: py planning/hub-backlog-1/checks/HUB-TLG-302.py   Stdlib only.

A1  a run over targets that hold no .py file exits 2 (with and without --strict), never PASS
A2  an empty target next to a real one is named on stderr, and the run still lints the real one
A3  validate_repo.py (plain run) still passes its script-contract section
A4  skills/subagent-briefing/SKILL.md has a paragraph naming the '### Granted paths' section and SB4
A5  the linter suite is green, gained tests, and fails against the baseline linter
A6  script contract (--strict) on the linter and its test file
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
BASELINE = os.path.join(HUB, "planning", "hub-backlog-1", "baseline")
PYCACHE = tempfile.mkdtemp(prefix="hub-tlg-302-pycache-")


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPYCACHEPREFIX=PYCACHE)
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=HUB)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def main():
    tmp = tempfile.mkdtemp(prefix="hub-tlg-302-")
    results = []
    try:
        empty = os.path.join(tmp, "empty")
        docs = os.path.join(tmp, "docs")
        real = os.path.join(tmp, "real")
        for d in (empty, docs, real):
            os.makedirs(d)
        open(os.path.join(docs, "README.md"), "w").write("# docs\n")
        open(os.path.join(real, "tool.py"), "w").write(
            '"""Tool."""\nimport argparse\n\n\ndef main():\n    p = argparse.ArgumentParser(description="t")\n'
            '    p.add_argument("--json", action="store_true", help="json")\n    p.parse_args()\n\n\n'
            'if __name__ == "__main__":\n    main()\n')
        codes = {}
        for label, args in (("empty folder", [empty]), ("docs-only folder", [docs]), ("empty folder --strict", [empty, "--strict"]),
                            ("docs-only --strict --json", [docs, "--strict", "--json"])):
            codes[label] = run([sys.executable, "-B", LINTER] + args)[0]
        a1 = all(c == 2 for c in codes.values())
        results.append(("A1", a1, "exit codes on targets with no .py file: %s (expected all 2)" % codes))
        c2, out2, err2 = run([sys.executable, "-B", LINTER, empty, real, "--json"])
        try:
            checked = json.loads(out2).get("files_checked")
        except ValueError:
            checked = None
        named = "empty" in err2
        a2 = c2 in (0, 1) and checked == 1 and named
        results.append(("A2", a2, "empty target next to a real one: exit %d, files_checked %s, empty target named on stderr %s"
                        % (c2, checked, named)))
        c3, out3, _ = run([sys.executable, "-B", os.path.join(HUB, "scripts", "validate_repo.py"), "--json"])
        try:
            sc = json.loads(out3)["script_contract"]
            a3 = sc.get("passed") is True and sc["results"].get("files_checked", 0) > 0
            detail3 = "passed %s, files %s" % (sc.get("passed"), sc["results"].get("files_checked"))
        except (ValueError, KeyError, TypeError):
            a3, detail3 = False, "unparseable"
        results.append(("A3", a3, "validate_repo script contract: %s (exit %d)" % (detail3, c3)))
        text = open(os.path.join(HUB, "skills", "subagent-briefing", "SKILL.md"), encoding="utf-8").read()
        paras = [p for p in re.split(r"\n\s*\n", text) if "### Granted paths" in p and "SB4" in p]
        results.append(("A4", bool(paras), "SKILL.md paragraphs naming '### Granted paths' and SB4: %d" % len(paras)))
        tests = os.path.join(HUB, "tests", "test_script_contract_linter.py")
        now = open(tests, encoding="utf-8").read()
        base = open(os.path.join(BASELINE, "test_script_contract_linter.py"), encoding="utf-8").read()
        n_now, n_base = now.count("    def test_"), base.count("    def test_")
        c5, _, err5 = run([sys.executable, "-B", "-m", "unittest", "tests.test_script_contract_linter"])
        line = 'SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")'
        retarget_codes = {}
        if now.count(line) == 1:
            for label, linter in (("control", LINTER), ("baseline", os.path.join(BASELINE, "script_contract_linter.py"))):
                scripts = os.path.join(tmp, label, "scripts")
                os.makedirs(scripts)
                shutil.copy(linter, os.path.join(scripts, "script_contract_linter.py"))
                tdir = os.path.join(tmp, label, "tests")
                os.makedirs(tdir)
                path = os.path.join(tdir, "test_retargeted.py")
                with open(path, "w", encoding="utf-8", newline="\n") as handle:
                    handle.write(now.replace('REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))',
                                             "REPO_ROOT = %r" % HUB).replace(line, "SCRIPTS_DIR = %r" % scripts))
                retarget_codes[label] = run([sys.executable, "-B", path])[0]
        a5 = c5 == 0 and n_now > n_base and retarget_codes.get("control") == 0 and retarget_codes.get("baseline", 0) != 0
        results.append(("A5", a5, "linter suite exit %d; tests %d now / %d baseline; retargeted %s (control 0, baseline non-zero)"
                        % (c5, n_now, n_base, retarget_codes)))
        c6 = run([sys.executable, "-B", LINTER, LINTER, tests, "--strict"])[0]
        results.append(("A6", c6 == 0, "script contract --strict exit %d" % c6))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        shutil.rmtree(PYCACHE, ignore_errors=True)
    ok = all(r[1] for r in results)
    for rid, good, msg in results:
        print("%s %s - %s" % (rid, "PASS" if good else "FAIL", msg))
    print("HUB-TLG-302: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
