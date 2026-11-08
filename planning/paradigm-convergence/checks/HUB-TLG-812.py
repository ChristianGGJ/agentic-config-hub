"""Acceptance check for HUB-TLG-812 (paradigm-convergence W1). Exit 0 only when A1..A7 hold.

Usage: py planning/paradigm-convergence/checks/HUB-TLG-812.py [--child] [--json]
--child skips A7 (validate_repo.py depends on the registration; D-ESC-1). The probes copy the
scanned files into a temp folder; nothing in the repository is written.
"""
import argparse
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
TEST = os.path.join(ROOT, "tests", "test_stale_rules.py")
REQUIRED = [("context/spawn-contract.md", "| S9 |"), ("AGENTS.md", "S1-S9"),
            ("templates/work-item-spec.md", "## 0. Original request"),
            ("skills/subagent-briefing/assets/briefing-config.hub.json", "0. Original request"),
            ("agents/cs-agentic-system-architect.md", "never summarized, reordered, merged or omitted"),
            ("agents/cs-agent-security-auditor.md", "Audited files")]
FORBIDDEN = [("AGENTS.md", "S1-S8"), ("templates/work-item-spec.md", "no other cases"),
             ("skills/subagent-briefing/scripts/spawn_brief_builder.py", "spec_quotes[0]")]


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    return subprocess.call(cmd, cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def load():
    spec = importlib.util.spec_from_file_location("test_stale_rules", TEST)
    mod = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(mod)
    return mod


def mirror(tmp):
    for rel in set([r[0] for r in REQUIRED] + [f[0] for f in FORBIDDEN]):
        dst = os.path.join(tmp, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(os.path.join(ROOT, rel), dst)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--child", action="store_true", help="skip the registration-dependent row (A7)")
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    res = []
    exists = os.path.isfile(TEST)
    res.append(("A1", exists, "tests/test_stale_rules.py exists"))
    mod = load() if exists else None
    doc = (mod.__doc__ or "") if mod else ""
    has_scan = mod is not None and callable(getattr(mod, "scan", None))
    res.append(("A2", has_scan and "proves text, not compliance" in " ".join(doc.lower().split()),
                "module exposes scan(root) and its docstring says it proves text, not compliance"))
    clean = has_scan and mod.scan(ROOT) == []
    res.append(("A3", clean, "scan(repo root) finds nothing on the current tree"))
    probes_ok = has_scan
    if has_scan:
        # HUB-SEC-813 K1: mirror with the module's own helper, prove the unmodified mirror is clean,
        # then require the specific mutated literal to appear in the findings.
        base = tempfile.mkdtemp(prefix="tlg812-base-")
        try:
            mod._mirror(base)
            if mod.scan(base) != []:
                probes_ok = False
        finally:
            shutil.rmtree(base, ignore_errors=True)
        for kind, (rel, literal) in [("forbidden", f) for f in FORBIDDEN] + [("required", r) for r in REQUIRED]:
            tmp = tempfile.mkdtemp(prefix="tlg812-")
            try:
                mod._mirror(tmp)
                path = os.path.join(tmp, rel)
                text = open(path, encoding="utf-8").read()
                nl = chr(10)
                loose = r"\s+".join(re.escape(w) for w in literal.split())  # the clause may wrap across lines
                text = text + nl + literal + nl if kind == "forbidden" else re.sub(loose, "", text)
                open(path, "w", encoding="utf-8", newline=nl).write(text)
                if not any(literal in f for f in mod.scan(tmp)):
                    probes_ok = False
            finally:
                shutil.rmtree(tmp, ignore_errors=True)
    res.append(("A4", probes_ok, "clean mirror scans clean; each injected forbidden / removed required literal is named in the findings (K1)"))
    code_t = run([sys.executable, "-B", "-m", "unittest", "tests.test_stale_rules"])
    code_l = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "script_contract_linter.py"), TEST, "--strict"])
    res.append(("A5", code_t == 0 and code_l == 0, "module green (%d); script contract --strict (%d)" % (code_t, code_l)))
    code_u = run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"])
    res.append(("A6", code_u == 0, "full suite green (%d)" % code_u))
    if args.child:
        res.append(("A7", True, "skipped in --child mode"))
    else:
        code_v = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "validate_repo.py")])
        res.append(("A7", code_v == 0, "validate_repo.py exit 0 (%d)" % code_v))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-TLG-812", "pass": ok,
                          "rows": [{"id": i, "pass": p, "what": w} for i, p, w in res]}, indent=1))
    else:
        for i, p, w in res:
            print("%s %s - %s" % (i, "PASS" if p else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
