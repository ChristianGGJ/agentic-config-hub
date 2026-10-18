"""Shared acceptance check of HUB-TLG-105, HUB-TLG-106 and HUB-TLG-107 (script contract of skill scripts).

Run from the hub root through the item wrapper: py planning/hub-tooling-fixes/checks/HUB-TLG-10N.py [--json]
Parts (the specs' A1-A5):
  A  the script contract linter reports 0 errors on every scope script (warnings do not count)
  B  every CLI tool of the item answers --help with exit 0 under a cp1252 stdout, the help is ASCII,
     and every tool that lacked --json now lists it
  C  the item's regression test file passes, and leaves the repository unchanged (git snapshot equal)
  D  the same test file FAILS against the baseline copies of the scripts (HUB_SKILLS_DIR override)
  E  every C1 exemption (107 only) is declared in the file itself with a stated reason
Exit 0 only when every part passes. Stdlib only.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w2_scope  # noqa: E402

HUB = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
LINTER = os.path.join(HUB, "scripts", "script_contract_linter.py")
SNAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "snap.py")
BASELINE = os.path.join(HUB, "planning", "hub-tooling-fixes", "baseline")

ITEMS = {
    "HUB-TLG-105": {
        "skills": ["agenthub"],
        "json_tools": ["agenthub/scripts/board_manager.py", "agenthub/scripts/dag_analyzer.py",
                       "agenthub/scripts/dry_run.py", "agenthub/scripts/hub_init.py",
                       "agenthub/scripts/result_ranker.py", "agenthub/scripts/session_manager.py"],
        "test": "tests/test_skill_cli_agenthub.py",
        "c1": [],
    },
    "HUB-TLG-106": {
        "skills": ["autoresearch-agent", "rag-architect"],
        "json_tools": ["autoresearch-agent/scripts/log_results.py", "autoresearch-agent/scripts/run_experiment.py",
                       "autoresearch-agent/scripts/setup_experiment.py", "rag-architect/scripts/chunking_optimizer.py",
                       "rag-architect/scripts/rag_pipeline_designer.py", "rag-architect/scripts/retrieval_evaluator.py"],
        "test": "tests/test_skill_cli_research_rag.py",
        "c1": [],
    },
    "HUB-TLG-107": {
        "skills": ["skill-security-auditor", "ai-security", "skill-tester", "mcp-server-builder"],
        "json_tools": [],
        "test": "tests/test_skill_cli_ascii.py",
        "c1": ["mcp-server-builder/scripts/openapi_to_mcp.py", "skill-tester/scripts/quality_scorer.py",
               "skill-tester/scripts/skill_validator.py"],
    },
}


def env(extra=None):
    e = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPYCACHEPREFIX=PYCACHE)
    e.update(extra or {})
    return e


def run(cmd, extra_env=None, cwd=HUB, timeout=600):
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env(extra_env), cwd=cwd,
                          timeout=timeout)
    return proc.returncode, proc.stdout, proc.stderr


def scope_scripts(cfg):
    found = []
    for skill in cfg["skills"]:
        folder = os.path.join(HUB, "skills", skill, "scripts")
        found += sorted(os.path.join(folder, n) for n in os.listdir(folder) if n.endswith(".py"))
    return found


def part_a(cfg, tmp):
    code, out, err = run([sys.executable, LINTER] + scope_scripts(cfg) + ["--json"])
    try:
        report = json.loads(out.decode("utf-8"))
    except ValueError:
        return False, ["linter output unparseable: %r" % (out or err)[-200:]]
    bad = ["%s %s" % (os.path.relpath(r["file"], HUB) if os.path.isabs(r["file"]) else r["file"],
                      sorted(set(f["rule"] for f in r["findings"] if f["severity"] == "error")))
           for r in report.get("results", []) if r.get("errors")]
    return report.get("errors") == 0, ["%d scripts, %s errors, %s warnings" % (
        report.get("files_checked", 0), report.get("errors"), report.get("warnings"))] + bad[:12]


def part_b(cfg, tmp):
    msgs, ok = [], True
    tools = [os.path.relpath(p, os.path.join(HUB, "skills")).replace(os.sep, "/") for p in scope_scripts(cfg)]
    for rel in tools:
        path = os.path.join(HUB, "skills", *rel.split("/"))
        with open(path, encoding="utf-8", errors="replace") as handle:
            source = handle.read()
        if "__main__" not in source:
            continue  # a library module, not a CLI
        code, out, err = run([sys.executable, path, "--help"], {"PYTHONIOENCODING": "cp1252"}, cwd=tmp, timeout=60)
        ascii_ok = all(b < 128 for b in out + err)
        needs_json = rel in cfg["json_tools"]
        json_ok = (b"--json" in out) if needs_json else True
        good = code == 0 and ascii_ok and json_ok
        ok = ok and good
        if not good:
            msgs.append("%s: --help exit %d, ascii %s, lists --json %s" % (rel, code, ascii_ok,
                                                                          json_ok if needs_json else "n/a"))
    msgs.insert(0, "%d CLI tools answered --help (cp1252) cleanly" % (len(tools) - len(msgs)) if ok else
                "some tools failed --help under cp1252, or lack --json")
    return ok, msgs


def part_c(cfg, tmp):
    test = os.path.join(HUB, *cfg["test"].split("/"))
    if not os.path.isfile(test):
        return False, ["%s does not exist" % cfg["test"]]
    before = os.path.join(tmp, "snap-before.json")
    run([sys.executable, SNAP, "take", before])
    # SEC102-12: a write outside the repository must be seen too - the home folder's top level, and the
    # system temp folder's top level (an entry the test leaves behind there is reported, not failed).
    home = os.path.expanduser("~")
    temp_root = tempfile.gettempdir()
    home_before, temp_before = set(os.listdir(home)), set(os.listdir(temp_root))
    code, out, err = run([sys.executable, test])
    home_new = sorted(set(os.listdir(home)) - home_before)
    temp_left = sorted(n for n in set(os.listdir(temp_root)) - temp_before if not n.startswith("hub-"))
    code_s, out_s, _ = run([sys.executable, SNAP, "diff", before])
    text = out_s.decode("utf-8", "replace")
    try:
        diff = json.loads(text[text.index("{"):])
        changed = [p for p in diff.get("touched", []) if not w2_scope.ignorable(p)]
        git_ok = diff.get("git_unchanged") is True
    except ValueError:
        changed, git_ok = ["snapshot diff unparseable"], False
    with open(test, encoding="utf-8") as handle:
        body = handle.read()
    tools_named = [t for t in cfg["json_tools"] if os.path.basename(t) not in body]
    tail = (err.decode("utf-8", "replace").strip().split("\n") or [""])[-1]
    ok = code == 0 and not changed and git_ok and not tools_named and "HUB_SKILLS_DIR" in body and not home_new
    return ok, ["%s exit %d: %s" % (cfg["test"], code, tail),
                "repository unchanged by the tests: git %s, paths touched %s" % (git_ok, changed[:8]),
                "new entries in the home folder: %s (expected none); left in the temp folder (reported only): %s"
                % (home_new, temp_left[:5]),
                "tools missing from the test file: %s (expected none)" % tools_named,
                "reads HUB_SKILLS_DIR: %s" % ("HUB_SKILLS_DIR" in body)]


def part_d(cfg, tmp, item):
    test = os.path.join(HUB, *cfg["test"].split("/"))
    if not os.path.isfile(test):
        return False, ["%s does not exist" % cfg["test"]]
    skills = os.path.join(tmp, "skills")
    for skill in cfg["skills"]:
        shutil.copytree(os.path.join(HUB, "skills", skill), os.path.join(skills, skill),
                        ignore=shutil.ignore_patterns("__pycache__"))
        shutil.rmtree(os.path.join(skills, skill, "scripts"))
        shutil.copytree(os.path.join(BASELINE, item, skill, "scripts"), os.path.join(skills, skill, "scripts"))
    code, out, err = run([sys.executable, test], {"HUB_SKILLS_DIR": skills})
    control = os.path.join(tmp, "control")
    for skill in cfg["skills"]:
        shutil.copytree(os.path.join(HUB, "skills", skill), os.path.join(control, skill),
                        ignore=shutil.ignore_patterns("__pycache__"))
    code_c, _, err_c = run([sys.executable, test], {"HUB_SKILLS_DIR": control})
    last = lambda e: (e.decode("utf-8", "replace").strip().split("\n") or [""])[-1]
    return code != 0 and code_c == 0, [
        "against a copy of the current scripts (control) exit %d: %s" % (code_c, last(err_c)),
        "against the baseline scripts exit %d (expected non-zero): %s" % (code, last(err))]


def part_e(cfg, tmp):
    msgs, ok = [], True
    for rel in cfg["c1"]:
        with open(os.path.join(HUB, "skills", *rel.split("/")), encoding="utf-8") as handle:
            text = handle.read()
        match = re.search(r"^SCRIPT_CONTRACT_EXEMPT\s*=\s*\{[^}]*[\"']C1[\"']\s*:\s*[\"']([^\"']{20,})[\"']", text, re.M)
        good = bool(match)
        ok = ok and good
        msgs.append("%s: C1 exemption with a reason: %s" % (rel, match.group(1)[:90] if match else "MISSING"))
    return ok, msgs or ["no C1 findings in this item"]


def main(item):
    ap = argparse.ArgumentParser(description="Acceptance check of %s" % item)
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    args = ap.parse_args()
    cfg = ITEMS[item]
    tmp = tempfile.mkdtemp(prefix=item.lower() + "-")
    results = {}
    try:
        for name, fn in (("A", part_a), ("B", part_b), ("C", part_c), ("D", part_d), ("E", part_e)):
            sub = os.path.join(tmp, name)
            os.makedirs(sub)
            try:
                ok, msgs = fn(cfg, sub, item) if name == "D" else fn(cfg, sub)
            except Exception as exc:  # a crash of the check is a FAIL with its reason
                ok, msgs = False, ["check crashed: %r" % exc]
            results[name] = {"pass": ok, "detail": msgs}
    finally:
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
        print("%s: %s" % (item, "PASS" if passed else "FAIL"))
    return 0 if passed else 1


PYCACHE = tempfile.mkdtemp(prefix="hub-skill-check-pycache-")
