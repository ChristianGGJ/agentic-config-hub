HUB-TLG-823 report. Phase 4 is complete and all five scope rows are written. Acceptance A4 FAILS under `--child`, so I declare escalation_trigger, not success_predicate. The cause is in the check script, not in my code.

**1. Summary**
- Builder: `spawn_brief_builder.py` now refuses (exit 2, naming `0. Original request`) any heading between the section 0 and `1. Scope` headings, whatever its level. It also refuses (exit 2, naming the S# id) an S# quote cell that is not a substring of any owner quote in section 0.
- Shared parser: `briefing_lib.py` gains `headings_between`, `owner_quotes` and `quote_cells`. `owner_quotes` reads both the one-line and the template form and skips `> -` attribution lines and empty `>` lines. `quote_cells` skips cells with no double quotes, so the template placeholders stay valid.
- New tool: `owner_words_check.py --record <file> --specs <dir> [--json]` exits 0 / 1 / 2 as specified.
- `SKILL.md` documents the same-level refusal, the `S#` refusal, a new refusal-table row, and the tool with its usage.
- Tests: 8 new in `tests/test_subagent_briefing.py` (50 -> 58). They cover same-level heading refused, S# quote refused, valid spec still builds and audits clean, and 5 for `owner_words_check` (pass on record, missing quote, no quote, template form, usage error exit 2).

**2. Files written (sha256)**
- `skills/subagent-briefing/scripts/spawn_brief_builder.py` 4838cfaef722bfa3919d1af716ef504c9e832750ae2f18d0e17369cfaaef3c63
- `skills/subagent-briefing/scripts/briefing_lib.py` 3308624f45e74518bc2cbd5d4bdc4a49cbb5a15cc7ce7f5fb670e8e1dd7ebebb
- `skills/subagent-briefing/scripts/owner_words_check.py` c0d1a63dd8e6d0c2c58160ac42c4146afcba002b836d363b2628129a38678fdc
- `skills/subagent-briefing/SKILL.md` 77c91b0589d5c505e1a1393f9a89b8556b590005c33f78de2abe16174a51cf55
- `tests/test_subagent_briefing.py` ec306bc102498457b2297d01c5505e74d59e82c924c64dd7957b20255249a16c

**3. Checks run** (`py -B planning/paradigm-convergence/checks/HUB-TLG-823.py --child`, exit 1, pass is 0)
- A1 PASS, A2 PASS, A3 PASS.
- **A4 FAIL**, probe codes (on record, missing quote, no quote, template form, `--help`) = (1 1 1 1 0). The expected codes are (0 1 1 0 0).
- A5 PASS.
- A6 PASS: linter `--strict` has zero findings, the briefing suite is green, and new tests went 50 -> 58.
- A7 PASS: no failures outside registration drift.
- A8 skipped in `--child` mode.

**4. Acceptance**
- A1, A2, A3, A5, A6, A7: PASS.
- A4: FAIL (cause below).
- A8: NOT_APPLICABLE (the parent runs it after ARC-823).

**Why A4 fails.** The check script's probe copies `specs/HUB-AGT-822.md` as `A.md`. That spec now carries a third owner quote, `> 2026-11-08, amendment A-W2-1: "ok aprobado, procede con la enmienda"`. The check's temporary record lists only two quotes. The tool correctly reports that third quote as not on record, so every probe that includes `A.md` returns 1.
- **Re-test:** I ran the tool by hand on that same spec with a record that includes the amendment. The result was PASS, exit 0.
- **Bad record:** the missing-quote probe cases returned 1 for the right reason in my own tests.
- **Left unchanged:** I did not edit the check script. It is outside the scope rows, and I would not weaken a gate to get a pass.
- **Fix:** add the amendment row to the record inside `planning/paradigm-convergence/checks/HUB-TLG-823.py` (the `rec` string), or have the probe copy a spec that has no amendment.

**5. Deviations:** none. Only the five scope rows were written.

**6. Open risks**
- MEDIUM, owner cs-agentic-system-architect: `HUB-TLG-823.py` has a stale record, so A4 cannot pass until the amendment row is added.
- LOW, owner cs-tooling-engineer: the S# cell parser splits on `|`, so owner words that contain a literal pipe character would parse wrongly. No current spec has one.
- LOW: the registration (`.claude/skills`, `.agents`) is stale for this skill until the parent runs ARC-823.

**7. Awaiting a human order:** none. No git write was run.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-823", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "escalation_trigger", "files_written": [{"path": "skills/subagent-briefing/scripts/spawn_brief_builder.py", "sha256": "4838cfaef722bfa3919d1af716ef504c9e832750ae2f18d0e17369cfaaef3c63"}, {"path": "skills/subagent-briefing/scripts/briefing_lib.py", "sha256": "3308624f45e74518bc2cbd5d4bdc4a49cbb5a15cc7ce7f5fb670e8e1dd7ebebb"}, {"path": "skills/subagent-briefing/scripts/owner_words_check.py", "sha256": "c0d1a63dd8e6d0c2c58160ac42c4146afcba002b836d363b2628129a38678fdc"}, {"path": "skills/subagent-briefing/SKILL.md", "sha256": "77c91b0589d5c505e1a1393f9a89b8556b590005c33f78de2abe16174a51cf55"}, {"path": "tests/test_subagent_briefing.py", "sha256": "ec306bc102498457b2297d01c5505e74d59e82c924c64dd7957b20255249a16c"}], "checks_run": [{"command": "py -B planning/paradigm-convergence/checks/HUB-TLG-823.py --child", "exit_code": 1, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "FAIL", "reason": "the check's probe record lacks the third owner quote (amendment A-W2-1) now in HUB-AGT-822.md; the tool correctly reports it as not on record"}, {"row": "A5", "result": "PASS"}, {"row": "A6", "result": "PASS"}, {"row": "A7", "result": "PASS"}, {"row": "A8", "result": "NOT_APPLICABLE", "reason": "parent only, after ARC-823; skipped in --child mode"}], "deviations": [], "open_risks": [{"risk": "HUB-TLG-823.py probe record is stale (amendment quote missing), so A4 cannot pass", "severity": "MEDIUM", "owner": "cs-agentic-system-architect"}, {"risk": "S# cell parser splits on the pipe character", "severity": "LOW", "owner": "cs-tooling-engineer"}, {"risk": "registration copies of the skill are stale until ARC-823", "severity": "LOW", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}
```