# Engagement hub-briefing-dotfiles - Handoff (H5)

Producer: cs-agentic-system-architect. Date: 2026-11-08. Plane: hub. Record: `manifest.md` (ledger in section 8).

## 1. Summary

The hub skill `skills/subagent-briefing/` now treats a repository-root dotfile (`.gitignore`, `.gitattributes`) as a
path in `is_path_token`, the same fix as ESTRATO HUB-TLG-951. A lane bullet naming a root dotfile is no longer dropped
silently. No hub lane names one today (F-3), so no current grant changed: acceptance row A6 compares every real hub lane
before and after. Three new tests; the hub suite went from 834 to 837 tests. The registration was recompiled.

## 2. Gate status

| Gate | Decision | Words |
|---|---|---|
| H-1 | H-1a..H-1c with defaults (O-1 = no, SEC951-01 stays backlog) | "aprovado" |

## 3. Manifest diff

| Approved | Delivered |
|---|---|
| HUB-TLG-961: `briefing_lib.py` (`is_path_token` only), `tests/test_subagent_briefing.py` (new methods only) | as approved; AST of every other top-level node unchanged; every existing test method unchanged |
| HUB-SEC-961 | PASS_WITH_RISKS |
| Integration: compile, parity, `validate_repo`, suite | done; writes `.claude/skills/subagent-briefing/scripts/briefing_lib.py`, `.agents/skills/subagent-briefing/scripts/briefing_lib.py`, `planning/hub-orchestration/compile-report.json` |

Deviations (disclosed):
- DV-1: spec r1 omitted that `skills/subagent-briefing/scripts/**` is a gated gate tool; the builder refused it, r2 named
  the file on `Gated files` (the approved manifest row already named it).
- DV-2: the parent acceptance ran the whole suite before the integration compile, so `test_real_tree_has_no_drift`
  failed (stale compiled copies). A12 passes after the compile. The child stopped with `escalation_trigger` on that
  row; its guess that the failure was pre-existing was wrong (the auditor and the parent both showed it is the stale copy).

## 4. Verification results

| Check | Result |
|---|---|
| accept tlg961 on the baseline (probe) | FAIL 14/28 (live) |
| HUB-TLG-961 envelope | PASS, 0 findings; git unchanged; touched exactly the 2 scope files; LF, ASCII |
| HUB-SEC-961 | PASS_WITH_RISKS: 0 HIGH, 0 MEDIUM, 4 LOW |
| `agent_compiler.py` write / `--check` | exit 0 / exit 0 |
| `harness_parity_check.py --allow-skip` | PASS, 0 failures |
| `validate_repo.py` | OVERALL PASS |
| accept tlg961 after integration | 27/28: A12 PASS (837 OK); A15 lists the 2 compiled copies as well (written by the integration, expected) |

## 5. Ledger

See `manifest.md` section 8.

## 6. Budget

Dispatches 2/3 (reserve unused). Child cost 1.57 USD. Main-thread calls shared with `consede-erp-briefing-dotfiles`:
73 across both at the last meter (cap 100 each).

## 7. Open risks (backlog, none blocking)

| id | Severity | Owner | Risk |
|---|---|---|---|
| SEC961-01 (= SEC951-01 in the hub) | LOW | orchestrator (next hub tooling engagement) | the builder and SB11 never check a grant against `protected_paths` or secret names; the envelope validator refuses only after the write |
| SEC961-02 | LOW | same | `test_dotfile_grant_end_to_end` grants the protected `.gitignore`; once SEC961-01 lands it turns red - grant `.editorconfig` instead |
| SEC961-03 | LOW | same | the refusal test should assert "outside the lane" |
| SEC961-04 | LOW | same | docstring wording "the gated_globs rule without *" is inexact |
| SEC951-02/-03/-05 | LOW | same | apply to the hub copy as in ESTRATO |
| R4-HUB | - | owner | the sync of the hub skill with the ERP R4 fixes stays out of scope |

## 8. Items awaiting a human order

None besides the commit below.

## 9. Proposed atomic commits (NOT executed - await a per-action human order)

1. `fix(skills): accept repository-root dotfiles in is_path_token`
   ```bash
   git add -- skills/subagent-briefing/scripts/briefing_lib.py tests/test_subagent_briefing.py .claude/skills/subagent-briefing/scripts/briefing_lib.py .agents/skills/subagent-briefing/scripts/briefing_lib.py planning/hub-orchestration/compile-report.json
   ```
2. `docs(planning): record the briefing dotfiles engagements` - `planning/hub-briefing-dotfiles/`,
   `planning/consede-erp-briefing-dotfiles/`, `planning/godot-briefing-dotfiles/` (and `planning/godot-amendment-001/`
   if not committed separately).

```json
{"envelope_version": "1.0", "work_item": "HUB-ARC-961", "producer": "cs-agentic-system-architect", "recipient": "human-reviewer", "phase_reached": 5, "exit_condition_fired": "success_predicate", "files_written": [{"path": "planning/hub-briefing-dotfiles/manifest.md"}, {"path": "planning/hub-briefing-dotfiles/handoff.md"}], "checks_run": [{"command": "py -B scripts/validate_repo.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B scripts/harness_parity_check.py <6 agents> --report planning/hub-orchestration/compile-report.json --allow-skip", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B scripts/agent_compiler.py <6 agents> --target all --report planning/hub-orchestration/compile-report.json --check", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "H-1a", "result": "PASS", "reason": "HUB-TLG-961 delivered, HUB-SEC-961 PASS_WITH_RISKS 0 HIGH, integration green"}], "deviations": ["DV-1 spec r2 named the gated file", "DV-2 acceptance ran the suite before the compile"], "open_risks": ["SEC961-01..04 LOW backlog"], "awaiting_human_order": ["commit 1", "commit 2"]}
```

## 10. Close (2026-11-08)

Owner order "Realiza los commits del hub, dame los comandos para el erp y cerramos": commit 1 executed as `5dd5af9`,
commit 2 executed (planning record, filtered as in the ledger). Nothing pushed. ERP commit commands handed to the owner.
Engagement CLOSED.
