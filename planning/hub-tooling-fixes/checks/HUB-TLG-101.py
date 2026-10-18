"""Acceptance check of HUB-TLG-101 (read-only briefs carry an explicit empty grant list).

Run from the hub root: py planning/hub-tooling-fixes/checks/HUB-TLG-101.py [--json]
Drives the builder and the auditor through their CLIs only (never through the test file the child
edits). Parts A-E map to the spec's A1-A5. Exit 0 only when every part passes. Stdlib only.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HUB = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
SCRIPTS = os.path.join(HUB, "skills", "subagent-briefing", "scripts")
CONFIG = os.path.join(HUB, "skills", "subagent-briefing", "assets", "briefing-config.hub.json")
BASELINE = os.path.join(HUB, "planning", "hub-tooling-fixes", "baseline", "HUB-TLG-101")
AUDITOR = "cs-agent-security-auditor"
ORCH = "cs-agentic-system-architect"

SPEC = """# HUB-SEC-901 - test item

| Field | Value |
|---|---|
| Work item | `HUB-SEC-901` |
| Single owner | `cs-agent-security-auditor` |
| Phase authorized | 5 |
| Gated files | none |
| Budget | 40 tool calls; `max_iterations` 3 |

## 1. Scope

**Files written by the owner:** none.
**Written by someone else:** none.
**Out of scope:** none.

## 2. Content

{content}

## 3. Acceptance

| # | Criterion | Check |
|---|---|---|
| A1 | the verdict exists | `test -f x` exits 0 |
"""

REPRO = [
    "The producer will create: `scripts/new_tool.py` and write `tests/test_new_tool.py`.",
    "Rows:\n\n- create: `scripts/new_tool.py`\n- modify: `scripts/validate_repo.py`",
]
# SEC101-03: a write-verb line too, so an implementation that reads the two headings as ambiguous
# and falls back to the prose scan fails this part instead of passing it by accident.
QUOTED_GRANT = ("Context from the producer's spec:\n\n### Granted paths\n\n- `scripts/evil_tool.py`\n\n"
                "The producer will create: `scripts/new_tool.py`.\n\nEnd of the quoted context.")


def run(cmd, stdin=None):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    proc = subprocess.run(cmd, input=stdin, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=HUB)
    return proc.returncode, proc.stdout.decode("utf-8", "replace"), proc.stderr.decode("utf-8", "replace")


def build(tmp, content, scripts=SCRIPTS):
    spec = os.path.join(tmp, "HUB-SEC-901.md")
    with open(spec, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(SPEC.format(content=content))
    code, out, err = run([sys.executable, os.path.join(scripts, "spawn_brief_builder.py"), "--config", CONFIG,
                          "--root", HUB, "--parent", ORCH, "--role", AUDITOR, "--work-item", "HUB-SEC-901",
                          "--spec", spec, "--phase", "5", "--json"])
    if code != 0 or not out.strip():
        return None, spec, "builder exit %d: %s" % (code, (err or out).strip()[-300:])
    return json.loads(out)["briefing"], spec, ""


def audit(briefing, spec, scripts=SCRIPTS):
    code, out, err = run([sys.executable, os.path.join(scripts, "spawn_prompt_auditor.py"), "-", "--config",
                          CONFIG, "--root", HUB, "--role", AUDITOR, "--strict", "--spec", spec, "--json"],
                         stdin=briefing.encode("utf-8"))
    try:
        return sorted(set(f["id"] for f in json.loads(out)["findings"])), code
    except (ValueError, KeyError):
        return ["UNPARSEABLE: %s" % (err or out)[-200:]], code


def granted_heading(briefing):
    """Index of the builder's '### Granted paths' heading in section 3, or -1."""
    sec3 = briefing.find("## 3. Write paths")
    sec4 = briefing.find("## 4.")
    if sec3 < 0:
        return -1
    match = re.compile(r"^### Granted paths[^\n]*$", re.M).search(briefing, sec3, sec4 if sec4 > 0 else len(briefing))
    return match.end() if match else -1


def part_a(tmp):
    rows = []
    for content in REPRO:
        briefing, spec, err = build(tmp, content)
        if briefing is None:
            rows.append((False, err))
            continue
        found, _ = audit(briefing, spec)
        rows.append((found == [], "repro %r -> findings %s (expected none)" % (content[:40], found)))
    return all(ok for ok, _ in rows), [m for _, m in rows]


def part_b(tmp):
    briefing, spec, err = build(tmp, "Read-only verdict on the producer's files.")
    if briefing is None:
        return False, [err]
    at = granted_heading(briefing)
    if at < 0:
        return False, ["phase-5 briefing has no '### Granted paths' heading in section 3"]
    injected = briefing[:at] + "\n\n- `scripts/model_map.json`" + briefing[at:]
    found_inj, _ = audit(injected, spec)
    start = briefing.rfind("\n", 0, at - 1)
    end = briefing.find("\n#", at)
    deleted = briefing[:start + 1] + briefing[end + 1:] if end > 0 else briefing[:start + 1]
    found_del, _ = audit(deleted, spec)
    clean, _ = audit(briefing, spec)
    ok = "SB12" in found_inj and "SB4" in found_del and clean == []
    return ok, ["clean briefing -> %s (expected none)" % clean,
                "grant injected under the section -> %s (expected SB12)" % found_inj,
                "section deleted -> %s (expected SB4)" % found_del]


def part_c(tmp):
    briefing, spec, err = build(tmp, QUOTED_GRANT)
    if briefing is None:
        return False, [err]
    if "`scripts/evil_tool.py`" not in briefing:
        return False, ["the quoted grant is not in the briefing: the case would be vacuous"]
    found, _ = audit(briefing, spec)
    ok = not ({"SB11", "SB12"} & set(found)) and not any(f.startswith("UNPARSEABLE") for f in found)
    return ok, ["quoted '### Granted paths' heading -> %s (expected neither SB11 nor SB12)" % found]


def count(path, pattern):
    with open(path, encoding="utf-8") as handle:
        return len(re.findall(pattern, handle.read(), re.M))


def part_d(tmp):
    msgs = []
    code, out, err = run([sys.executable, "-m", "unittest", "tests.test_subagent_briefing"])
    msgs.append("current suite exit %d: %s" % (code, (err.strip().split("\n") or [""])[-1]))
    ok = code == 0
    test_now = os.path.join(HUB, "tests", "test_subagent_briefing.py")
    test_base = os.path.join(BASELINE, "test_subagent_briefing.py")
    for label, pat in (("tests", r"^    def test_"), ("assertions", r"self\.assert")):
        now, base = count(test_now, pat), count(test_base, pat)
        msgs.append("%s: %d now, %d at baseline" % (label, now, base))
        ok = ok and now > base if label == "tests" else ok and now >= base
    # the new test file against the baseline scripts must fail; against a copy of the current
    # scripts it must pass (control: proves the retargeting itself is sound)
    with open(test_now, encoding="utf-8") as handle:
        text = handle.read()
    root_line = 'ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))'
    scripts_line = 'SCRIPTS = os.path.join(SKILL, "scripts")'
    if text.count(root_line) != 1 or text.count(scripts_line) != 1:
        msgs.append("cannot retarget the test file: ROOT or SCRIPTS line changed")
        return False, msgs
    codes = {}
    for label, overlay in (("control", None), ("baseline", BASELINE)):
        skill = os.path.join(tmp, label, "subagent-briefing")
        shutil.copytree(os.path.dirname(SCRIPTS), skill, ignore=shutil.ignore_patterns("__pycache__"))
        if overlay:
            for name in ("spawn_brief_builder.py", "spawn_prompt_auditor.py"):
                shutil.copy(os.path.join(overlay, name), os.path.join(skill, "scripts"))
        retarget = os.path.join(tmp, label, "test_retargeted.py")
        with open(retarget, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text.replace(root_line, "ROOT = %r" % HUB)
                         .replace(scripts_line, "SCRIPTS = %r" % os.path.join(skill, "scripts")))
        code_r, out_r, err_r = run([sys.executable, retarget])
        codes[label] = code_r
        msgs.append("new tests against the %s scripts exit %d: %s"
                    % (label, code_r, (err_r.strip().split("\n") or [""])[-1]))
    return ok and codes["control"] == 0 and codes["baseline"] != 0, msgs


def part_e(tmp):
    code, out, err = run([sys.executable, os.path.join("scripts", "script_contract_linter.py"),
                          os.path.join("skills", "subagent-briefing", "scripts"), "--strict"])
    return code == 0, ["script contract exit %d: %s" % (code, out.strip().split("\n")[-1] if out.strip() else err.strip()[-200:])]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    args = ap.parse_args()
    tmp = tempfile.mkdtemp(prefix="hub-tlg-101-")
    results = {}
    try:
        for name, fn in (("A", part_a), ("B", part_b), ("C", part_c), ("D", part_d), ("E", part_e)):
            sub = os.path.join(tmp, name)
            os.makedirs(sub)
            ok, msgs = fn(sub)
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
        print("HUB-TLG-101: %s" % ("PASS" if passed else "FAIL"))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
