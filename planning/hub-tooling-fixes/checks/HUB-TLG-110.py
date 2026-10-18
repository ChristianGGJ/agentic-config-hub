"""Acceptance check of HUB-TLG-110 (agent_compiler.py: SEC101-07 failed restores named, SEC101-08 links refused).

Run from the hub root: py planning/hub-tooling-fixes/checks/HUB-TLG-110.py [--json]
Drives scripts/agent_compiler.py on copies of tests/fixtures/compiler in scratch folders. Parts map to the
spec's A1-A5. Exit 0 only when every part passes. Stdlib only.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HUB = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
CLI = os.path.join(HUB, "scripts", "agent_compiler.py")
FIX = os.path.join(HUB, "tests", "fixtures", "compiler")
BASELINE = os.path.join(HUB, "planning", "hub-tooling-fixes", "baseline", "HUB-TLG-110")
BASELINE_C2 = os.path.join(HUB, "planning", "hub-tooling-fixes", "baseline", "HUB-TLG-110-c2")
SKILL = "fx-skill"

# MODE restorefail: the second output write raises OSError (the run fails), and every later write to the
# path of the first output write - the restore - raises too. The run must name that path.
WRAPPER = r'''
import os, sys
sys.path.insert(0, %(scripts)r)
import agent_compiler as ac
state = {"w": 0, "first": None}
real = ac._write_atomic
def is_output(path):
    return not (path.endswith(getattr(ac, "PENDING_SUFFIX", ".pending")) or path.endswith(".tmp"))
def patched(path, data):
    if is_output(path):
        state["w"] += 1
        if state["w"] == 1:
            state["first"] = path
        elif state["w"] == 2:
            raise OSError(13, "injected write failure")
        elif path == state["first"]:
            raise OSError(13, "injected restore failure")
    real(path, data)
ac._write_atomic = patched
code = ac.main(sys.argv[1:])
sys.stderr.write("WRAPPER first=%%s\n" %% state["first"])
sys.exit(code)
'''


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPYCACHEPREFIX=PYCACHE)
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=HUB)
    return proc.returncode, proc.stdout.decode("utf-8", "replace"), proc.stderr.decode("utf-8", "replace")


def setup(tmp):
    src, skills, root = (os.path.join(tmp, n) for n in ("src", "skills", "out"))
    shutil.copytree(os.path.join(FIX, "sources"), src)
    shutil.copytree(os.path.join(FIX, "skills"), skills)
    return src, skills, root


# Runs the compiler as a Python without os.path.isjunction would (3.8-3.11): the attribute is removed.
NOJUNCTION = r'''
import os, sys
if hasattr(os.path, "isjunction"):
    del os.path.isjunction
sys.path.insert(0, %(scripts)r)
import agent_compiler as ac
sys.exit(ac.main(sys.argv[1:]))
'''


def compile_(src, skills, root, *extra, cli=CLI, wrapper=False, nojunction=False):
    cmd = [sys.executable, cli, "--sources", src, "--all", "--root", root, "--skills-dir", skills, "--json"]
    if wrapper or nojunction:
        path = os.path.join(os.path.dirname(root), "wrapper.py" if wrapper else "nojunction.py")
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write((WRAPPER if wrapper else NOJUNCTION) % {"scripts": os.path.dirname(cli)})
        cmd[1] = path
    code, out, err = run(cmd + list(extra))
    try:
        result = json.loads(out)
    except ValueError:
        result = {"unparsed": (out or err)[-300:]}
    return code, result, err


def tree(root):
    found = {}
    for base, _, files in os.walk(root):
        for name in files:
            path = os.path.join(base, name)
            with open(path, "rb") as handle:
                found[os.path.relpath(path, root).replace(os.sep, "/")] = hashlib.sha256(handle.read()).hexdigest()
    return found


def part_a(tmp, cli=CLI):
    """A1 (SEC101-07): a restore that fails is named in the E-WRITE-FAILED message, not hidden behind 'every
    file of this run was rolled back'."""
    src, skills, root = setup(tmp)
    compile_(src, skills, root, cli=cli)
    with open(os.path.join(skills, SKILL, "SKILL.md"), "a", encoding="utf-8", newline="\n") as handle:
        handle.write("\nChanged.\n")
    code, result, err = compile_(src, skills, root, cli=cli, wrapper=True)
    first = (re.search(r"WRAPPER first=(.*)", err) or re.search("(?!)", "")) and re.search(r"WRAPPER first=(.*)", err).group(1).strip()
    errors = [e for e in result.get("errors", []) if e.get("code") == "E-WRITE-FAILED"]
    message = errors[0]["message"] if errors else ""
    rel = os.path.relpath(first, root).replace(os.sep, "/") if first and first != "None" else None
    named = bool(rel) and (rel in message.replace("\\", "/") or first in message)
    claims_all = "every file of this run was rolled back" in message
    ok = code == 1 and bool(errors) and named and not claims_all
    return ok, ["run exit %d, E-WRITE-FAILED present %s" % (code, bool(errors)),
                "restore of %s failed; message names it: %s; message still claims a full rollback: %s"
                % (rel, named, claims_all),
                "message: %s" % message[:220]]


def junction(link, target):
    proc = subprocess.run(["cmd", "/c", "mklink", "/J", link, target], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return proc.returncode == 0 and os.path.isdir(link)


def part_b(tmp, cli=CLI):
    """A2 (SEC101-08): a recorded skill folder that is a junction is refused (E-OUTPUT-FOREIGN) and nothing is
    removed through it, although every file behind it matches the report."""
    src, skills, root = setup(tmp)
    code1, _, _ = compile_(src, skills, root, cli=cli)
    folder = os.path.join(root, ".claude", "skills", SKILL)
    outside = os.path.join(tmp, "outside", SKILL)
    shutil.copytree(folder, outside)
    shutil.rmtree(folder)
    if not junction(folder, outside):
        return False, ["could not create a junction for the test (environment)"]
    names = sorted(os.path.relpath(os.path.join(d, f), os.path.join(skills, SKILL)).replace(os.sep, "/")
                   for d, _, fs in os.walk(os.path.join(skills, SKILL)) for f in fs)
    orphan = [n for n in names if n != "SKILL.md"][0]
    os.remove(os.path.join(skills, SKILL, *orphan.split("/")))
    before = tree(outside)
    code2, result, _ = compile_(src, skills, root, cli=cli)
    after = tree(outside)
    codes = sorted(set(e.get("code") for e in result.get("errors", [])))
    link_survived = os.path.lexists(folder)
    if link_survived:
        os.rmdir(folder)  # removes the junction only, never the files behind it
    ok = code1 == 0 and code2 == 1 and "E-OUTPUT-FOREIGN" in codes and before == after and link_survived
    return ok, ["compile with .claude/skills/%s as a junction: exit %d codes %s (expected 1, E-OUTPUT-FOREIGN)"
                % (SKILL, code2, codes),
                "files behind the junction unchanged: %s (the orphan %s must not be removed through it); "
                "junction still in place: %s" % (before == after, orphan, link_survived)]


def part_c(tmp):
    """A3: both parts FAIL against the baseline compiler (the defects are real)."""
    scripts = os.path.join(tmp, "scripts")
    shutil.copytree(os.path.dirname(CLI), scripts, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(os.path.join(BASELINE, "agent_compiler.py"), os.path.join(scripts, "agent_compiler.py"))
    base_cli = os.path.join(scripts, "agent_compiler.py")
    os.makedirs(os.path.join(tmp, "a"))
    os.makedirs(os.path.join(tmp, "b"))
    ok_a, msg_a = part_a(os.path.join(tmp, "a"), base_cli)
    ok_b, msg_b = part_b(os.path.join(tmp, "b"), base_cli)
    return (not ok_a) and (not ok_b), ["baseline part A passes: %s (expected False): %s" % (ok_a, msg_a[1]),
                                       "baseline part B passes: %s (expected False): %s" % (ok_b, msg_b[0])]


def part_d(tmp):
    """A4: the compiler suite is green and gained tests; HUB-TLG-102's acceptance still passes."""
    msgs = []
    code, out, err = run([sys.executable, "-m", "unittest", "tests.test_agent_compiler"])
    msgs.append("compiler suite exit %d: %s" % (code, (err.strip().split("\n") or [""])[-1]))
    with open(os.path.join(HUB, "tests", "test_agent_compiler.py"), encoding="utf-8") as handle:
        now = handle.read()
    # cycle 2 (D-3): the suite must gain tests over the cycle-1 result too, not only over HEAD b7f51ff
    with open(os.path.join(BASELINE_C2, "test_agent_compiler.py"), encoding="utf-8") as handle:
        base = handle.read()
    n_now, n_base = now.count("    def test_"), base.count("    def test_")
    a_now, a_base = now.count("self.assert"), base.count("self.assert")
    msgs.append("tests %d now / %d at the cycle-2 baseline; assertions %d now / %d" % (n_now, n_base, a_now, a_base))
    code_102, _, _ = run([sys.executable, os.path.join(HUB, "planning", "hub-tooling-fixes", "checks", "HUB-TLG-102.py")])
    msgs.append("HUB-TLG-102 acceptance exit %d" % code_102)
    return code == 0 and n_now > n_base and a_now >= a_base and code_102 == 0, msgs


def part_e(tmp):
    code, out, err = run([sys.executable, os.path.join(HUB, "scripts", "script_contract_linter.py"), CLI, "--strict"])
    return code == 0, ["script contract (--strict) exit %d" % code]


def registered_files(folder):
    return sorted(os.path.relpath(os.path.join(d, f), folder).replace(os.sep, "/")
                  for d, _, fs in os.walk(folder) for f in fs)


def part_f(tmp, cli=CLI):
    """A6 (SEC102-01): a junction one level BELOW a recorded skill folder is refused (E-OUTPUT-FOREIGN);
    nothing behind it is written or removed, and the junction stays."""
    src, skills, root = setup(tmp)
    code1, _, _ = compile_(src, skills, root, cli=cli)
    sub = os.path.join(root, ".claude", "skills", SKILL, "references")
    outside = os.path.join(tmp, "outside-references")
    shutil.copytree(sub, outside)
    shutil.rmtree(sub)
    if not junction(sub, outside):
        return False, ["could not create a junction for the test (environment)"]
    os.remove(os.path.join(skills, SKILL, "references", "notes.md"))
    before = tree(outside)
    code2, result, _ = compile_(src, skills, root, cli=cli)
    after = tree(outside)
    codes = sorted(set(e.get("code") for e in result.get("errors", [])))
    kept = os.path.lexists(sub)
    if kept:
        os.rmdir(sub)
    ok = code1 == 0 and code2 == 1 and "E-OUTPUT-FOREIGN" in codes and before == after and kept
    return ok, ["compile with .claude/skills/%s/references as a junction: exit %d codes %s (expected 1, E-OUTPUT-FOREIGN)"
                % (SKILL, code2, codes),
                "files behind the junction unchanged: %s; junction still in place: %s" % (before == after, kept)]


def part_g(tmp, cli=CLI):
    """A7 (SEC102-02): a recorded skill folder that is a junction pointing INSIDE the root is refused, both
    with os.path.isjunction and without it (Python 3.8-3.11); nothing behind it changes."""
    msgs, ok = [], True
    for label, nojunction in (("isjunction available", False), ("isjunction removed", True)):
        sub = os.path.join(tmp, label.split()[1])
        os.makedirs(sub)
        src, skills, root = setup(sub)
        code1, _, _ = compile_(src, skills, root, cli=cli)
        folder = os.path.join(root, ".claude", "skills", SKILL)
        inside = os.path.join(root, "mirror", SKILL)
        shutil.copytree(folder, inside)
        shutil.rmtree(folder)
        if not junction(folder, inside):
            return False, ["could not create a junction for the test (environment)"]
        orphan = [n for n in registered_files(os.path.join(skills, SKILL)) if n != "SKILL.md"][0]
        os.remove(os.path.join(skills, SKILL, *orphan.split("/")))
        before = tree(inside)
        code2, result, _ = compile_(src, skills, root, cli=cli, nojunction=nojunction)
        after = tree(inside)
        codes = sorted(set(e.get("code") for e in result.get("errors", [])))
        kept = os.path.lexists(folder)
        if kept:
            os.rmdir(folder)
        good = code1 == 0 and code2 == 1 and "E-OUTPUT-FOREIGN" in codes and before == after and kept
        ok = ok and good
        msgs.append("%s: exit %d codes %s, files behind unchanged %s, junction kept %s (expected 1, E-OUTPUT-FOREIGN, "
                    "True, True)" % (label, code2, codes, before == after, kept))
    return ok, msgs


def part_h(tmp):
    """A8: parts F and G FAIL against the cycle-1 compiler (the cycle-2 defects are real)."""
    scripts = os.path.join(tmp, "scripts")
    shutil.copytree(os.path.dirname(CLI), scripts, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(os.path.join(BASELINE_C2, "agent_compiler.py"), os.path.join(scripts, "agent_compiler.py"))
    base_cli = os.path.join(scripts, "agent_compiler.py")
    os.makedirs(os.path.join(tmp, "f"))
    os.makedirs(os.path.join(tmp, "g"))
    ok_f, msg_f = part_f(os.path.join(tmp, "f"), base_cli)
    ok_g, msg_g = part_g(os.path.join(tmp, "g"), base_cli)
    return (not ok_f) and (not ok_g), ["cycle-1 compiler part F passes: %s (expected False): %s" % (ok_f, msg_f[0]),
                                       "cycle-1 compiler part G passes: %s (expected False): %s" % (ok_g, msg_g[-1])]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    args = ap.parse_args()
    tmp = tempfile.mkdtemp(prefix="hub-tlg-110-")
    results = {}
    try:
        for name, fn in (("A", part_a), ("B", part_b), ("C", part_c), ("D", part_d), ("E", part_e),
                         ("F", part_f), ("G", part_g), ("H", part_h)):
            sub = os.path.join(tmp, name)
            os.makedirs(sub)
            try:
                ok, msgs = fn(sub)
            except Exception as exc:  # a crash of the check is a FAIL with its reason
                ok, msgs = False, ["check crashed: %r" % exc]
            results[name] = {"pass": ok, "detail": msgs}
    finally:
        for base, dirs, _ in os.walk(tmp):  # unlink any junction left behind before deleting the tree
            for d in dirs:
                path = os.path.join(base, d)
                if getattr(os.path, "isjunction", lambda p: False)(path) or os.path.islink(path):
                    os.rmdir(path)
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
        print("HUB-TLG-110: %s" % ("PASS" if passed else "FAIL"))
    return 0 if passed else 1


PYCACHE = tempfile.mkdtemp(prefix="hub-tlg-110-pycache-")

if __name__ == "__main__":
    sys.exit(main())
