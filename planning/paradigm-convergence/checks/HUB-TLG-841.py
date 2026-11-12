"""Acceptance check for HUB-TLG-841 (paradigm-convergence W4). Exit 0 only when A1..A4 hold.

Usage: py planning/paradigm-convergence/checks/HUB-TLG-841.py [--child] [--json]
--child skips A4 (validate_repo.py and the full suite depend on the registration the parent recompiles).
Runs the scaffolder into temporary directories only; nothing in the repository is written.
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

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PC = os.path.join(ROOT, "planning", "paradigm-convergence")
SK = os.path.join(ROOT, "skills", "agentic-system-architect")
SCAF = os.path.join(SK, "scripts", "ecosystem_scaffolder.py")
LOOP = os.path.join(SK, "scripts", "loop_auditor.py")
HITL = os.path.join(SK, "scripts", "hitl_gate_validator.py")
TEST = os.path.join(ROOT, "tests", "test_ecosystem_scaffolder.py")
OLD8 = ["README.md", "context/README.md", "context/architecture.md", "context/boundaries.md",
        "context/glossary.md", "skills/example-skill/SKILL.md", "agents/example-agent.md",
        "workflows/example-workflow.md"]
NEW4 = {"MANIFEST.md": "ecosystem-manifest-template.md", "HANDOFF.md": "ecosystem-handoff-template.md",
        "context/operating-envelope.md": "operating-envelope-template.md",
        "context/work-classes.md": "work-classes-pack-template.md"}
AGENTS_ONLY = {"README.md", "MANIFEST.md", "HANDOFF.md", "agents/example-agent.md"}
NAME = "check-eco"


def run(cmd, cwd=ROOT):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return p.returncode, p.stdout.decode("utf-8", "replace")


def lf(path):
    return open(path, "rb").read().decode("utf-8", "replace").replace("\r\n", "\n")


def files_under(root):
    out = set()
    for d, _, fs in os.walk(root):
        for f in fs:
            out.add(os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/"))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--child", action="store_true", help="skip the registration-dependent row (A4)")
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    py = [sys.executable, "-I", "-B"]
    tmp = tempfile.mkdtemp(prefix="tlg841-")
    res = []
    try:
        code, out = run(py + [SCAF, NAME, "--output", tmp, "--dry-run", "--json"])
        try:
            listed = set(json.loads(out)["created"])
        except (ValueError, KeyError):
            listed = set()
        expect = set(OLD8) | set(NEW4)
        code2, _ = run(py + [SCAF, NAME, "--output", tmp])
        root = os.path.join(tmp, NAME)
        written = files_under(root) if os.path.isdir(root) else set()
        sub = os.path.join(tmp, "sub")
        code3, _ = run(py + [SCAF, NAME, "--output", sub, "--pillars", "agents"])
        sub_w = files_under(os.path.join(sub, NAME)) if os.path.isdir(os.path.join(sub, NAME)) else set()
        res.append(("A1", code == 0 and listed == expect and code2 == 0 and written == expect
                    and code3 == 0 and sub_w == AGENTS_ONLY,
                    "dry-run %d lists %d/12; run %d wrote %d; --pillars agents wrote %s"
                    % (code, len(listed & expect), code2, len(written & expect), sorted(sub_w))))
        same, leaks = [], []
        for rel, asset in NEW4.items():
            ap_ = os.path.join(SK, "assets", asset)
            outp = os.path.join(root, rel)
            if os.path.exists(ap_) and os.path.exists(outp) and lf(outp) == lf(ap_).replace("__NAME__", NAME):
                same.append(rel)
        for rel in written:
            t = lf(os.path.join(root, rel))
            if "__NAME__" in t or "../../" in t:
                leaks.append(rel)
        src = lf(SCAF)
        heads = []
        for asset in NEW4.values():
            ap_ = os.path.join(SK, "assets", asset)
            if os.path.exists(ap_):
                heads += [ln for ln in lf(ap_).split("\n") if ln.startswith("## ")]
        dup = [h for h in heads if h in src]
        # A-W4-1: the latest freeze wins (HUB-AGT-843 changes three assets after HUB-AGT-841 froze them).
        hp = os.path.join(PC, "audits", "HUB-AGT-843-asset-hashes.json")
        if not os.path.exists(hp):
            hp = os.path.join(PC, "audits", "HUB-AGT-841-asset-hashes.json")
        frozen = json.load(open(hp)) if os.path.exists(hp) else {}
        drift = [k for k, v in frozen.items()
                 if hashlib.sha256(open(os.path.join(ROOT, k), "rb").read()).hexdigest() != v]
        res.append(("A2", len(same) == 4 and not leaks and not dup and bool(frozen) and not drift,
                    "rendered equal %d/4; leaks %s; duplicated headings %d; asset hashes frozen %s, drift %s"
                    % (len(same), leaks, len(dup), bool(frozen), drift)))
        nt = len(re.findall(r"^\s+def test_", lf(TEST), re.M)) if os.path.exists(TEST) else 0
        ct, _ = run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-p", "test_ecosystem_scaffolder.py"]) if nt else (1, "")
        la, _ = run(py + [LOOP, os.path.join(root, "agents", "example-agent.md"), "--min-score", "90"])
        _, hj = run(py + [HITL, os.path.join(root, "workflows", "example-workflow.md"), "--json"])
        try:
            hres = json.loads(hj).get("result")
        except ValueError:
            hres = None
        targets = [SCAF] + ([TEST] if os.path.exists(TEST) else [])
        lint, _ = run(py + [os.path.join(ROOT, "scripts", "script_contract_linter.py")] + targets + ["--strict"])
        res.append(("A3", nt >= 6 and ct == 0 and la == 0 and hres == "PASS" and lint == 0 and os.path.exists(TEST),
                    "tests %d methods, exit %d; agent loop_auditor exit %d; workflow %s; linter exit %d"
                    % (nt, ct, la, hres, lint)))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if args.child:
        res.append(("A4", True, "skipped in --child mode"))
    else:
        v, _ = run(py + [os.path.join(ROOT, "scripts", "validate_repo.py")])
        u, _ = run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"])
        res.append(("A4", v == 0 and u == 0, "validate_repo.py exit %d; full suite exit %d" % (v, u)))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-TLG-841", "pass": ok,
                          "rows": [{"id": i, "pass": p, "what": w} for i, p, w in res]}, indent=1))
    else:
        for i, p, w in res:
            print("%s %s - %s" % (i, "PASS" if p else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
