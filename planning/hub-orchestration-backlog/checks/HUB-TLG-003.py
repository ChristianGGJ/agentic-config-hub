"""Acceptance A1-A5 of HUB-TLG-003. Exit 0 only when all hold; writes nothing to the tree."""
import subprocess
import sys

def run(args):
    return subprocess.run([sys.executable] + args, capture_output=True, text=True).returncode

fails = []
if run(["scripts/validate_repo.py"]) != 0:
    fails.append("A1 validate_repo fails")
if run(["-m", "unittest", "tests.test_validate_repo_registration"]) != 0:
    fails.append("A2 registration tests fail")
if run(["scripts/script_contract_linter.py", "scripts/validate_repo.py", "tests/test_validate_repo_registration.py", "--strict"]) != 0:
    fails.append("A3 linter fails")
if run(["-m", "unittest", "discover", "-s", "tests"]) != 0:
    fails.append("A4 full suite fails")
src = open("scripts/validate_repo.py", encoding="utf-8").read()
test = open("tests/test_validate_repo_registration.py", encoding="utf-8").read()
if "harness/compile-report.json" in src:
    fails.append("A5 dead seed path still present")
for needle in ("only_report_missing", "spawn-contract", ".agents"):
    if needle not in test:
        fails.append("A5 test file lacks " + needle)
print("\n".join(fails) if fails else "HUB-TLG-003 A1-A5 PASS")
sys.exit(1 if fails else 0)
