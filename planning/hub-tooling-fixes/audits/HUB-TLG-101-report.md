HUB-TLG-101 is done and the acceptance command passes. Parts A to E of `planning/hub-tooling-fixes/checks/HUB-TLG-101.py` all print PASS. I read the exit code from the printed `HUB-TLG-101: PASS` line, because the shell blocked `$?`. The script contract linter and the `unittest` suite also passed. I didn't run the repo-wide `validate_repo.py`.

**Changes**
- **Builder:** in any phase other than 4, section 3 now carries a `### Granted paths` heading with the single item `- none`. The section 1 row "Writes permitted | NO - this phase writes nothing" is unchanged.
- **Auditor, generated briefings:** a briefing counts as generated when its "Briefing status" row says so. Its grants come only from the unique level-3 `Granted paths` heading inside the unique level-2 `3. Write paths` section. Quoted spec text and attachments never yield a grant, and a quoted `Granted paths` heading can't be picked up.
- **Missing section:** a generated briefing with no unique `Granted paths` section fires SB4.
- **Hand-written prompts:** they keep the old fallback.
- **Tests:**
  - **Changed (1):** one existing case in `test_mutations_kill_the_matching_detector` replaced the old section-3 sentence "Granted paths: none." with `### Granted paths\n\n- none`. Its expected findings `{SB11, SB12}` and its assertion are unchanged.
  - **Added (1):** `test_read_only_brief_has_an_empty_grant_section`. It covers a quoted-grant spec that audits clean, an injected path that fires SB12, and a deleted section that fires SB4.
  - **Total:** 33 tests now, against 32 at baseline.
  - **Baseline check:** the added test fails against the baseline scripts with 2 failures.

**Checks run**

| Command | Exit code | Passing code |
|---|---|---|
| `py -m unittest tests.test_subagent_briefing` | 0 | 0 |
| `py planning/hub-tooling-fixes/checks/HUB-TLG-101.py` | 0 (from the PASS line) | 0 |
| script contract linter on the skill's `scripts/` folder, via acceptance part E | 0 | 0 |

**Acceptance**
- A1: PASS
- A2: PASS
- A3: PASS
- A4: PASS
- A5: PASS

**Deviations:** none.

**Open risks**
- **LOW, owner `cs-tooling-engineer`:** an injected path under the builder's section also fires SB11 (the path is outside the lane), not only SB12. That's expected, and the check only requires SB12.

**Awaiting a human order:** none. I made no git writes.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-101", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "skills/subagent-briefing/scripts/spawn_brief_builder.py", "sha256": "b59b11f80a3e165e5225cc43d14be53e64fc046da1f95f38a45884c4bc81fcd1"}, {"path": "skills/subagent-briefing/scripts/spawn_prompt_auditor.py", "sha256": "f6583f3ef227f5914e7ea82c49f42290d38e89f7651bb31cbd1b6b38bf929156"}, {"path": "tests/test_subagent_briefing.py", "sha256": "3fe15e6d3ea4e9be4ee630b7e835b90fdc408fdffdc72e4a2ae647ad870a2555"}], "checks_run": [{"command": "py -m unittest tests.test_subagent_briefing", "exit_code": 0, "expected_exit_code": 0}, {"command": "py planning/hub-tooling-fixes/checks/HUB-TLG-101.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "py scripts/script_contract_linter.py skills/subagent-briefing/scripts --strict (acceptance part E)", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS"}], "deviations": [], "open_risks": [{"risk": "an injected grant also fires SB11 (outside the lane) besides SB12; expected, the check requires only SB12", "severity": "LOW", "owner": "cs-tooling-engineer"}], "awaiting_human_order": []}
```