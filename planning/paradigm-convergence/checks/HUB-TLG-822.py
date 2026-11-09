"""Acceptance check for HUB-TLG-822 (paradigm-convergence W2). Exit 0 only when A1..A7 hold.

Usage: py planning/paradigm-convergence/checks/HUB-TLG-822.py [--json]
Imports tests/test_stale_rules.py and probes scan() on temp mirrors made with the module's own
_mirror(); nothing in the repository is written.
"""
import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
TEST = os.path.join(ROOT, "tests", "test_stale_rules.py")
NL = chr(10)
CLAUSES = [
    ("context/spawn-contract.md", "A finding never widens a grant"),
    ("context/spawn-contract.md", "under `open_risks`"),
    ("context/spawn-contract.md", "belongs to the list too"),
    ("context/spawn-contract.md", "the threshold that fires first wins"),
    ("context/spawn-contract.md", "declares the exit condition that"),
    ("context/spawn-contract.md", "observation of it running on real input"),
    ("agents/cs-agent-security-auditor.md", "A verdict without this table is malformed"),
    ("templates/work-item-spec.md", "## 7. Closure"),
]


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
    return p.returncode, p.stdout.decode("ascii", "replace")


def load():
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("test_stale_rules", TEST)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def mutate(mod, rel, fn):
    tmp = tempfile.mkdtemp(prefix="tlg822-")
    try:
        mod._mirror(tmp)
        path = os.path.join(tmp, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        old = open(path, encoding="utf-8").read() if os.path.isfile(path) else ""
        with open(path, "w", encoding="utf-8", newline=NL) as fh:
            fh.write(fn(old.replace(chr(13) + NL, NL)))
        return mod.scan(tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    mod = load()
    res = []
    req = set((f, " ".join(l.split())) for f, l in getattr(mod, "REQUIRED", []))
    missing = [c for c in CLAUSES if (c[0], " ".join(c[1].split())) not in req]
    res.append(("A1", not missing, "REQUIRED carries the clause text, not only labels (T1); missing: %s" % (missing or "none")))
    lit = "A finding never widens a grant"
    def hide(text):
        flat_ok = lit in text
        return text.replace(lit, "<!-- " + lit + " -->", 1) if flat_ok else text
    res.append(("A2", any(lit in f for f in mutate(mod, "context/spawn-contract.md", hide)),
                "a REQUIRED clause that survives only inside an HTML comment is reported (T2)"))
    after_log = mutate(mod, "context/spawn-contract.md", lambda t: t + NL + "The child rules are S1-S8." + NL)
    in_row = mutate(mod, "context/spawn-contract.md",
                    lambda t: t.replace("| 1.0.0 |", "| 0.9.9 | 2026-01-01 | S1-S8 noted | x |" + NL + "| 1.0.0 |", 1))
    res.append(("A3", any("S1-S8" in f for f in after_log) and not any("S1-S8" in f for f in in_row),
                "a stale rule after the Change Log table is reported; inside a Change Log table row it is exempt (T2)"))
    in_skill = mutate(mod, "skills/subagent-briefing/SKILL.md", lambda t: t + NL + "child rules S1-S8" + NL)
    in_wf = mutate(mod, "workflows/team-development.md", lambda t: t + NL + "child rules S1-S8" + NL)
    res.append(("A4", any("S1-S8" in f for f in in_skill) and any("S1-S8" in f for f in in_wf),
                "FORBIDDEN covers skills/**/*.md and workflows/*.md (T3)"))
    saved = list(mod.FORBIDDEN)
    try:
        mod.FORBIDDEN = saved + [("NEVER-PRESENT-LITERAL", ["no-such-dir/*.md"], "probe")]
        zero = mod.scan(ROOT)
    finally:
        mod.FORBIDDEN = saved
    res.append(("A5", any("no-such-dir" in f for f in zero) and mod.scan(ROOT) == [],
                "a FORBIDDEN glob with zero matches is reported (T3); the real tree scans clean"))
    code_t, _ = run([sys.executable, "-B", "-m", "unittest", "tests.test_stale_rules"])
    code_l, out_l = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "script_contract_linter.py"), TEST, "--strict"])
    findings = [ln for ln in out_l.splitlines() if ln.strip().startswith(("ERROR", "WARNI"))]
    doc = " ".join((mod.__doc__ or "").lower().split())
    res.append(("A6", code_t == 0 and code_l == 0 and not findings and "proves text, not compliance" in doc,
                "module green (%d); linter zero findings (%d, %d); docstring keeps 'proves text, not compliance'" % (code_t, code_l, len(findings))))
    code_u, _ = run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"])
    res.append(("A7", code_u == 0, "full suite green (%d)" % code_u))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-TLG-822", "pass": ok,
                          "rows": [{"id": i, "pass": p, "what": w} for i, p, w in res]}, indent=1))
    else:
        for i, p, w in res:
            print("%s %s - %s" % (i, "PASS" if p else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
