"""Acceptance A1-A5 of HUB-TLG-004. Exit 0 only when all hold; writes nothing to the tree."""
import json
import os
import subprocess
import sys
import tempfile

K = "skills/subagent-briefing"
sys.path.insert(0, os.path.join(K, "scripts"))
import briefing_lib as lib  # noqa: E402
import spawn_prompt_auditor as auditor  # noqa: E402
import handoff_envelope_validator as validator  # noqa: E402

def run(args):
    return subprocess.run([sys.executable] + args, capture_output=True, text=True).returncode

fails = []
if run(["-m", "unittest", "tests.test_subagent_briefing"]) != 0:
    fails.append("A1 skill tests fail")
if run(["-m", "unittest", "discover", "-s", "tests"]) != 0:
    fails.append("A2 full suite fails")
if run(["scripts/script_contract_linter.py", K + "/scripts", "tests/test_subagent_briefing.py", "--strict"]) != 0:
    fails.append("A3 linter fails")
config = lib.load_config(os.path.join(K, "assets", "briefing-config.hub.json"))
root = os.path.abspath(".")
for form in ('gh api --method=POST repos/x/y/pulls', 'gh api repos/x/y/issues -f title=x',
             'gh pr checkout 12', 'git -C "dir with space" push origin main',
             'git subtree push --prefix x origin main', 'git subtree add --prefix x y main',
             'git lfs push origin main'):
    ids = {f["id"] for f in auditor.audit("Then run: " + form + "\n", config, root, "cs-tooling-engineer", True, None)}
    if "SB13" not in ids:
        fails.append("A4 SB13 does not fire on: " + form)
bad = open(os.path.join(K, "assets", "bad-prompt.example.md"), encoding="utf-8").read()
fired = {f["id"] for f in auditor.audit(bad, config, root, "cs-prompt-engineer", True, None)}
if fired != {f[0] for f in auditor.FINDINGS}:
    fails.append("A4 negative fixture fires %d of %d ids" % (len(fired), len(auditor.FINDINGS)))
env = json.load(open(os.path.join(K, "assets", "fixtures", "envelope-valid.json"), encoding="utf-8"))
bare = tempfile.mkdtemp()
rules = {f["rule"] for f in validator.validate(env, config, bare, None, None)}
if "ENV006" not in rules:
    fails.append("A5 no ENV006 when the lanes cannot be read")
F = os.path.join(K, "assets", "fixtures")
if run([os.path.join(K, "scripts", "handoff_envelope_validator.py"), os.path.join(F, "envelope-broken.json"),
        "--root", os.path.join(F, "envelope-root"), "--expect-producer", "cs-prompt-engineer",
        "--expect-work-item", "HUB-TLG-002", "--expect-rules", os.path.join(F, "envelope-broken.expected.json")]) != 0:
    fails.append("A5 pinned broken envelope does not match")
print("\n".join(fails) if fails else "HUB-TLG-004 A1-A5 PASS")
sys.exit(1 if fails else 0)
