"""Acceptance of hub-briefing-dotfiles item HUB-TLG-961 (run from the hub root). Usage: py -B accept.py tlg961 [--json]."""
import argparse
import ast
import importlib.util
import json
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True
E = "planning/hub-briefing-dotfiles"
LIB = "skills/subagent-briefing/scripts/briefing_lib.py"
TEST = "tests/test_subagent_briefing.py"
CONFIG = "skills/subagent-briefing/assets/briefing-config.hub.json"
CLAUSE = r're.match(r"^\.[A-Za-z0-9][A-Za-z0-9_.-]*$", token)'
SCOPE = {LIB, TEST}
BASE_TESTS = 834
IGNORE = ("planning/", ".rollback/", "ecosystems/_local/")


def read(p):
    with open(p, "r", encoding="utf-8") as h:
        return h.read()


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def top_nodes(src):
    return {getattr(n, "name", "%s@%d" % (type(n).__name__, i)): ast.dump(n) for i, n in enumerate(ast.parse(src).body)}


def test_methods(src):
    out = {}
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.ClassDef):
            for m in n.body:
                if isinstance(m, ast.FunctionDef):
                    out[n.name + "." + m.name] = ast.dump(m)
    return out


def grants(lanes):
    return {k: sorted(r["grant"] for r in v["rules"]) for k, v in lanes.items()}


def tlg961():
    rows = []
    add = lambda ok, what: rows.append({"ok": bool(ok), "check": what})
    lib_src, base_src = read(LIB), read(E + "/baselines/briefing_lib.py")
    add(lib_src.count(CLAUSE) == 1, "A1 the exact clause appears once in briefing_lib.py")
    fn = [n for n in ast.parse(lib_src).body if isinstance(n, ast.FunctionDef) and n.name == "is_path_token"]
    add(len(fn) == 1 and CLAUSE in ast.get_source_segment(lib_src, fn[0]), "A2 the clause is inside is_path_token")
    doc = ast.get_docstring(fn[0]) if fn else ""
    add(re.search(r"dotfile|\.gitignore", doc or "", re.I), "A3 the docstring documents root dotfiles")
    now, base = top_nodes(lib_src), top_nodes(base_src)
    changed = sorted(k for k in set(now) | set(base) if now.get(k) != base.get(k))
    add(changed == ["is_path_token"], "A4 only is_path_token changed in briefing_lib.py (changed: %s)" % changed)
    lib, old = load("lib_now", LIB), load("lib_base", E + "/baselines/briefing_lib.py")
    for tok, want in ((".gitignore", True), (".gitattributes", True), (".", False), ("..", False), (".*", False),
                      ("npm install", False), ("skills/", False), ("*.py", False), ("mkdocs.yml", True),
                      ("planning/<engagement>/**", True)):
        add(lib.is_path_token(tok) is want, "A5 is_path_token(%r) is %s" % (tok, want))
    cfg = lib.load_config(CONFIG)
    text, _ = lib.section_from_source(".", cfg["sources"]["lanes"])
    real_now = grants(lib.parse_lanes(text, cfg["agent_name_pattern"]))
    real_old = grants(old.parse_lanes(text, cfg["agent_name_pattern"]))
    add(real_now == real_old and real_now, "A6 the real hub lanes grant exactly what they granted before (F-3 latent)")
    probe = "### cs-tooling-engineer\n\n- `.gitignore`\n- `scripts/**`\n\n### cs-prompt-engineer\n\n- `prompts/**`\n"
    lanes = lib.parse_lanes(probe, cfg["agent_name_pattern"])
    add(lib.path_in_lane(".gitignore", lanes.get("cs-tooling-engineer"), set()), "A7 a lane bullet `.gitignore` grants it")
    add(not lib.path_in_lane(".gitignore", lanes.get("cs-prompt-engineer"), set()), "A8 a lane without it refuses it")
    old_lanes = old.parse_lanes(probe, cfg["agent_name_pattern"])
    add(not old.path_in_lane(".gitignore", old_lanes.get("cs-tooling-engineer"), set()), "A9 the baseline still drops it (probe is live)")
    test_src, base_test = read(TEST), read(E + "/baselines/test_subagent_briefing.py")
    tn, tb = test_methods(test_src), test_methods(base_test)
    add(all(tn.get(k) == v for k, v in tb.items()), "A10 every existing test method is unchanged")
    new = [k for k in tn if k not in tb]
    body = "\n".join(ast.get_source_segment(test_src, n) for n in ast.walk(ast.parse(test_src))
                     if isinstance(n, ast.FunctionDef) and any(k.endswith("." + n.name) for k in new))
    for needle in ('".gitignore"', '".gitattributes"', '".."', '".*"', "path_in_lane"):
        add(needle in body, "A11 the new test methods name %s" % needle)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"], capture_output=True, text=True, env=env)
    m = re.search(r"Ran (\d+) tests", r.stderr)
    ran = int(m.group(1)) if m else 0
    add(r.returncode == 0 and ran > BASE_TESTS, "A12 whole hub suite OK and grew (ran %d, exit %d)" % (ran, r.returncode))
    r = subprocess.run([sys.executable, "-B", "scripts/script_contract_linter.py", "skills/subagent-briefing/scripts", TEST, "--strict"],
                       capture_output=True, text=True, env=env)
    add(r.returncode == 0, "A13 script contract --strict PASS (exit %d)" % r.returncode)
    r = subprocess.run([sys.executable, "-B", E + "/checks/snap.py", "diff", E + "/audits/T1-snap-hub-before.json"],
                       capture_output=True, text=True, env=env)
    try:
        d = json.loads(r.stdout)
    except ValueError:
        d = {"git_unchanged": False, "touched": ["<snap failed>"]}
    touched = sorted(p for p in d["touched"] if not p.startswith(IGNORE) and "__pycache__" not in p)
    add(d["git_unchanged"], "A14 hub git state unchanged (head, refs, stash, worktrees, config, hooks)")
    add(set(touched) == SCOPE, "A15 touched exactly the 2 scope files (touched: %s)" % touched)
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("item", choices=["tlg961"])
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    rows = tlg961()
    bad = [r for r in rows if not r["ok"]]
    if a.json:
        print(json.dumps({"item": a.item, "pass": not bad, "rows": rows}))
    else:
        for r in rows:
            print(("PASS " if r["ok"] else "FAIL ") + r["check"])
        print("%s %d/%d" % ("PASS" if not bad else "FAIL", len(rows) - len(bad), len(rows)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
