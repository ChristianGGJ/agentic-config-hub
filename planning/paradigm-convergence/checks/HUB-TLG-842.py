"""Acceptance check for HUB-TLG-842 (paradigm-convergence W4, amendment A-W4-1). Exit 0 only when A1..A6 hold.

Usage: py planning/paradigm-convergence/checks/HUB-TLG-842.py [--child] [--json]
--child skips A6 (validate_repo.py and the full suite depend on the registration the parent recompiles).
Runs the scaffolder into temporary directories only; nothing in the repository is written.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PC = os.path.join(ROOT, "planning", "paradigm-convergence")
SK = os.path.join(ROOT, "skills", "agentic-system-architect")
SCAF = os.path.join(SK, "scripts", "ecosystem_scaffolder.py")
LOOP = os.path.join(SK, "scripts", "loop_auditor.py")
HITL = os.path.join(SK, "scripts", "hitl_gate_validator.py")
TEST = os.path.join(ROOT, "tests", "test_ecosystem_scaffolder.py")
NAME = "check-eco"
PACKS = ("work-classes.md", "operating-envelope.md")
POINTERS = ("context/README.md", "agents/example-agent.md", "workflows/example-workflow.md")
GIT_VERBS = ("git checkout", "git restore", "git reset", "git clean", "git revert", "git commit", "git push",
             "git stash")
OWNER = b"OWNER RECORD - must survive --force\n"


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run(cmd, cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return p.returncode, p.stdout.decode("utf-8", "replace")


def rb(path):
    return open(path, "rb").read() if os.path.exists(path) else None


def flat(path):
    t = rb(path)
    return " ".join(t.decode("utf-8", "replace").split()) if t is not None else ""


def tree(root):
    out = {}
    for d, _, fs in os.walk(root):
        for f in fs:
            p = os.path.join(d, f)
            out[os.path.relpath(p, root).replace(os.sep, "/")] = rb(p)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--child", action="store_true", help="skip the registration-dependent row (A6)")
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    py = [sys.executable, "-I", "-B"]
    tmp = tempfile.mkdtemp(prefix="tlg842-")
    res = []
    try:
        root = os.path.join(tmp, NAME)
        c0, _ = run(py + [SCAF, NAME, "--output", tmp])
        for rel in ("MANIFEST.md", "HANDOFF.md"):
            with open(os.path.join(root, rel), "wb") as fh:
                fh.write(OWNER)
        before = tree(root)
        c1, _ = run(py + [SCAF, NAME, "--output", tmp])
        no_force_kept = c1 == 1 and tree(root) == before
        with open(os.path.join(root, "README.md"), "wb") as fh:
            fh.write(b"edited\n")
        c2, o2 = run(py + [SCAF, NAME, "--output", tmp, "--force", "--json"])
        try:
            created = json.loads(o2).get("created", [])
        except ValueError:
            created = None
        kept = all(rb(os.path.join(root, r)) == OWNER for r in ("MANIFEST.md", "HANDOFF.md"))
        others = rb(os.path.join(root, "README.md")) != b"edited\n"
        not_listed = created is not None and "MANIFEST.md" not in created and "HANDOFF.md" not in created
        res.append(("A1", c0 == 0 and no_force_kept and c2 == 0 and kept and others and not_listed,
                    "SEC841-05: existing target without --force exit %d, nothing changed %s; --force exit %d keeps MANIFEST and HANDOFF %s, "
                    "rewrites the others %s, does not list the two as created %s" % (c1, no_force_kept, c2, kept, others, not_listed)))
        fresh = os.path.join(tmp, "fresh")
        c3, _ = run(py + [SCAF, NAME, "--output", fresh])
        froot = os.path.join(fresh, NAME)
        missing = [(rel, p) for rel in POINTERS for p in PACKS if p not in flat(os.path.join(froot, rel))]
        res.append(("A2", c3 == 0 and not missing, "SEC841-06: context index, example agent and example workflow name both packs (missing: %s)" % missing))
        wf = flat(os.path.join(froot, "workflows", "example-workflow.md")).lower()
        ag = flat(os.path.join(froot, "agents", "example-agent.md")).lower()
        found = [v for v in GIT_VERBS if v in wf or v in ag]
        la, _ = run(py + [LOOP, os.path.join(froot, "agents", "example-agent.md"), "--min-score", "90"])
        _, hj = run(py + [HITL, os.path.join(froot, "workflows", "example-workflow.md"), "--json"])
        try:
            hres = json.loads(hj).get("result")
        except ValueError:
            hres = None
        res.append(("A3", not found and la == 0 and hres == "PASS",
                    "SEC841-07: no git write verb in the generated agent or workflow (found: %s); agent loop_auditor exit %d; workflow %s"
                    % (found, la, hres)))
        t = flat(TEST)
        need = ("spawn-contract", "ecosystems/", "agentic/", "--force")
        miss_t = [n for n in need if n not in t]
        nt = len(re.findall(r"def test_", t))
        ct, _ = run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-p", "test_ecosystem_scaffolder.py"])
        res.append(("A4", not miss_t and nt >= 10 and ct == 0,
                    "SEC841-05/10: tests name the forbidden strings and --force (missing: %s); %d test methods >= 10; exit %d" % (miss_t, nt, ct)))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    c841, _ = run(py + [os.path.join(PC, "checks", "HUB-TLG-841.py"), "--child"])
    lint, _ = run(py + [os.path.join(ROOT, "scripts", "script_contract_linter.py"), SCAF, TEST, "--strict"])
    res.append(("A5", c841 == 0 and lint == 0, "guard: HUB-TLG-841.py --child exit %d; linter --strict exit %d" % (c841, lint)))
    if args.child:
        res.append(("A6", True, "skipped in --child mode"))
    else:
        v, _ = run(py + [os.path.join(ROOT, "scripts", "validate_repo.py")])
        u, _ = run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"])
        res.append(("A6", v == 0 and u == 0, "validate_repo.py exit %d; full suite exit %d" % (v, u)))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-TLG-842", "pass": ok,
                          "rows": [{"id": i, "pass": q, "what": w} for i, q, w in res]}, indent=1))
    else:
        for i, q, w in res:
            print("%s %s - %s" % (i, "PASS" if q else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
