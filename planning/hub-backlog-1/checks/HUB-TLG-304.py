"""Acceptance check of HUB-TLG-304 (harness_parity_check.py P7 uses the compiler's line-ending rule; SEC301-01).
Run from the hub root: py planning/hub-backlog-1/checks/HUB-TLG-304.py   Stdlib only; writes only in temp folders.

A1  the hub's own registration (recompiled by HUB-ARC-301): the parity check reports 0 P7 failures
A2  fixtures: compile LF, rewrite the registered copies to CRLF: P7 clean; a report written by the baseline compiler
    (raw hashes) from CRLF files: P7 clean; a real content edit of a registered copy: P7 still FAILS
A3  the parity suite is green, gained tests, and the new suite fails against the baseline parity check
A4  script contract (--strict) on the parity check and its test file
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HUB = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
PARITY = os.path.join(HUB, "scripts", "harness_parity_check.py")
CLI = os.path.join(HUB, "scripts", "agent_compiler.py")
FIX = os.path.join(HUB, "tests", "fixtures", "compiler")
BASE = os.path.join(HUB, "planning", "hub-backlog-1", "baseline")
PYCACHE = tempfile.mkdtemp(prefix="hub-tlg-304-pycache-")


def run(cmd, cwd=HUB):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPYCACHEPREFIX=PYCACHE)
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, cwd=cwd)
    return p.returncode, p.stdout.decode("utf-8", "replace")


def p7(text):
    return [l for l in text.splitlines() if "[FAIL] P7" in l]


def convert(top, mode):
    for base, _, files in os.walk(top):
        for name in files:
            path = os.path.join(base, name)
            data = open(path, "rb").read()
            if b"\x00" in data:
                continue
            lf = data.replace(b"\r\n", b"\n")
            open(path, "wb").write(lf.replace(b"\n", b"\r\n") if mode == "crlf" else lf)


def fixture(tmp, compiler=CLI, crlf=False):
    src, skills, root = (os.path.join(tmp, n) for n in ("src", "skills", "out"))
    shutil.copytree(os.path.join(FIX, "sources"), src)
    shutil.copytree(os.path.join(FIX, "skills"), skills)
    if crlf:
        convert(src, "crlf")
        convert(skills, "crlf")
    code, out = run([sys.executable, "-B", compiler, "--sources", src, "--all", "--root", root, "--skills-dir", skills, "--json"])
    return code, src, skills, root


def parity(src, skills, root, parity_script=PARITY):
    return run([sys.executable, "-B", parity_script, "--sources", src, "--root", root, "--skills-dir", skills, "--allow-skip"])


def baseline_compiler(tmp):
    scripts = os.path.join(tmp, "base-scripts")
    shutil.copytree(os.path.dirname(CLI), scripts, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(os.path.join(BASE, "agent_compiler.py"), os.path.join(scripts, "agent_compiler.py"))
    return os.path.join(scripts, "agent_compiler.py")


def main():
    tmp = tempfile.mkdtemp(prefix="hub-tlg-304-")
    results = []
    try:
        # the hub compiles its cs-* sources one by one (agents/ also holds CLAUDE.md, which is not a source)
        agents = []
        for name in sorted(os.listdir(os.path.join(HUB, "agents"))):
            if name.startswith("cs-") and name.endswith(".md"):
                agents += ["--agent", os.path.join("agents", name)]
        code, out = run([sys.executable, "-B", PARITY] + agents + ["--root", ".", "--skills-dir", "skills",
                         "--report", os.path.join("planning", "hub-orchestration", "compile-report.json"), "--allow-skip"])
        fails = p7(out)
        results.append(("A1", code == 0 and not fails, "hub parity (cs-* sources): exit %d, P7 failures %d (expected 0, 0)"
                        % (code, len(fails))))
        msgs, ok = [], True
        c, src, skills, root = fixture(os.path.join(tmp, "a"))
        for h in (".claude", ".agents"):
            convert(os.path.join(root, h), "crlf")
        pc, pout = parity(src, skills, root)
        good = c == 0 and not p7(pout)
        ok = ok and good
        msgs.append("LF compile, CRLF registered copies: P7 failures %d" % len(p7(pout)))
        os.makedirs(os.path.join(tmp, "b"))
        c, src, skills, root = fixture(os.path.join(tmp, "b"), compiler=baseline_compiler(os.path.join(tmp, "b")), crlf=True)
        pc, pout = parity(src, skills, root)
        good = c == 0 and not p7(pout)
        ok = ok and good
        msgs.append("baseline (raw-hash) report from CRLF files: P7 failures %d" % len(p7(pout)))
        c, src, skills, root = fixture(os.path.join(tmp, "c"))
        copy = os.path.join(root, ".claude", "skills", "fx-skill", "SKILL.md")
        with open(copy, "ab") as handle:
            handle.write(b"\nhand edit\n")
        pc, pout = parity(src, skills, root)
        good = pc != 0 and len(p7(pout)) >= 1
        ok = ok and good
        msgs.append("real content edit: parity exit %d, P7 failures %d (expected a failure)" % (pc, len(p7(pout))))
        results.append(("A2", ok, "; ".join(msgs)))
        tests = os.path.join(HUB, "tests", "test_harness_parity_check.py")
        now = open(tests, encoding="utf-8").read()
        base = open(os.path.join(BASE, "c2", "test_harness_parity_check.py"), encoding="utf-8").read()
        c3, out3 = run([sys.executable, "-B", "-m", "unittest", "tests.test_harness_parity_check"])
        n_now, n_base = now.count("    def test_"), base.count("    def test_")
        line = 'SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")'
        codes = {}
        if now.count(line) == 1:
            for label, script in (("control", PARITY), ("baseline", os.path.join(BASE, "c2", "harness_parity_check.py"))):
                scripts = os.path.join(tmp, label, "scripts")
                shutil.copytree(os.path.dirname(PARITY), scripts, ignore=shutil.ignore_patterns("__pycache__"))
                shutil.copy(script, os.path.join(scripts, "harness_parity_check.py"))
                tdir = os.path.join(tmp, label, "tests")
                os.makedirs(tdir)
                path = os.path.join(tdir, "test_retargeted.py")
                with open(path, "w", encoding="utf-8", newline="\n") as handle:
                    handle.write(now.replace(re.search(r"REPO_ROOT = [^\n]+", now).group(0), "REPO_ROOT = %r" % HUB)
                                 .replace(line, "SCRIPTS_DIR = %r" % scripts))
                codes[label] = run([sys.executable, "-B", path])[0]
        a3 = c3 == 0 and n_now > n_base and codes.get("control") == 0 and codes.get("baseline", 0) != 0
        results.append(("A3", a3, "parity suite exit %d; tests %d now / %d baseline; retargeted %s" % (c3, n_now, n_base, codes)))
        c4, _ = run([sys.executable, "-B", os.path.join(HUB, "scripts", "script_contract_linter.py"), PARITY, tests, "--strict"])
        results.append(("A4", c4 == 0, "script contract --strict exit %d" % c4))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        shutil.rmtree(PYCACHE, ignore_errors=True)
    ok = all(r[1] for r in results)
    for rid, good, msg in results:
        print("%s %s - %s" % (rid, "PASS" if good else "FAIL", msg))
    print("HUB-TLG-304: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
