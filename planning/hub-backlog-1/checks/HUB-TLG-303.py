"""Acceptance check of HUB-TLG-303 (the test suite leaves no byte-code cache in the tree).
Run from the hub root: py planning/hub-backlog-1/checks/HUB-TLG-303.py   Stdlib only.

A1  each of the three modules that start Python subprocesses, run alone with a plain environment (no
    PYTHONDONTWRITEBYTECODE, no PYTHONPYCACHEPREFIX), passes and leaves no new .pyc in the tree
A2  a plain full suite run (py -B -m unittest discover -s tests) passes and leaves no new file in the tree
The check removes any .pyc a run left, so a failing run does not dirty the tree.
"""
import os
import subprocess
import sys

HUB = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
MODULES = ["test_approval_binding", "test_gate_conformance", "test_mcp_servers"]
ENV = dict((k, v) for k, v in os.environ.items() if k not in ("PYTHONPYCACHEPREFIX", "PYTHONDONTWRITEBYTECODE"))


def pycs():
    """Every .pyc in the tree with its modification time (SEC301-12: a rewrite of an existing cache counts too)."""
    found = {}
    for base, dirs, files in os.walk(HUB):
        if ".git" in os.path.relpath(base, HUB).split(os.sep):
            continue
        if os.path.basename(base) == "__pycache__":
            for f in files:
                path = os.path.join(base, f)
                found[path] = os.stat(path).st_mtime_ns
    return found


def written(before, after):
    return sorted(p for p, m in after.items() if before.get(p) != m)


def files():
    found = set()
    for base, dirs, names in os.walk(HUB):
        rel = os.path.relpath(base, HUB)
        parts = rel.split(os.sep)
        if ".git" in parts or rel.replace(os.sep, "/").startswith("planning/hub-backlog-1"):
            continue
        found.update(os.path.join(base, n) for n in names)
    return found


def clean(new):
    for path in new:
        if path.endswith(".pyc") and os.path.isfile(path):
            os.remove(path)
            d = os.path.dirname(path)
            if not os.listdir(d):
                os.rmdir(d)


def main():
    results = []
    for mod in MODULES:
        before = pycs()
        p = subprocess.run([sys.executable, "-B", "-m", "unittest", "tests." + mod], cwd=HUB, env=ENV,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        new = written(before, pycs())
        clean([n for n in new if n not in before])
        results.append(("A1 " + mod, p.returncode == 0 and not new, "exit %d, new .pyc %s"
                        % (p.returncode, [os.path.relpath(n, HUB).replace(os.sep, "/") for n in new])))
    before = files()
    before_pyc = pycs()
    p = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"], cwd=HUB, env=ENV,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    new = sorted(set(files() - before) | set(written(before_pyc, pycs())))
    clean([n for n in new if n not in before_pyc])
    tail = p.stdout.decode("ascii", "replace").strip().split("\n")[-1]
    results.append(("A2 full suite", p.returncode == 0 and not new, "exit %d (%s), new files %s"
                    % (p.returncode, tail, [os.path.relpath(n, HUB).replace(os.sep, "/") for n in new][:6])))
    ok = all(r[1] for r in results)
    for rid, good, msg in results:
        print("%s %s - %s" % (rid, "PASS" if good else "FAIL", msg))
    print("HUB-TLG-303: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
