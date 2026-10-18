**Summary:** HUB-TLG-110 is done. `py -B planning/hub-tooling-fixes/checks/HUB-TLG-110.py` exited 0, with parts A to E all PASS. All six new tests ran against real junctions, none skipped.

- **SEC101-07:** `commit()` now collects every restore or re-creation that fails. The `E-WRITE-FAILED` message then says the rollback is incomplete and names each path relative to the root. When every restore succeeds, the message is unchanged. `commit()` gained an optional `root=None` parameter, and `run()` passes it.
- **SEC101-08:** I added `link_reason(root, rel)`. It refuses a path when the path or any parent under the root is a symlink (`islink`) or a junction (`isjunction`, where it exists). It also refuses when the resolved real path leaves the root. It runs before any read, write or removal in three places, each raising `E-OUTPUT-FOREIGN` and leaving the link in place:
  - `guard_outputs` (agent outputs)
  - `guard_skills` (skill folders, including `--check`)
  - both loops of `plan_orphans` (recorded agents and skills)
- **Tests:** a new class `TestRollbackAndLinks` in `tests/test_agent_compiler.py` adds 6 tests, so the file has 158 against the baseline's 152. They cover:
  - a failed restore being named
  - the unchanged message after a complete rollback
  - a linked skill folder, with a plain compile and with `--check`
  - a linked recorded skill folder that is not removed through the link
  - a linked parent of an agent output
  - `link_reason` on plain and linked paths

  On Windows they use a real `mklink /J` junction, and on other systems a symlink. They skip with a reason if neither can be created. No existing test was changed. The `test_agent_compiler` suite passed in part D of the acceptance run (which also confirmed HUB-TLG-102's acceptance still passes), and the full `unittest` suite was not run. I never ran the compiler against the hub root.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-110", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "scripts/agent_compiler.py", "sha256": "88313be9bfb941891c9912c4533ead7538c63654e2082639fd32fd217f5cd3d1"}, {"path": "tests/test_agent_compiler.py", "sha256": "7195e9a9a025ce0bf767274d510b47591b5584e204a9163368ce5070d05bdbe8"}], "checks_run": [{"command": "py -B planning/hub-tooling-fixes/checks/HUB-TLG-110.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B -m unittest -v tests.test_agent_compiler.TestRollbackAndLinks", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS"}], "deviations": [], "open_risks": [{"risk": "link_reason checks each path component with islink/isjunction plus a realpath containment check; a link created between the check and the write (race) is not covered", "severity": "LOW", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}
```