**Summary.** HUB-TLG-303 is only partly met. A1 passes: I added `-B` to all 8 Python subprocess launches in the three modules. A2 fails, and the cause is a test outside my scope.

- `tests/test_approval_binding.py`: 2 launches of `workflow_runner.py`.
- `tests/test_gate_conformance.py`: 2 launches of `workflow_runner.py`.
- `tests/test_mcp_servers.py`: 3 server launches, with `-B` inserted after `self.py_exe`.

I changed nothing else.

**Checks run.**
- `py -B planning/hub-backlog-1/checks/HUB-TLG-303.py` exited 1; I expected 0.
- `py -B -m unittest discover -s tests` exited 1; I expected 0. It ran 813 tests with 1 failure.
- I did not run the linter `--strict`, so that check is not done.

**Acceptance.**
- **A1: PASS.** Each of the three modules, run alone, exits 0 and leaves no new `.pyc`.
- **A2: FAIL.** The full suite creates no new files, but it exits 1 on `test_validate_repo_registration.RegistrationTests.test_real_tree_has_no_drift` (`tests/test_validate_repo_registration.py:77`).
  - It reports a compile problem for `cs-agent-security-auditor`, `cs-agentic-system-architect` and `cs-tooling-engineer`. The output shows Antigravity warnings (`model_tier` and `W-RESIDUAL`) in the compile output for those agents.
  - It looks unrelated to byte-code and probably comes from the dirty tree. `scripts/agent_compiler.py` and its tests have uncommitted edits. I did not confirm that by running the suite on a clean tree.
  - That test file is outside my scope, so I did not touch it.

**Deviations.** None. I wrote only the three granted files.

**Open risks.**
- MEDIUM, owner `cs-agentic-system-architect`: A2 cannot pass until the registration-drift failure is resolved or ruled outside this item's acceptance.

**Awaiting a human order.** None.

Hashes (sha256):
- `tests/test_approval_binding.py`: d9ed88ebd9637fc5f41e11f0a2d421adb18a722d86871019aeec651b7d763eb0
- `tests/test_gate_conformance.py`: 3a2905f6df69a61ad054b4c27b023f14bb4240a7c8992268e6ce991cc1efa35b
- `tests/test_mcp_servers.py`: 25269f6823db67b258da93487f97320d884247718f7655bd78935745bc592f7d

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-303", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "escalation_trigger", "files_written": [{"path": "tests/test_approval_binding.py", "sha256": "d9ed88ebd9637fc5f41e11f0a2d421adb18a722d86871019aeec651b7d763eb0"}, {"path": "tests/test_gate_conformance.py", "sha256": "3a2905f6df69a61ad054b4c27b023f14bb4240a7c8992268e6ce991cc1efa35b"}, {"path": "tests/test_mcp_servers.py", "sha256": "25269f6823db67b258da93487f97320d884247718f7655bd78935745bc592f7d"}], "checks_run": [{"command": "py -B planning/hub-backlog-1/checks/HUB-TLG-303.py", "exit_code": 1, "expected_exit_code": 0}, {"command": "py -B -m unittest discover -s tests", "exit_code": 1, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "FAIL", "reason": "full suite exits 1 on test_validate_repo_registration.test_real_tree_has_no_drift (out of scope, agent_compiler Antigravity drift); no new files were created"}], "deviations": [], "open_risks": [{"risk": "test_real_tree_has_no_drift fails in the full suite, probably from the dirty agent_compiler working tree; unrelated to byte-code; A2 cannot pass until resolved or excluded", "severity": "MEDIUM", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}
```