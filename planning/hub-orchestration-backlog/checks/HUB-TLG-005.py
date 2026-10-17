"""Acceptance A1-A4 of HUB-TLG-005."""
import subprocess
import sys
raw = open("skills/subagent-briefing/SKILL.md", "rb").read()
text = raw.decode("utf-8")
fails = []
if "describes it in words" not in text or "D-17" not in text:
    fails.append("A1 N1 rule missing")
row = [l for l in text.split("\n") if l.startswith("| SB13 |")]
if not row or "pull" not in row[0] or "merge" not in row[0]:
    fails.append("A2 SB13 row lacks the pull and merge subtree forms")
if any(c > 127 for c in raw):
    fails.append("A3 non-ASCII bytes")
if subprocess.run([sys.executable, "-m", "unittest", "tests.test_subagent_briefing"], capture_output=True).returncode != 0:
    fails.append("A4 skill tests fail")
print("\n".join(fails) if fails else "HUB-TLG-005 A1-A4 PASS")
sys.exit(1 if fails else 0)
