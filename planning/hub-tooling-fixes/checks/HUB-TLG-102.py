"""Acceptance check of HUB-TLG-102 (compiler: orphan files and interrupted runs).

Run from the hub root: py planning/hub-tooling-fixes/checks/HUB-TLG-102.py [--json]
Drives scripts/agent_compiler.py as a subprocess on copies of tests/fixtures/compiler in scratch
folders; never touches the hub's own .claude/ or .agents/. Parts A-F map to the spec's A1-A6.
Exit 0 only when every part passes. Stdlib only.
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
BASELINE = os.path.join(HUB, "planning", "hub-tooling-fixes", "baseline", "HUB-TLG-102")
SKILL = "fx-skill"
SKILL_DIRS = (".claude/skills", ".agents/skills")

# Runs the compiler in-process with one primitive patched (SEC101-06: the <report>.pending journal
# is not counted, so each mode lands on the compiler's real outputs). MODE kill: os._exit(9) right
# after the first successful write of an output (a hard kill: no finally, no except). MODE fail:
# OSError on the second output write. MODE failremove: OSError on the second removal of an output.
WRAPPER = r'''
import os, sys
sys.path.insert(0, %(scripts)r)
import agent_compiler as ac
mode = %(mode)r
state = {"w": 0, "r": 0}
real_write = ac._write_atomic
real_remove = os.remove
def is_output(path):
    return not (path.endswith(getattr(ac, "PENDING_SUFFIX", ".pending")) or path.endswith(".tmp"))
def patched_write(path, data):
    if is_output(path):
        state["w"] += 1
        if mode == "fail" and state["w"] == 2:
            raise OSError(13, "injected write failure")
    real_write(path, data)
    if mode == "kill" and is_output(path) and state["w"] == 1:
        os._exit(9)
def patched_remove(path, *a, **k):
    if is_output(str(path)):
        state["r"] += 1
        if mode == "failremove" and state["r"] == 2:
            raise OSError(13, "injected removal failure")
    return real_remove(path, *a, **k)
ac._write_atomic = patched_write
os.remove = patched_remove
code = ac.main(sys.argv[1:])
sys.stderr.write("WRAPPER writes=%%d removes=%%d\n" %% (state["w"], state["r"]))
sys.exit(code)
'''


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=HUB)
    return proc.returncode, proc.stdout.decode("utf-8", "replace"), proc.stderr.decode("utf-8", "replace")


def setup(tmp):
    src, skills, root = (os.path.join(tmp, n) for n in ("src", "skills", "out"))
    shutil.copytree(os.path.join(FIX, "sources"), src)
    shutil.copytree(os.path.join(FIX, "skills"), skills)
    return src, skills, root


def compile_(src, skills, root, *extra, **kw):
    cmd = [sys.executable, CLI, "--sources", src, "--all", "--root", root, "--skills-dir", skills, "--json"]
    if kw.get("wrapper"):
        wrapper = os.path.join(os.path.dirname(root), "wrapper_%s.py" % kw["wrapper"])
        with open(wrapper, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(WRAPPER % {"scripts": os.path.dirname(CLI), "mode": kw["wrapper"]})
        cmd[1] = wrapper
    code, out, err = run(cmd + list(extra))
    try:
        result = json.loads(out)
    except ValueError:
        result = {"unparsed": (out or err)[-300:]}
    if kw.get("counts"):
        found = re.search(r"WRAPPER writes=(\d+) removes=(\d+)", err)
        counts = {"writes": int(found.group(1)), "removes": int(found.group(2))} if found else {}
        return code, result, counts
    return code, result


def tree(root):
    found = {}
    for base, _, files in os.walk(root):
        for name in files:
            path = os.path.join(base, name)
            with open(path, "rb") as handle:
                found[os.path.relpath(path, root).replace(os.sep, "/")] = hashlib.sha256(handle.read()).hexdigest()
    return found


def codes(result):
    return sorted(set(e.get("code") for e in result.get("errors", [])))


def skill_extra_file(skills):
    """A file of the fixture skill other than SKILL.md, as a '/'-separated path inside the skill."""
    base = os.path.join(skills, SKILL)
    names = sorted(os.path.relpath(os.path.join(d, n), base).replace(os.sep, "/")
                   for d, _, files in os.walk(base) for n in files)
    names = [n for n in names if n != "SKILL.md"]
    return names[0] if names else None


def part_a(tmp):
    """A1: a file removed from a skill's source is removed from both registrations by one compile."""
    src, skills, root = setup(tmp)
    code1, _ = compile_(src, skills, root)
    name = skill_extra_file(skills)
    if code1 != 0 or not name:
        return False, ["setup compile exit %d, removable skill file %r" % (code1, name)]
    os.remove(os.path.join(skills, SKILL, *name.split("/")))
    code2, res2 = compile_(src, skills, root)
    left = [d for d in SKILL_DIRS if os.path.exists(os.path.join(root, d, SKILL, *name.split("/")))]
    code3, res3 = compile_(src, skills, root, "--check")
    ok = code2 == 0 and not left and code3 == 0 and not res3.get("drift")
    return ok, ["compile after removing %s/%s exit %d errors %s" % (SKILL, name, code2, codes(res2)),
                "orphan copies left: %s (expected none)" % left,
                "--check exit %d drift %s (expected 0, [])" % (code3, res3.get("drift"))]


def part_b(tmp):
    """A2: an agent source removed in an --all run takes its outputs, its report entry and the skill
    folders no remaining agent lists with it; --check is clean."""
    src, skills, root = setup(tmp)
    code1, _ = compile_(src, skills, root)
    users = []
    for name in sorted(os.listdir(src)):
        with open(os.path.join(src, name), encoding="utf-8") as handle:
            if "skills/%s" % SKILL in handle.read():
                users.append(name)
    for name in users:
        os.remove(os.path.join(src, name))
    code2, res2 = compile_(src, skills, root)
    gone = [n[:-3] for n in users]
    left = [p for p in tree(root) if any(p.endswith("agents/%s.md" % g) for g in gone)
            or any(p.startswith("%s/%s/" % (d, SKILL)) for d in SKILL_DIRS)]
    report_path = os.path.join(root, "scripts", "harness", "compile-report.json")
    try:
        with open(report_path, encoding="utf-8") as handle:
            report = json.load(handle)
        in_report = [a["name"] for a in report.get("agents", []) if a.get("name") in gone]
        skill_in_report = SKILL in report.get("skills", {})
    except (OSError, ValueError) as exc:
        in_report, skill_in_report = ["report unreadable: %s" % exc], True
    code3, res3 = compile_(src, skills, root, "--check")
    ok = code1 == 0 and code2 == 0 and not left and not in_report and not skill_in_report \
        and code3 == 0 and not res3.get("drift")
    return ok, ["removed sources %s; compile exit %d errors %s" % (users, code2, codes(res2)),
                "outputs left: %s (expected none)" % left,
                "report entries left: %s, skill still recorded: %s (expected none, False)" % (in_report, skill_in_report),
                "--check exit %d drift %s" % (code3, res3.get("drift"))]


def part_c(tmp):
    """A3: nothing else is removed - a file in a folder the compiler never recorded survives, an
    unrecorded file inside a recorded skill folder is still refused (E-OUTPUT-FOREIGN) and kept,
    and an --agent subset run removes nothing outside its own agents' skills."""
    src, skills, root = setup(tmp)
    compile_(src, skills, root)
    foreign = os.path.join(root, ".claude", "skills", "not-compiled", "keep.md")
    os.makedirs(os.path.dirname(foreign))
    with open(foreign, "w") as handle:
        handle.write("hand made\n")
    code1, res1 = compile_(src, skills, root)
    survived = os.path.isfile(foreign)
    hand = os.path.join(root, ".claude", "skills", SKILL, "hand-added.md")
    with open(hand, "w") as handle:
        handle.write("hand added\n")
    code2, res2 = compile_(src, skills, root)
    kept = os.path.isfile(hand)
    os.remove(hand)
    recorded = os.path.join(root, ".claude", "skills", SKILL, "SKILL.md")
    with open(recorded, "rb") as handle:
        original = handle.read()
    with open(recorded, "ab") as handle:
        handle.write(b"\nhand edit\n")
    code_h, res_h = compile_(src, skills, root)
    with open(recorded, "rb") as handle:
        edit_kept = handle.read().endswith(b"hand edit\n")
    with open(recorded, "wb") as handle:
        handle.write(original)
    before = tree(root)
    one = sorted(os.listdir(src))[0]
    code3, out3, err3 = run([sys.executable, CLI, "--agent", os.path.join(src, one), "--root", root,
                             "--skills-dir", skills, "--json"])
    after = tree(root)
    removed = sorted(set(before) - set(after))
    ok = code1 == 0 and survived and code2 == 1 and "E-OUTPUT-FOREIGN" in codes(res2) and kept \
        and code_h == 1 and "E-OUTPUT-FOREIGN" in codes(res_h) and edit_kept \
        and code3 == 0 and not removed
    return ok, ["foreign folder file survives a compile: %s (exit %d)" % (survived, code1),
                "unrecorded file in a recorded folder: exit %d codes %s kept %s (expected 1, E-OUTPUT-FOREIGN, True)"
                % (code2, codes(res2), kept),
                "hand edit of a recorded file: exit %d codes %s kept %s (expected 1, E-OUTPUT-FOREIGN, True)"
                % (code_h, codes(res_h), edit_kept),
                "--agent %s run exit %d removed %s (expected 0, none)" % (one, code3, removed)]


def part_d(tmp):
    """A4: a run killed after its first write leaves a state the next compile accepts: exit 0, then
    --check clean (DV-21: today the next run reads the compiler's own file as a hand edit)."""
    src, skills, root = setup(tmp)
    code1, _ = compile_(src, skills, root)
    target = os.path.join(skills, SKILL, "SKILL.md")
    with open(target, "a", encoding="utf-8", newline="\n") as handle:
        handle.write("\nOne more line.\n")
    code_k, _ = compile_(src, skills, root, wrapper="kill")
    code2, res2 = compile_(src, skills, root)
    code3, res3 = compile_(src, skills, root, "--check")
    ok = code1 == 0 and code_k == 9 and code2 == 0 and code3 == 0 and not res3.get("drift")
    return ok, ["killed run exit %d (expected 9)" % code_k,
                "next compile exit %d errors %s (expected 0, none)" % (code2, codes(res2)),
                "--check exit %d drift %s" % (code3, res3.get("drift"))]


def part_e(tmp):
    """A5: a write error and a removal error inside a run each roll back every write and every
    removal of that run: the tree is byte-identical to before, the run exits 1 with
    E-WRITE-FAILED, and a clean compile follows."""
    msgs, ok = [], True
    for mode in ("fail", "failremove"):
        sub = os.path.join(tmp, mode)
        os.makedirs(sub)
        src, skills, root = setup(sub)
        compile_(src, skills, root)
        name = skill_extra_file(skills)
        os.remove(os.path.join(skills, SKILL, *name.split("/")))
        with open(os.path.join(skills, SKILL, "SKILL.md"), "a", encoding="utf-8", newline="\n") as handle:
            handle.write("\nChanged.\n")
        before = tree(root)
        code_f, res_f, counts = compile_(src, skills, root, wrapper=mode, counts=True)
        after = tree(root)
        diff = sorted(p for p in set(before) | set(after) if before.get(p) != after.get(p))
        code2, _ = compile_(src, skills, root)
        code3, res3 = compile_(src, skills, root, "--check")
        reached = counts.get("removes", 0) >= 2 if mode == "failremove" else counts.get("writes", 0) >= 2
        good = code_f == 1 and "E-WRITE-FAILED" in codes(res_f) and not diff and code2 == 0 and code3 == 0 and reached
        ok = ok and good
        msgs += ["%s: failing run exit %d codes %s, primitive calls %s (the injection point must be reached)"
                 % (mode, code_f, codes(res_f), counts),
                 "%s: paths changed by the failed run: %s (expected none)" % (mode, diff),
                 "%s: next compile exit %d, --check exit %d drift %s" % (mode, code2, code3, res3.get("drift"))]
    return ok, msgs


def part_f(tmp):
    """A6: the compiler suite is green, gained tests, and the new tests fail on the baseline."""
    msgs = []
    code, out, err = run([sys.executable, "-m", "unittest", "tests.test_agent_compiler"])
    msgs.append("current suite exit %d: %s" % (code, (err.strip().split("\n") or [""])[-1]))
    now_path = os.path.join(HUB, "tests", "test_agent_compiler.py")
    base_path = os.path.join(BASELINE, "test_agent_compiler.py")
    with open(now_path, encoding="utf-8") as handle:
        text = handle.read()
    with open(base_path, encoding="utf-8") as handle:
        base_text = handle.read()
    n_now, n_base = text.count("    def test_"), base_text.count("    def test_")
    a_now, a_base = text.count("self.assert"), base_text.count("self.assert")
    msgs.append("tests %d now / %d baseline; assertions %d now / %d baseline" % (n_now, n_base, a_now, a_base))
    ok = code == 0 and n_now > n_base and a_now >= a_base
    line = 'SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")'
    if text.count(line) != 1:
        msgs.append("cannot retarget the test file: SCRIPTS_DIR line changed")
        return False, msgs
    results = {}
    for label, compiler in (("control", CLI), ("baseline", os.path.join(BASELINE, "agent_compiler.py"))):
        scripts = os.path.join(tmp, label, "scripts")
        shutil.copytree(os.path.dirname(CLI), scripts, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(compiler, os.path.join(scripts, "agent_compiler.py"))
        tests = os.path.join(tmp, label, "tests")
        os.makedirs(tests)
        retarget = os.path.join(tests, "test_retargeted.py")
        with open(retarget, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text.replace('REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))',
                                      "REPO_ROOT = %r" % HUB).replace(line, "SCRIPTS_DIR = %r" % scripts))
        code_r, _, err_r = run([sys.executable, retarget])
        results[label] = code_r
        msgs.append("suite against the %s compiler exit %d: %s" % (label, code_r, (err_r.strip().split("\n") or [""])[-1]))
    return ok and results["control"] == 0 and results["baseline"] != 0, msgs


def part_g(tmp):
    # The hub's own registration is recompiled by the orchestrator at integration, not here.
    code, out, err = run([sys.executable, os.path.join("scripts", "script_contract_linter.py"),
                          os.path.join("scripts", "agent_compiler.py"), "--strict"])
    return code == 0, ["script contract exit %d" % code]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    args = ap.parse_args()
    tmp = tempfile.mkdtemp(prefix="hub-tlg-102-")
    results = {}
    try:
        for name, fn in (("A", part_a), ("B", part_b), ("C", part_c), ("D", part_d), ("E", part_e),
                         ("F", part_f), ("G", part_g)):
            sub = os.path.join(tmp, name)
            os.makedirs(sub)
            try:
                ok, msgs = fn(sub)
            except Exception as exc:  # a crash of the check is a FAIL with its reason
                ok, msgs = False, ["check crashed: %r" % exc]
            results[name] = {"pass": ok, "detail": msgs}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    passed = all(r["pass"] for r in results.values())
    if args.json:
        print(json.dumps({"passed": passed, "parts": results}, indent=1))
    else:
        for name, r in results.items():
            print("part %s: %s" % (name, "PASS" if r["pass"] else "FAIL"))
            for m in r["detail"]:
                print("  " + m.encode("ascii", "replace").decode("ascii"))
        print("HUB-TLG-102: %s" % ("PASS" if passed else "FAIL"))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
