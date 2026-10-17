# HUB-TLG-004 - subagent-briefing: missing literal forms, SB15's work item, fail-closed lane check (C10-04, C10-05, C9-07b)

| Field | Value |
|---|---|
| Work item | `HUB-TLG-004` |
| Engagement / wave | `hub-orchestration-backlog` / single wave |
| Single owner | `cs-tooling-engineer` |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at the gate on 2026-10-16 |
| Phase authorized | 4 (implementation) |
| Gated files | `skills/subagent-briefing/scripts/spawn_prompt_auditor.py`, `skills/subagent-briefing/scripts/handoff_envelope_validator.py` (gate tools, context/agent-lanes.md section 3; named in the approved manifest row) |
| Depends on | findings C10-04 and C10-05 of `planning/hub-orchestration/audits/HUB-SEC-010-verdict.md`; C9-07 of `planning/hub-orchestration/audits/HUB-SEC-009-verdict.md` |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 60 tool calls (control plane: 50 child turns headless + 10 parent verification); `max_iterations` 3 |

## 1. Scope

**Files written by the owner:** `skills/subagent-briefing/scripts/spawn_prompt_auditor.py`, `skills/subagent-briefing/scripts/handoff_envelope_validator.py`, `skills/subagent-briefing/SKILL.md`, `skills/subagent-briefing/assets/fixtures/envelope-broken.expected.json`, `skills/subagent-briefing/assets/fixtures/envelope-root/context/agent-lanes.md`, `tests/test_subagent_briefing.py`.
**Written by someone else:** none.
**Out of scope:** every other file, in particular `skills/subagent-briefing/scripts/spawn_brief_builder.py`, `skills/subagent-briefing/scripts/briefing_lib.py`, `skills/subagent-briefing/assets/briefing-config.hub.json`, `context/**`. Decision D-16 stands: SB13 reads literal commands only, never prose.

## 2. Content

Read the C10-04 and C10-05 rows of the HUB-SEC-010 verdict and the C9-07 row of the HUB-SEC-009 verdict first.

1. **C10-04 (SB13).** Detect these literal forms: `gh api --method=POST` (an `=` after `--method`);
   `gh api` with `-f`, `-F`, `--field`, `--raw-field` or `--input` (gh posts when fields are given);
   `gh pr checkout`; `git -C "dir with space" push` (quoted option values before the verb);
   `git subtree push` and `git subtree add`; `git lfs push`. One must-fire test case each; the
   read-only forms already tested stay exempt.
2. **C10-05 (SB15).** Compare the spec's Work item with the prompt's `Work item` table row (read the
   way the `Child` row is read), not with the first work-item id anywhere in the prompt. A test where
   a matching id appears earlier in the prompt but the Work item row names another item must fire SB15.
3. **C9-07(b) (ENV006).** When the envelope lists files and the lanes source cannot be read under
   `--root`, report ENV006 ("lane check impossible") instead of skipping it. So that the valid fixture
   keeps passing, give the fixture root a minimal `context/agent-lanes.md` (section `2. Write lanes`
   with a `### cs-tooling-engineer` lane granting `out/**`, and a `4. Skill ownership` table header),
   and update `envelope-broken.expected.json` to the new pinned counts. Tests cover the impossible
   check and a lane violation on the fixture root.
4. `SKILL.md`: the SB13 row and the envelope rules match the new behavior, and the "Whether a prose
   grant covers a path" note says the hub's lane now uses the glob `skills/**/*.py` (HUB-CTX-001).

No existing assertion weakened; the negative fixture still fires all fifteen finding ids. Python 3.8+
standard library only, ASCII output.

## 3. Acceptance

| # | Criterion (machine-checkable) | Check |
|---|---|---|
| A1 | The skill's tests pass | `py -m unittest tests.test_subagent_briefing` exits 0 |
| A2 | Nothing else regressed | `py -m unittest discover -s tests` exits 0 |
| A3 | The script contract holds | `py scripts/script_contract_linter.py skills/subagent-briefing/scripts tests/test_subagent_briefing.py --strict` exits 0 |
| A4 | Every new literal form fires SB13 and the negative fixture fires every id | the acceptance script audits each form and the fixture |
| A5 | An envelope listing files under a root without lanes gets ENV006; the pinned broken envelope matches | the acceptance script runs the validator both ways |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/hub-orchestration-backlog/checks/HUB-TLG-004.py
```

## 4. Rollback

`.rollback/hub-orchestration-backlog-pre-2026-10-16.tar.gz` holds the skill folder and the test file as
they were before the item; the new fixture lanes file is removed by deleting it.

## 5. Risks

| id | Risk | Severity (CRITICAL / HIGH / MEDIUM / LOW) | Owner |
|---|---|---|---|
| R1 | A new pattern fires on the quoted ground truth or on a read-only form (false positive) | MEDIUM | cs-tooling-engineer (existing exempt-form tests) |
| R2 | The pinned counts are re-pinned to hide a dead rule | HIGH | cs-agent-security-auditor (every rule id still present) |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-10-16 | Issued |
