HUB-AGT-821 cycle 2 is done. `py planning/paradigm-convergence/checks/HUB-AGT-821.py --child` exits 0 with A1-A5 and A7-A9 PASS. A6 is skipped in --child mode and left to the parent.

1. Summary: I made spec items 4 and 5, and nothing else.
- `templates/work-item-spec.md`, section 3: after the acceptance table and before the acceptance command, I added a one-row `Observation` table. It takes the command, input and output path of one run of the artifact on real input, or `exempt: <class>` (template, standard or `context/`, per D-3).
- `templates/work-item-spec.md`, section 7: the retention sentence now says a product ecosystem may purge only once the item is `exited` and every row points somewhere durable. It also says a `none` row counts only with a reason that says why the requirement needs no `lasting home`.
- `skills/spec-driven-workflow/SKILL.md`, Closure Step: it now states the same two conditions, `exited` and `lasting home`, in the skill's own words. I added no hub path.
- Sections 0-2 and 4-6 of the template are unchanged. A1 compares the text before section 3 with the baseline, and the Observation row sits after that point.

2. Files written:
- `templates/work-item-spec.md`, sha256 `f7cf13f6deafbb322ac7a096885cb9763d04bb9507ec417acfbd92ec15600413`
- `skills/spec-driven-workflow/SKILL.md`, sha256 `58c57e1e5fef9dd9d913731a40dda75d6c58ccf1bdeda1a1865a824a64f1bff5`

3. Checks run: the command above, exit 0, pass code 0.

4. Acceptance:
- A1: PASS
- A2: PASS
- A3: PASS
- A4: PASS
- A5: PASS
- A6: NOT_APPLICABLE. The skill is compiled into the registration, which the parent recompiles (D-ESC-1).
- A7: PASS
- A8: PASS
- A9: PASS

5. Deviations: none.

6. Open risks: none.

7. Awaiting a human order: none. I ran no git write.

```json
{"envelope_version": "1.0", "work_item": "HUB-AGT-821", "producer": "cs-agent-designer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "templates/work-item-spec.md", "sha256": "f7cf13f6deafbb322ac7a096885cb9763d04bb9507ec417acfbd92ec15600413"}, {"path": "skills/spec-driven-workflow/SKILL.md", "sha256": "58c57e1e5fef9dd9d913731a40dda75d6c58ccf1bdeda1a1865a824a64f1bff5"}], "checks_run": [{"command": "py planning/paradigm-convergence/checks/HUB-AGT-821.py --child", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS"}, {"row": "A6", "result": "NOT_APPLICABLE", "reason": "skill is compiled into the registration, which the parent recompiles after ARC-823 (decision D-ESC-1); the check skips A6 in --child mode"}, {"row": "A7", "result": "PASS"}, {"row": "A8", "result": "PASS"}, {"row": "A9", "result": "PASS"}], "deviations": [], "open_risks": [], "awaiting_human_order": []}
```