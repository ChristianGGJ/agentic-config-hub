HUB-TLG-831 is delivered. `py -B planning/paradigm-convergence/checks/HUB-TLG-831.py --child` exits 0 with A1-A6 PASS; A7 was skipped in `--child` mode (parent only). I ran both observation commands on real input myself, and both exit 0.

**Summary**
- **Builder (IMP-15):** the new checks sit in `spawn_brief_builder.py` and run before section quoting.
  - The `Work class` first token must be S, M, L or IRREVERSIBLE, else the builder refuses naming the row.
  - S is refused when `Gated files` is not `none`, when the cell cites a high-risk item, or when section 3 has no `Acceptance command` block.
  - IRREVERSIBLE is refused when `Gated files` is `none`, or when section 4 (Rollback) is missing or says nothing can be undone.
  - A spec with no `Work class` row still builds; its header says `Work class: not declared`.
- **Builder (IMP-17):** a `Delegation reason` row must name one of the five reasons, else the builder refuses naming the row. A spec without the row still builds.
- **Conformance tests:** `TestWorkClassNeverLowersAGate` in `tests/test_gate_conformance.py` shows an ungated irreversible step fails R1 for each of S, M, L and IRREVERSIBLE, and passes once gated.
- **Guard:** `tests/test_stale_rules.py` has the five new clause-text REQUIRED rows, and the existing label rows are kept.
- **Bench:** `scripts/friction_bench.py` reports a `work_classes` metric per engagement. It is `n/a` when there is no `specs/` folder.
- **Observation 1:** the builder on the real spec `HUB-AGT-831.md` exits 0, and its briefing passes `spawn_prompt_auditor.py --strict` with 0 findings.
- **Observation 2:** `friction_bench.py --planning planning --json` exits 0. For paradigm-convergence it counts L=3 and undeclared=26.

**Files written (sha256)**
- `skills/subagent-briefing/scripts/spawn_brief_builder.py`: 8348ce3cd26de10a8c72124eb97823b35feb384522c0a7830f605ca41b116d7e
- `tests/test_subagent_briefing.py`: c6ad22f16fb0e7627a511271b2eb5f0c04fba296512d32689772924813ee6118
- `tests/test_gate_conformance.py`: fd0c374efef7fc9cf4c01d9e6e346186174429d85d96bdfa971109953873b64d
- `tests/test_stale_rules.py`: 2f87a7e17e8a890a5b0fdcedc28009b4d0d1000297f42b8c081b422dae734ff6
- `scripts/friction_bench.py`: 9ab4dda24f041e1c6d3e1a30dee71178b038c151c6dbb9373bf2ad31cc7762aa
- `tests/test_friction_bench.py`: 0dd05bbf90f1d35a5d61ae7625074daa4763a665efc174a163ba51957378723d
- `skills/subagent-briefing/scripts/briefing_lib.py` is granted but unchanged (8d4bf794...). `spec_field` and `find_section` were enough.

**Checks run**
- The acceptance check with `--child` exits 0. The unittest suite inside it passed, so no registration drift showed up.
- The linter `--strict` has zero findings on the seven files.
- No existing test was removed, and 16 tests were added.

I added a new test in `tests/test_friction_bench.py`, and changed an existing one there. `test_empty_engagement_is_all_na` pins the exact metric key list, so I added `work_classes` to that list. The assertion is not weakened: the key set is still compared exactly and every value must still be `n/a`.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-831", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "skills/subagent-briefing/scripts/spawn_brief_builder.py", "sha256": "8348ce3cd26de10a8c72124eb97823b35feb384522c0a7830f605ca41b116d7e"}, {"path": "tests/test_subagent_briefing.py", "sha256": "c6ad22f16fb0e7627a511271b2eb5f0c04fba296512d32689772924813ee6118"}, {"path": "tests/test_gate_conformance.py", "sha256": "fd0c374efef7fc9cf4c01d9e6e346186174429d85d96bdfa971109953873b64d"}, {"path": "tests/test_stale_rules.py", "sha256": "2f87a7e17e8a890a5b0fdcedc28009b4d0d1000297f42b8c081b422dae734ff6"}, {"path": "scripts/friction_bench.py", "sha256": "9ab4dda24f041e1c6d3e1a30dee71178b038c151c6dbb9373bf2ad31cc7762aa"}, {"path": "tests/test_friction_bench.py", "sha256": "0dd05bbf90f1d35a5d61ae7625074daa4763a665efc174a163ba51957378723d"}], "checks_run": [{"command": "py -B planning/paradigm-convergence/checks/HUB-TLG-831.py --child", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -I -B skills/subagent-briefing/scripts/spawn_brief_builder.py --parent cs-agentic-system-architect --role cs-agent-designer --work-item HUB-AGT-831 --spec planning/paradigm-convergence/specs/HUB-AGT-831.md --phase 4 --paths agents/cs-agentic-system-architect.md --task observe", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B scripts/friction_bench.py --planning planning --json", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS"}, {"row": "A6", "result": "PASS"}, {"row": "A7", "result": "NOT_APPLICABLE", "reason": "the spec says parent only, after HUB-ARC-832; skipped in --child mode"}], "deviations": [], "open_risks": [{"risk": "The 'security' and 'concurrency' words in a Work class cell count as a high-risk phrase and make an S spec refuse, so a cell such as 'S (not a security change)' would also refuse. This errs toward the higher class, as section 11 says.", "severity": "LOW", "owner": "cs-agentic-system-architect"}, {"risk": "SKILL.md refusal table for the new class and reason refusals is not updated; the spec lists it as out of scope (SEC823-06 f).", "severity": "LOW", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}
```