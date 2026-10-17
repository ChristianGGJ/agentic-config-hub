"""Acceptance A2-A5 of HUB-AGT-001 (A1 is the HITL validator, run before this). Exit 0 only when all hold."""
import sys
wf = open("workflows/team-development.md", "rb").read()
sk = open("skills/CLAUDE.md", "rb").read()
text = wf.decode("utf-8")
fails = []
for needle in ("spawn_brief_builder.py", "spawn_prompt_auditor.py", "handoff_envelope_validator.py",
               "context/spawn-contract.md", "context/agent-lanes.md"):
    if needle not in text:
        fails.append("A2 missing " + needle)
if any("engine writes" in l and "MANIFEST.md" in l for l in text.split("\n")):
    fails.append("A3 engine-writes-the-ledger sentence present")
st = sk.decode("utf-8")
for needle in ("The 41 Current Skills", "subagent-briefing/SKILL.md"):
    if needle not in st:
        fails.append("A4 missing " + needle)
if sum(c > 127 for c in wf) > 6:
    fails.append("A5 workflow gained non-ASCII bytes")
if sum(c > 127 for c in sk) != 66:
    fails.append("A5 skills/CLAUDE.md non-ASCII count changed from 66")
print("\n".join(fails) if fails else "HUB-AGT-001 A2-A5 PASS")
sys.exit(1 if fails else 0)
