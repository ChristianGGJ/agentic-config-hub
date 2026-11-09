HUB-TLG-821 summary: I wrote scripts/friction_bench.py and tests/test_friction_bench.py, the only two scope rows. The acceptance command `py -B planning/paradigm-convergence/checks/HUB-TLG-821.py` exited 0 with A1-A8 all PASS. On the real planning/ folder it found 15 engagements with measured child turns, and the output was ASCII.

Design notes:
- Absent data is always the string "n/a", never 0.
- A broken JSON line or an unreadable file goes to the top-level "skipped" list with its path and reason.
- No composite or score field exists anywhere in the output. The docstring states the source of every metric and that "n/a" means "not recorded", not "zero".
- Without --json the tool prints a readable table. A missing --planning folder exits 2.
- Verdict lines are classified by the first token after `VERDICT:`.
- I did not run the contract linter or the unittest suite separately, only through A7 and A8 of the check script.

Files written (sha256):
- scripts/friction_bench.py: 08d279d942c79c67ae0e7e6e7f7b7aecbf2e7ebb3dd4525f756c0a850fd09a9b
- tests/test_friction_bench.py: b861cd85a04407a3569a54927d16403a540de8e5c9ec97d26f81b4a5064e7158

Checks run, all expecting exit 0 and all got 0:
- the acceptance command above, which includes:
  - `python -B -m unittest tests.test_friction_bench` (A7)
  - `script_contract_linter.py --strict` on both files, zero findings (A7)
  - `python -B -m unittest discover -s tests` (A8)

Deviations: none. Open risks: none beyond the spec. The `"n/a"` reading of "not recorded" is only as good as each engagement's recorded artifacts, which the docstring says.

Awaiting a human order: none. I ran no git write.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-821", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "scripts/friction_bench.py", "sha256": "08d279d942c79c67ae0e7e6e7f7b7aecbf2e7ebb3dd4525f756c0a850fd09a9b"}, {"path": "tests/test_friction_bench.py", "sha256": "b861cd85a04407a3569a54927d16403a540de8e5c9ec97d26f81b4a5064e7158"}], "checks_run": [{"command": "py -B planning/paradigm-convergence/checks/HUB-TLG-821.py", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS"}, {"row": "A6", "result": "PASS"}, {"row": "A7", "result": "PASS"}, {"row": "A8", "result": "PASS"}], "deviations": [], "open_risks": [], "awaiting_human_order": []}
```