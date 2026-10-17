"""Acceptance A1-A4 of HUB-TLG-001. Exit 0 only when all hold; writes nothing to the tree."""
import subprocess
import sys

def run(args):
    p = subprocess.run([sys.executable] + args, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr

fails = []
code, out = run(["scripts/validate_repo.py"])
if code != 0 or "REGISTRATION" not in out or "SPAWN TOOL" not in out:
    fails.append("A1 validate_repo exit %d, REGISTRATION %s, SPAWN TOOL %s" % (code, "REGISTRATION" in out, "SPAWN TOOL" in out))
code, out = run(["-m", "unittest", "tests.test_validate_repo_registration"])
if code != 0:
    fails.append("A2 new tests exit %d" % code)
code, out = run(["scripts/script_contract_linter.py", "scripts/validate_repo.py", "tests/test_validate_repo_registration.py", "--strict"])
if code != 0:
    fails.append("A3 linter exit %d" % code)
code, out = run(["-m", "unittest", "discover", "-s", "tests"])
if code != 0:
    fails.append("A4 full suite exit %d" % code)
print("\n".join(fails) if fails else "HUB-TLG-001 A1-A4 PASS")
sys.exit(1 if fails else 0)
