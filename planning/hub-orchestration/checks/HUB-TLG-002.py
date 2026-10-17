"""Acceptance A1-A4 of HUB-TLG-002. Exit 0 only when all hold; writes nothing to the tree."""
import subprocess
import sys

def run(args):
    p = subprocess.run([sys.executable] + args, capture_output=True, text=True)
    return p.returncode

fails = []
if run(["-m", "unittest", "tests.test_agent_compiler"]) != 0:
    fails.append("A1 compiler tests fail")
if run(["-m", "unittest", "discover", "-s", "tests"]) != 0:
    fails.append("A2 full suite fails")
if run(["scripts/script_contract_linter.py", "tests/test_agent_compiler.py", "--strict"]) != 0:
    fails.append("A3 linter fails")
if "read_bytes(os.path.join(HUB_AGENTS" in open("tests/test_agent_compiler.py", encoding="utf-8").read():
    fails.append("A4 the test still reads the live registration")
print("\n".join(fails) if fails else "HUB-TLG-002 A1-A4 PASS")
sys.exit(1 if fails else 0)
