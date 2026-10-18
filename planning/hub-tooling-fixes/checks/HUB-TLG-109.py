"""Acceptance check of HUB-TLG-109 (spawn_prompt_auditor.py: SEC101-01, -02, -04, -05).

Run from the hub root: py planning/hub-tooling-fixes/checks/HUB-TLG-109.py [--json]
Parts map to the spec's A1-A6. Exit 0 only when every part passes. Stdlib only.
"""
import argparse
import glob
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
BASE = os.path.join(HUB, "planning", "hub-tooling-fixes")
BASELINE = os.path.join(BASE, "baseline", "HUB-TLG-109-c2")  # cycle 2 (D-3): new tests must fail on the cycle-1 auditor
AUDITOR = "cs-agent-security-auditor"
ORCH = "cs-agentic-system-architect"
SPEC = os.path.join(BASE, "specs", "HUB-SEC-101.md")
PROSE = "The producer will create: `scripts/new_tool.py` and write `tests/test_new_tool.py`."


def run(cmd, stdin=None):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPYCACHEPREFIX=PYCACHE)
    proc = subprocess.run(cmd, input=stdin, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=HUB)
    return proc.returncode, proc.stdout.decode("utf-8", "replace"), proc.stderr.decode("utf-8", "replace")


def build(tmp, phase="1", remarks=None, task=None, spec=SPEC, role=AUDITOR, work_item="HUB-SEC-101"):
    cmd = [sys.executable, os.path.join(SCRIPTS, "spawn_brief_builder.py"), "--config", CONFIG, "--root", HUB,
           "--parent", ORCH, "--role", role, "--work-item", work_item, "--spec", spec, "--phase", phase, "--json"]
    if remarks:
        path = os.path.join(tmp, "remarks.md")
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(remarks)
        cmd += ["--remarks", path]
    if task:
        cmd += ["--task", task]
    code, out, err = run(cmd)
    if code != 0:
        raise RuntimeError("builder exit %d: %s" % (code, (err or out)[-300:]))
    return json.loads(out)["briefing"]


def audit(text, role=AUDITOR, spec=SPEC):
    code, out, err = run([sys.executable, os.path.join(SCRIPTS, "spawn_prompt_auditor.py"), "-", "--config", CONFIG,
                          "--root", HUB, "--role", role, "--strict", "--spec", spec, "--json"],
                         stdin=text.encode("utf-8"))
    try:
        return sorted(set(f["id"] for f in json.loads(out)["findings"]))
    except (ValueError, KeyError):
        return ["UNPARSEABLE " + (err or out)[-120:]]


def part_a(tmp):
    """A1 (SEC101-01): outside phase 4 a prose grant in the parent remarks or the task line fires SB12."""
    via_remarks = audit(build(tmp, remarks="Parent remarks (not ground truth):\n1. %s\n" % PROSE))
    via_task = audit(build(tmp, task=PROSE))
    ok = "SB12" in via_remarks and "SB12" in via_task
    msgs = ["prose grant in --remarks -> %s (expected SB12)" % via_remarks,
            "prose grant in --task -> %s (expected SB12)" % via_task]
    # cycle 2 (D-3, SEC102-03): the four bypasses the auditor found
    variants = [
        ("inflected verb", "1. The producer creates `scripts/new_tool.py` for this item.\n"),
        ("verb off the list", "1. Add `scripts/new_tool.py` with the helper.\n"),
        ("negation elsewhere in the sentence", "1. Write `scripts/new_tool.py` with no other change.\n"),
        ("level-2 heading typed in the remarks", "## Context\n\nUpdate `scripts/new_tool.py` as needed.\n"),
    ]
    for label, line in variants:
        found = audit(build(tmp, remarks="Parent remarks (not ground truth):\n" + line))
        ok = ok and "SB12" in found
        msgs.append("%s in --remarks -> %s (expected SB12)" % (label, found))
    return ok, msgs


def part_b(tmp):
    """A2: no false positive - every briefing this engagement dispatched re-audits PASS; the T1 check holds."""
    msgs, ok = [], True
    for brief in sorted(glob.glob(os.path.join(BASE, "audits", "HUB-*-brief.md"))):
        item = os.path.basename(brief)[:-len("-brief.md")]
        spec = os.path.join(BASE, "specs", item + ".md")
        with open(brief, encoding="utf-8") as handle:
            text = handle.read()
        role = re.search(r"^\| Child \| `([^`]+)` \|", text, re.M).group(1)
        found = audit(text, role=role, spec=spec)
        ok = ok and found == []
        msgs.append("%s (%s) -> %s" % (item, role, found or "PASS"))
    code, out, err = run([sys.executable, os.path.join(BASE, "checks", "HUB-TLG-101.py")])
    ok = ok and code == 0
    msgs.append("HUB-TLG-101 acceptance (T1 stays fixed) exit %d" % code)
    return ok, msgs


def part_c(tmp):
    """A3 (SEC101-02): a 'Briefing status' row outside the section-1 table does not make a prompt generated."""
    generated = build(tmp)
    hand = ("# Hand-written prompt\n\n| Field | Value |\n|---|---|\n| Phase authorized | Phase 1 - DISCOVERY |\n"
            "| Writes permitted | NO |\n\nRead the files and report.\n\n" + PROSE + "\n\n"
            "## Quoted material\n\n| Field | Value |\n|---|---|\n"
            "| Briefing status | COMPLETE (generated by spawn_brief_builder.py; quoted) |\n")
    found_hand = audit(hand)
    clean = audit(generated)
    ok = "SB12" in found_hand and clean == []
    return ok, ["hand prompt with a stray 'Briefing status' row and a prose grant -> %s (expected SB12: it is still "
                "read as a hand prompt)" % found_hand,
                "generated briefing -> %s (expected none)" % clean]


def part_d(tmp):
    """A4 (SEC101-05): '*' and numbered list items under the builder's Granted paths section are grants."""
    spec5 = os.path.join(tmp, "HUB-SEC-901.md")
    with open(SPEC, encoding="utf-8") as handle:
        text = handle.read()
    text = text.replace("HUB-SEC-101", "HUB-SEC-901").replace("| Phase authorized | 1 (read-only review)", "| Phase authorized | 5 (read-only review)")
    with open(spec5, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    briefing = build(tmp, phase="5", spec=spec5, work_item="HUB-SEC-901")
    match = re.search(r"^### Granted paths[^\n]*$", briefing, re.M)
    if not match:
        return False, ["no '### Granted paths' heading in the phase-5 briefing"]
    msgs, ok = [], True
    for bullet in ("* `scripts/model_map.json`", "1. `scripts/model_map.json`", "- `scripts/model_map.json`",
                   "+ `scripts/model_map.json`", "1) `scripts/model_map.json`"):  # the last two: SEC102-05
        injected = briefing[:match.end()] + "\n\n" + bullet + briefing[match.end():]
        found = audit(injected, spec=spec5)
        ok = ok and "SB12" in found
        msgs.append("%r under the section -> %s (expected SB12)" % (bullet, found))
    return ok, msgs


def count(path, pattern):
    with open(path, encoding="utf-8") as handle:
        return len(re.findall(pattern, handle.read(), re.M))


def part_e(tmp):
    """A5: the suite is green, gained tests, and the new tests fail on the baseline auditor."""
    msgs = []
    code, out, err = run([sys.executable, "-m", "unittest", "tests.test_subagent_briefing"])
    msgs.append("suite exit %d: %s" % (code, (err.strip().split("\n") or [""])[-1]))
    test_now = os.path.join(HUB, "tests", "test_subagent_briefing.py")
    test_base = os.path.join(BASELINE, "test_subagent_briefing.py")
    n_now, n_base = count(test_now, r"^    def test_"), count(test_base, r"^    def test_")
    a_now, a_base = count(test_now, r"self\.assert"), count(test_base, r"self\.assert")
    msgs.append("tests %d now / %d baseline; assertions %d now / %d baseline" % (n_now, n_base, a_now, a_base))
    ok = code == 0 and n_now > n_base and a_now >= a_base
    with open(test_now, encoding="utf-8") as handle:
        text = handle.read()
    root_line = 'ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))'
    scripts_line = 'SCRIPTS = os.path.join(SKILL, "scripts")'
    if text.count(root_line) != 1 or text.count(scripts_line) != 1:
        return False, msgs + ["cannot retarget the test file: ROOT or SCRIPTS line changed"]
    codes = {}
    for label, overlay in (("control", None), ("baseline", BASELINE)):
        skill = os.path.join(tmp, label, "subagent-briefing")
        shutil.copytree(os.path.dirname(SCRIPTS), skill, ignore=shutil.ignore_patterns("__pycache__"))
        if overlay:
            shutil.copy(os.path.join(overlay, "spawn_prompt_auditor.py"), os.path.join(skill, "scripts"))
        retarget = os.path.join(tmp, label, "test_retargeted.py")
        with open(retarget, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text.replace(root_line, "ROOT = %r" % HUB)
                         .replace(scripts_line, "SCRIPTS = %r" % os.path.join(skill, "scripts")))
        code_r, _, err_r = run([sys.executable, retarget])
        codes[label] = code_r
        msgs.append("new suite against the %s auditor exit %d: %s" % (label, code_r, (err_r.strip().split("\n") or [""])[-1]))
    return ok and codes["control"] == 0 and codes["baseline"] != 0, msgs


def part_f(tmp):
    code, out, err = run([sys.executable, os.path.join(HUB, "scripts", "script_contract_linter.py"),
                          SCRIPTS, "--strict"])
    return code == 0, ["script contract (--strict) on the skill's scripts exit %d" % code]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    args = ap.parse_args()
    tmp = tempfile.mkdtemp(prefix="hub-tlg-109-")
    results = {}
    try:
        for name, fn in (("A", part_a), ("B", part_b), ("C", part_c), ("D", part_d), ("E", part_e), ("F", part_f)):
            sub = os.path.join(tmp, name)
            os.makedirs(sub)
            try:
                ok, msgs = fn(sub)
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
        print("HUB-TLG-109: %s" % ("PASS" if passed else "FAIL"))
    return 0 if passed else 1


PYCACHE = tempfile.mkdtemp(prefix="hub-tlg-109-pycache-")

if __name__ == "__main__":
    sys.exit(main())
