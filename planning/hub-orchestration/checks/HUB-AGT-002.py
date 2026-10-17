"""Acceptance A2-A4 of HUB-AGT-002 (A1 is the HITL validator, run before this)."""
import re
import sys
raw = open("workflows/team-development.md", "rb").read()
text = raw.decode("utf-8")
start = text.find("in order")
loop = text[start:start + 6000] if start >= 0 else ""
items = re.findall(r"^\s*\d+\.\s.*$", loop, re.M)
snap = next((i for i, l in enumerate(items) if re.search(r"snapshot", l, re.I)), None)
disp = next((i for i, l in enumerate(items) if re.search(r"\bdispatch", l, re.I)), None)
fails = []
if snap is None or disp is None or snap >= disp:
    fails.append("A2 snapshot item %s, dispatch item %s" % (snap, disp))
if "touched files" not in loop:
    fails.append("A3 no 'touched files' in the loop")
if sum(c > 127 for c in raw) > 6:
    fails.append("A4 new non-ASCII bytes")
print("\n".join(fails) if fails else "HUB-AGT-002 A2-A4 PASS")
sys.exit(1 if fails else 0)
