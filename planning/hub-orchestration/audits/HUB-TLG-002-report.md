**Summary.** HUB-TLG-002 is done. `test_ta12_a_source_that_would_overwrite_a_hand_written_agent_is_refused` now writes its own hand-written agent into the scratch folder instead of reading the live `.claude/agents/cs-agent-designer.md`. Its assertions are unchanged: exit 1, `E-OUTPUT-FOREIGN`, bytes unchanged.

I also changed `test_ta12_hand_written_agents_are_neither_read_nor_overwritten`. It copied every live `cs-*.md` into scratch, and that copy was the `read_bytes(os.path.join(HUB_AGENTS` read that acceptance check A4 rejects. It now writes two small hand-written agents, `cs-hand-written-one` and `cs-hand-written-two`, into scratch. Its assertions are unchanged.

The remaining uses of `HUB_AGENTS` only hash the folder to confirm the tests leave it untouched, so they stay.

**Files written**
- `tests/test_agent_compiler.py`, sha256 `aaade7b5eee0151e2196901a6bbb70ebc2c1447ceb7560a2d1aed62691cf0fd1`

**Checks run** (pass = exit 0)
- `py planning/hub-orchestration/checks/HUB-TLG-002.py` exited 0 and printed "A1-A4 PASS". Its first run exited 1 on A4, which is why I changed the second test.
- `py -m unittest discover -s tests` exited 0, with 706 tests OK. This includes the compiler tests (A1, A2).
- `py scripts/script_contract_linter.py tests/test_agent_compiler.py --strict` exited 0, with 0 errors and 0 warnings (A3).

**Acceptance:** A1, A2, A3 and A4 all PASS.

**Deviations:** none.

**Open risks:** none.

**Awaiting a human order:** none. I ran no git commands.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-002", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "tests/test_agent_compiler.py", "sha256": "aaade7b5eee0151e2196901a6bbb70ebc2c1447ceb7560a2d1aed62691cf0fd1"}], "checks_run": [{"command": "py planning/hub-orchestration/checks/HUB-TLG-002.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -m unittest discover -s tests", "exit_code": 0, "expected_exit_code": 0}, {"command": "py scripts/script_contract_linter.py tests/test_agent_compiler.py --strict", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}], "deviations": [], "open_risks": [], "awaiting_human_order": []}
```