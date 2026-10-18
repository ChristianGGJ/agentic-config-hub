HUB-TLG-102 is done and the acceptance command passes. The full `unittest` suite has one failure, `test_real_tree_has_no_drift`, which my change did not cause.

**What I checked**
- `py -B planning/hub-tooling-fixes/checks/HUB-TLG-102.py` exits 0 with parts A to G all PASS. In part F the new compiler suite passes and fails against the baseline compiler (10 failures, 1 error).
- `py -B -m unittest tests.test_agent_compiler` passes: 152 tests now against 139 at baseline, and 453 assertions against 397.
- `script_contract_linter.py --strict` on both files passes with 0 errors and 0 warnings.
- `py -B -m unittest discover -s tests` ran 735 tests with one failure, `test_validate_repo_registration.RegistrationTests.test_real_tree_has_no_drift`. The drift it reports is four `subagent-briefing/scripts/spawn_*.py` copies under `.claude/skills` and `.agents/skills`. Their sources are uncommitted modifications in your starting `git status`, and the `--check` I ran on the hub reported no orphan removals. The orchestrator's recompile at integration should clear it.

**Design of the fix**
- **Removal (T2a):** a compile removes every recorded skill file that the source no longer produces. This happens in the same commit group as the writes. A hand-added or hand-edited file in a recorded folder is still refused with `E-OUTPUT-FOREIGN`, so only recorded, unedited files are ever removed.
- **Removal (T2b):** an `--all` run also removes the outputs and report entry of any recorded agent whose source is not in the `--sources` folders. It also removes the registration of any skill no agent of the run lists.
  - Agent outputs are removed only if they sit at their canonical path and match the recorded sha256.
  - Skill names must be plain folder names.
  - Empty folders left behind are pruned, stopping at `.claude/skills`, `.agents/skills`, `.claude/agents` and `.agents/agents`.
- **Check and dry-run:** `--check` reports each pending removal as drift with state `extra`. `--dry-run` lists it under `pending` with the same state. Neither removes anything.
- **Order and rollback:** `commit` now does writes first, then removals, then the report last. Any `OSError` restores every write and removal byte for byte and exits 1 with `E-WRITE-FAILED`. Writes still all go through `_write_atomic`.
- **Interrupted run (T3):** before its first skill write, a run writes `<report>.pending`. It holds the sha256 of every skill file the run is about to write.
  - The next run accepts a file at one of those hashes as the compiler's own work. A file at any other hash is still a hand edit and is refused.
  - A second kill merges into the record instead of forgetting the first.
  - The record is cleared once the run has settled the skills it names. A failed run restores the old record.
  - I chose a hash record over simply trusting the folder because trusting it would also accept a genuine hand edit made after the interruption.
- **Result shape:** the result gains a `removed` list, and `stale` is kept but always empty. The text output now prints `[REMOVED]` and `[WOULD-REMOVE]` lines instead of `[STALE]`.

**Changes to existing tests (neither weakened)**
- `test_a_file_that_left_the_source_stays_and_is_reported` pinned the old behaviour that an orphan file stays. I replaced it with `test_a_file_that_left_the_source_is_removed_by_the_next_compile`, which keeps the `--check` extra-drift assertions.
- `test_entries_of_agents_outside_the_run_are_kept` ran `--all` on another folder, which now removes the other agent by spec. It now uses `--agent`, so the "outside the run are kept" intent still holds for a named-source run. The `--all` case is covered by the new tests.

**Files written**
- `scripts/agent_compiler.py` (sha256 `c67108ce97c07cdcae531da25c8558dbeaefc2743b60eaccbd41c5e75c591e65`)
- `tests/test_agent_compiler.py` (sha256 `ef6d393aec7cf126528df8f59ad15c48f930a86f36c0cc0798d9a950c6946e87`)

I did not run the compiler against the hub root. Both `--check` runs on the hub wrote nothing, and my own `--agent` check used a throwaway report path.

**Open risks**
- **MEDIUM, owner `cs-agentic-system-architect`:** an `--all` run now removes report-recorded agents and skills that are outside the `--sources` folders, as the spec requires. Before an `--all` recompile of the hub, confirm that `scripts/harness/compile-report.json` only records agents compiled from the folders you pass, or `--check` will list the others as `extra`.
- **LOW, owner `cs-tooling-engineer`:** an orphan agent removal covers both harnesses even when `--target` is narrowed. A narrowed `--check` therefore sees only one half of that drift.
- **LOW, owner `cs-tooling-engineer`:** `<report>.pending` is a new transient file next to the report. It exists only between a kill and the next compile.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-102", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "scripts/agent_compiler.py", "sha256": "c67108ce97c07cdcae531da25c8558dbeaefc2743b60eaccbd41c5e75c591e65"}, {"path": "tests/test_agent_compiler.py", "sha256": "ef6d393aec7cf126528df8f59ad15c48f930a86f36c0cc0798d9a950c6946e87"}], "checks_run": [{"command": "py -B planning/hub-tooling-fixes/checks/HUB-TLG-102.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B -m unittest tests.test_agent_compiler", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B scripts/script_contract_linter.py scripts/agent_compiler.py tests/test_agent_compiler.py --strict", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B -m unittest discover -s tests", "exit_code": 1, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS"}, {"row": "A6", "result": "PASS"}, {"row": "A7", "result": "PASS"}], "deviations": [], "open_risks": [{"risk": "tests.test_validate_repo_registration test_real_tree_has_no_drift fails in the full suite: the hub's .claude/.agents copies of subagent-briefing scripts lag their uncommitted sources; not caused by this change, cleared by the orchestrator's recompile at integration", "severity": "MEDIUM", "owner": "cs-agentic-system-architect"}, {"risk": "an --all run now removes report-recorded agents and skills outside the --sources folders (as specified); confirm the hub report only records agents of the folders passed before recompiling the hub", "severity": "MEDIUM", "owner": "cs-agentic-system-architect"}, {"risk": "orphan agent removal covers both harnesses even with a narrowed --target", "severity": "LOW", "owner": "cs-tooling-engineer"}, {"risk": "new transient <report>.pending file exists between a kill and the next compile", "severity": "LOW", "owner": "cs-tooling-engineer"}], "awaiting_human_order": []}
```