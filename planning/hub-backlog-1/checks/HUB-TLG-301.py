"""Acceptance check of HUB-TLG-301 (agent compiler: line-ending-independent skill records; link checks on the report,
the journal and the source skill folders). Run from the hub root: py planning/hub-backlog-1/checks/HUB-TLG-301.py

Drives scripts/agent_compiler.py on copies of tests/fixtures/compiler in scratch folders; never touches the hub's
own registration. Parts map to the spec's A1-A9. Exit 0 only when every part passes. Stdlib only.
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
BASELINE = os.path.join(HUB, "planning", "hub-backlog-1", "baseline")
SKILL = "fx-skill"
BINARY = bytes(range(256)) + b"\r\n\x00\r\nbinary tail\r\n"


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPYCACHEPREFIX=PYCACHE)
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=HUB)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def setup(tmp, crlf=False, binary=False):
    src, skills, root = (os.path.join(tmp, n) for n in ("src", "skills", "out"))
    shutil.copytree(os.path.join(FIX, "sources"), src)
    shutil.copytree(os.path.join(FIX, "skills"), skills)
    if binary:
        with open(os.path.join(skills, SKILL, "assets.bin"), "wb") as handle:
            handle.write(BINARY)
    if crlf:
        convert(src, "crlf")
        convert(skills, "crlf")
    return src, skills, root


def compile_(src, skills, root, *extra, cli=CLI):
    code, out, err = run([sys.executable, "-B", cli, "--sources", src, "--all", "--root", root, "--skills-dir", skills,
                          "--json"] + list(extra))
    try:
        result = json.loads(out)
    except ValueError:
        result = {"unparsed": (out or err)[-300:], "errors": [], "warnings": []}
    return code, result


def codes(result):
    return sorted(set(e.get("code") for e in result.get("errors", [])))


def is_text(data):
    return b"\x00" not in data


def convert(top, mode):
    """What a checkout does: rewrite the line endings of every text file (git leaves binary files alone)."""
    for base, _, files in os.walk(top):
        for name in files:
            path = os.path.join(base, name)
            data = open(path, "rb").read()
            if not is_text(data):
                continue
            lf = data.replace(b"\r\n", b"\n")
            open(path, "wb").write(lf.replace(b"\n", b"\r\n") if mode == "crlf" else lf)


def tree(root):
    found = {}
    for base, _, files in os.walk(root):
        for name in files:
            path = os.path.join(base, name)
            found[os.path.relpath(path, root).replace(os.sep, "/")] = hashlib.sha256(open(path, "rb").read()).hexdigest()
    return found


def checkout_round(tmp, first, then, cli=CLI):
    """Compile with every text file in `first` line endings, convert the whole tree to `then`, then --check and
    compile again; the second compile must write nothing."""
    src, skills, root = setup(tmp, crlf=(first == "crlf"), binary=True)
    c1, r1 = compile_(src, skills, root, cli=cli)
    for top in (src, skills, root):
        convert(top, then)
    c2, r2 = compile_(src, skills, root, "--check", cli=cli)
    before = tree(root)
    c3, r3 = compile_(src, skills, root, cli=cli)
    unchanged = tree(root) == before
    ok = c1 == 0 and c2 == 0 and not r2.get("drift") and c3 == 0 and unchanged
    return ok, "%s -> %s checkout: first compile %d; --check %d drift %s; compile %d codes %s, tree unchanged %s" % (
        first, then, c1, c2, [d.get("path") for d in r2.get("drift", [])][:3], c3, codes(r3), unchanged)


def part_a(tmp):
    """A1 (SEC203-04): LF-compiled tree, CRLF checkout: --check clean, compile writes nothing."""
    ok, msg = checkout_round(tmp, "lf", "crlf")
    return ok, [msg]


def part_b(tmp):
    """A2: CRLF-compiled tree, LF checkout: --check clean, compile writes nothing."""
    ok, msg = checkout_round(tmp, "crlf", "lf")
    return ok, [msg]


def part_c(tmp):
    """A3 (Q-2 migration): a report written by the baseline compiler from CRLF files (raw-byte hashes) is accepted:
    the fixed compiler compiles with exit 0 (no E-OUTPUT-FOREIGN), rewrites the report, then --check is clean; and the
    same after an LF checkout of that tree."""
    base_cli = baseline_cli(tmp)
    msgs, ok = [], True
    for label, then in (("same checkout", None), ("after an LF checkout", "lf")):
        sub = os.path.join(tmp, label.replace(" ", "-"))
        os.makedirs(sub)
        src, skills, root = setup(sub, crlf=True, binary=True)
        c0, _ = compile_(src, skills, root, cli=base_cli)
        if then:
            for top in (src, skills, root):
                convert(top, then)
        c1, r1 = compile_(src, skills, root)
        c2, r2 = compile_(src, skills, root, "--check")
        good = c0 == 0 and c1 == 0 and c2 == 0 and not r2.get("drift")
        ok = ok and good
        msgs.append("baseline-compiled (raw hashes), %s: baseline compile %d; fixed compile %d codes %s; --check %d drift %s"
                    % (label, c0, c1, codes(r1), c2, [d.get("path") for d in r2.get("drift", [])][:3]))
    return ok, msgs


def part_d(tmp):
    """A4: a binary skill asset is copied byte for byte (never normalised), and a checkout that leaves it alone keeps
    --check clean."""
    src, skills, root = setup(tmp, binary=True)
    c1, _ = compile_(src, skills, root)
    copies = [os.path.join(root, h, "skills", SKILL, "assets.bin") for h in (".claude", ".agents")]
    exact = all(os.path.isfile(p) and open(p, "rb").read() == BINARY for p in copies)
    for top in (src, skills, root):
        convert(top, "crlf")
    c2, r2 = compile_(src, skills, root, "--check")
    return c1 == 0 and exact and c2 == 0, ["binary asset copied byte for byte: %s; --check after a CRLF checkout %d drift %s"
                                           % (exact, c2, [d.get("path") for d in r2.get("drift", [])][:3])]


def part_e(tmp):
    """A5: a real hand edit of a skill copy (content, not line endings) is still refused with E-OUTPUT-FOREIGN."""
    src, skills, root = setup(tmp)
    compile_(src, skills, root)
    copy = os.path.join(root, ".claude", "skills", SKILL, "SKILL.md")
    with open(copy, "ab") as handle:
        handle.write(b"\r\nhand edit\r\n")
    c, r = compile_(src, skills, root)
    kept = open(copy, "rb").read().endswith(b"hand edit\r\n")
    return c == 1 and "E-OUTPUT-FOREIGN" in codes(r) and kept, ["hand edit: exit %d codes %s kept %s" % (c, codes(r), kept)]


def junction(link, target):
    p = subprocess.run(["cmd", "/c", "mklink", "/J", link, target], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.returncode == 0 and os.path.isdir(link)


def part_f(tmp):
    """A6 (SEC103-03): the report folder made a junction to a folder outside the root: the compile refuses and writes
    nothing through it (no report, no journal behind the junction)."""
    src, skills, root = setup(tmp)
    c1, _ = compile_(src, skills, root)
    harness = os.path.join(root, "scripts", "harness")
    outside = os.path.join(tmp, "outside-harness")
    shutil.copytree(harness, outside)
    shutil.rmtree(harness)
    if not junction(harness, outside):
        return False, ["could not create a junction (environment)"]
    with open(os.path.join(skills, SKILL, "SKILL.md"), "a", encoding="utf-8", newline="\n") as handle:
        handle.write("\nChanged so that the report must be rewritten.\n")
    before = tree(outside)
    c2, r2 = compile_(src, skills, root)
    after = tree(outside)
    if os.path.lexists(harness):
        os.rmdir(harness)
    # SEC301-07: the refusal must be E-OUTPUT-FOREIGN, not any error
    return c1 == 0 and c2 == 1 and "E-OUTPUT-FOREIGN" in codes(r2) and before == after, [
        "report folder as a junction: exit %d codes %s (expected E-OUTPUT-FOREIGN); files behind it unchanged %s"
        % (c2, codes(r2), before == after)]


def part_g(tmp):
    """A7 (SEC103-04): a source skill folder that is itself a junction is refused; a junction inside a source skill
    is not skipped silently (a warning or an error names it)."""
    msgs, ok = [], True
    src, skills, root = setup(tmp)
    real = os.path.join(tmp, "real-skill")
    shutil.move(os.path.join(skills, SKILL), real)
    if not junction(os.path.join(skills, SKILL), real):
        return False, ["could not create a junction (environment)"]
    before_g = tree(root)
    c1, r1 = compile_(src, skills, root)
    untouched = tree(root) == before_g
    os.rmdir(os.path.join(skills, SKILL))
    shutil.move(real, os.path.join(skills, SKILL))
    # SEC301-04, -07: a distinct E-SKILL-LINK code (the parity gate skips E-SKILL-MISSING), and nothing written
    good1 = c1 == 1 and "E-SKILL-LINK" in codes(r1) and untouched
    ok = ok and good1
    msgs.append("source skill folder as a junction: exit %d codes %s (expected E-SKILL-LINK), output untouched %s"
                % (c1, codes(r1), untouched))
    inner_target = os.path.join(tmp, "inner-target")
    os.makedirs(inner_target)
    with open(os.path.join(inner_target, "extra.md"), "w") as handle:
        handle.write("outside content\n")
    inner = os.path.join(skills, SKILL, "linked")
    if not junction(inner, inner_target):
        return False, msgs + ["could not create the inner junction (environment)"]
    c2, r2 = compile_(src, skills, root)
    named = any("linked" in json.dumps(item) for item in r2.get("warnings", []) + r2.get("errors", []))
    copied = os.path.exists(os.path.join(root, ".claude", "skills", SKILL, "linked", "extra.md"))
    os.rmdir(inner)
    good2 = named and not copied
    ok = ok and good2
    msgs.append("junction inside a source skill: exit %d, named in a warning or error %s, its content copied %s"
                % (c2, named, copied))
    return ok, msgs


KILL_WRAPPER = r'''
import os, sys
sys.path.insert(0, %(scripts)r)
import agent_compiler as ac
state = {"w": 0}
real = ac._write_atomic
def patched(path, data):
    real(path, data)
    if not path.endswith(getattr(ac, "PENDING_SUFFIX", ".pending")):
        state["w"] += 1
        if state["w"] == 1:
            os._exit(9)
ac._write_atomic = patched
sys.exit(ac.main(sys.argv[1:]))
'''

LINK_WRAPPER = r'''
import os, sys
sys.path.insert(0, %(scripts)r)
real_islink = os.path.islink
def fake_islink(path):
    if os.path.basename(str(path)) == "linked-file.md":
        return True
    return real_islink(path)
os.path.islink = fake_islink
import agent_compiler as ac
sys.exit(ac.main(sys.argv[1:]))
'''


def wrapped(tmp, template, cli, src, skills, root, *extra):
    path = os.path.join(tmp, "wrapper-%d.py" % abs(hash(template)))
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(template % {"scripts": os.path.dirname(cli)})
    code, out, err = run([sys.executable, "-B", path, "--sources", src, "--all", "--root", root, "--skills-dir", skills,
                          "--json"] + list(extra))
    try:
        return code, json.loads(out)
    except ValueError:
        return code, {"unparsed": (out or err)[-300:], "errors": [], "warnings": []}


def part_j(tmp):
    """A10 (SEC301-02): a source text file with '\\r\\r\\n' line ends: the second compile writes nothing and --check
    stays clean (each side normalised exactly once)."""
    src, skills, root = setup(tmp)
    with open(os.path.join(skills, SKILL, "SKILL.md"), "ab") as handle:
        handle.write(b"A line written in text mode on Windows.\r\r\nAnother one.\r\r\n")
    c1, _ = compile_(src, skills, root)
    before = tree(root)
    c2, r2 = compile_(src, skills, root)
    unchanged = tree(root) == before
    c3, r3 = compile_(src, skills, root, "--check")
    return c1 == 0 and c2 == 0 and unchanged and c3 == 0 and not r3.get("drift"), [
        "\\r\\r\\n source: second compile %d, tree unchanged %s; --check %d drift %s"
        % (c2, unchanged, c3, [d.get("path") for d in r3.get("drift", [])][:3])]


def part_k(tmp):
    """A11 (SEC301-03): a FILE link inside a source skill is named in a warning and never copied. File symlinks need a
    privilege this machine lacks, so the run reports one file as a link (os.path.islink patched for that file)."""
    src, skills, root = setup(tmp)
    with open(os.path.join(skills, SKILL, "linked-file.md"), "w") as handle:
        handle.write("pretend this file is a symlink\n")
    c, r = wrapped(tmp, LINK_WRAPPER, CLI, src, skills, root)
    named = any("linked-file.md" in json.dumps(item) for item in r.get("warnings", []) + r.get("errors", []))
    copied = any(os.path.exists(os.path.join(root, h, "skills", SKILL, "linked-file.md")) for h in (".claude", ".agents"))
    return named and not copied, ["file link inside a source skill: exit %d, named %s, copied %s" % (c, named, copied)]


def part_l(tmp):
    """A12 (SEC301-05): a CRLF source skill file is copied unchanged (byte for byte), not rewritten to LF."""
    src, skills, root = setup(tmp, crlf=True)
    c, _ = compile_(src, skills, root)
    source = open(os.path.join(skills, SKILL, "SKILL.md"), "rb").read()
    copies = [open(os.path.join(root, h, "skills", SKILL, "SKILL.md"), "rb").read() for h in (".claude", ".agents")]
    same = all(cp == source for cp in copies)
    return c == 0 and same and b"\r\n" in source, ["CRLF source copied unchanged: %s" % same]


def part_m(tmp):
    """A13 (SEC301-06): a run of the baseline compiler killed after its first write on a CRLF tree leaves a journal
    with raw hashes; the fixed compiler accepts its half-written file (exit 0) and --check is then clean."""
    src, skills, root = setup(tmp, crlf=True)
    base = baseline_cli(tmp)
    compile_(src, skills, root, cli=base)
    with open(os.path.join(skills, SKILL, "SKILL.md"), "ab") as handle:
        handle.write(b"One more line.\r\n")
    ck, _ = wrapped(tmp, KILL_WRAPPER, base, src, skills, root)
    c1, r1 = compile_(src, skills, root)
    c2, r2 = compile_(src, skills, root, "--check")
    return ck == 9 and c1 == 0 and c2 == 0 and not r2.get("drift"), [
        "baseline run killed (exit %d); fixed compile %d codes %s; --check %d drift %s"
        % (ck, c1, codes(r1), c2, [d.get("path") for d in r2.get("drift", [])][:3])]


def part_n(tmp):
    """A14 (SEC301-07): a real hand edit against a RAW-hash report (written by the baseline compiler) is refused."""
    src, skills, root = setup(tmp, crlf=True)
    compile_(src, skills, root, cli=baseline_cli(tmp))
    copy = os.path.join(root, ".claude", "skills", SKILL, "SKILL.md")
    with open(copy, "ab") as handle:
        handle.write(b"hand edit\r\n")
    c, r = compile_(src, skills, root)
    kept = open(copy, "rb").read().endswith(b"hand edit\r\n")
    return c == 1 and "E-OUTPUT-FOREIGN" in codes(r) and kept, [
        "hand edit against a raw-hash report: exit %d codes %s kept %s" % (c, codes(r), kept)]


def baseline_cli(tmp):
    scripts = os.path.join(tmp, "baseline-scripts")
    if not os.path.isdir(scripts):
        shutil.copytree(os.path.dirname(CLI), scripts, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(os.path.join(BASELINE, "agent_compiler.py"), os.path.join(scripts, "agent_compiler.py"))
    return os.path.join(scripts, "agent_compiler.py")


def part_h(tmp):
    """A8: the compiler suite is green, gained tests, and the new suite fails against the baseline compiler."""
    msgs = []
    code, _, err = run([sys.executable, "-B", "-m", "unittest", "tests.test_agent_compiler"])
    msgs.append("compiler suite exit %d: %s" % (code, (err.strip().split("\n") or [""])[-1]))
    now = open(os.path.join(HUB, "tests", "test_agent_compiler.py"), encoding="utf-8").read()
    base = open(os.path.join(BASELINE, "c2", "test_agent_compiler.py"), encoding="utf-8").read()  # cycle 2 (D-2)
    n_now, n_base = now.count("    def test_"), base.count("    def test_")
    a_now, a_base = now.count("self.assert"), base.count("self.assert")
    msgs.append("tests %d now / %d baseline; assertions %d now / %d baseline" % (n_now, n_base, a_now, a_base))
    line = 'SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")'
    if now.count(line) != 1:
        return False, msgs + ["cannot retarget the test file: SCRIPTS_DIR line changed"]
    results = {}
    for label, compiler in (("control", CLI), ("baseline", os.path.join(BASELINE, "c2", "agent_compiler.py"))):
        scripts = os.path.join(tmp, label, "scripts")
        shutil.copytree(os.path.dirname(CLI), scripts, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(compiler, os.path.join(scripts, "agent_compiler.py"))
        tests = os.path.join(tmp, label, "tests")
        os.makedirs(tests)
        retarget = os.path.join(tests, "test_retargeted.py")
        with open(retarget, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(now.replace('REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))',
                                     "REPO_ROOT = %r" % HUB).replace(line, "SCRIPTS_DIR = %r" % scripts))
        results[label], _, err_r = run([sys.executable, "-B", retarget])
        msgs.append("suite against the %s compiler exit %d: %s" % (label, results[label], (err_r.strip().split("\n") or [""])[-1]))
    return code == 0 and n_now > n_base and a_now >= a_base and results["control"] == 0 and results["baseline"] != 0, msgs


def part_i(tmp):
    """A9: script contract (--strict) on the compiler and its test file."""
    code, _, _ = run([sys.executable, "-B", os.path.join(HUB, "scripts", "script_contract_linter.py"), CLI,
                      os.path.join(HUB, "tests", "test_agent_compiler.py"), "--strict"])
    return code == 0, ["script contract exit %d" % code]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    args = ap.parse_args()
    tmp = tempfile.mkdtemp(prefix="hub-tlg-301-")
    results = {}
    try:
        for name, fn in (("A", part_a), ("B", part_b), ("C", part_c), ("D", part_d), ("E", part_e), ("F", part_f),
                         ("G", part_g), ("H", part_h), ("I", part_i), ("J", part_j), ("K", part_k), ("L", part_l),
                         ("M", part_m), ("N", part_n)):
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
        print("HUB-TLG-301: %s" % ("PASS" if passed else "FAIL"))
    return 0 if passed else 1


PYCACHE = tempfile.mkdtemp(prefix="hub-tlg-301-pycache-")

if __name__ == "__main__":
    sys.exit(main())
