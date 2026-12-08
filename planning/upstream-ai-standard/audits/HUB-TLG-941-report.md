## Output Contract — `HUB-TLG-941` (Phase 4 Escalation)

### 1. Summary
Stopped before writing any files under `escalation_trigger` (`context/spawn-contract.md` section 6: missing source files, conflicting requirements, and needed destination paths outside `Granted paths`). In `planning/upstream-ai-standard/specs/HUB-TLG-941.md` and section 3 of this briefing, 5 of the 7 listed schema filenames and the profile source path do not exist in `standards/upstream-agentic-standard/`, while the actual schema files in `standards/upstream-agentic-standard/conformance/schemas/` are outside `Granted paths` (`S4`, `S9`). No files were written or modified.

**Detailed findings requiring spec + grant amendment:**
1. **Schema filenames mismatch (`conformance/schemas/` vs. spec & `Granted paths`):**
   - Spec & `Granted paths` name: `aidor-report.schema.json`, `api-event-contracts.schema.json`, `business-model.schema.json`, `design-package.schema.json`, `domain-model.schema.json`, `fsm-spec.schema.json`, `ui-screen-contract.schema.json`.
   - Actual files in `standards/upstream-agentic-standard/conformance/schemas/`:
     - `aidor-report.schema.json` (matches)
     - `design-package.schema.json` (matches)
     - `contracts-ui.schema.json` (not in `Granted paths`)
     - `domain-data-model.schema.json` (not in `Granted paths`)
     - `profile.schema.json` (not in `Granted paths`)
     - `spike-record.schema.json` (not in `Granted paths`)
     - `state-machine.schema.json` (not in `Granted paths`)
   - `api-event-contracts.schema.json`, `business-model.schema.json`, `domain-model.schema.json`, `fsm-spec.schema.json`, and `ui-screen-contract.schema.json` do not exist anywhere in `standards/upstream-agentic-standard/`.
2. **Profile path & filename contradiction:**
   - Spec requests copying `standards/upstream-agentic-standard/profiles/enterprise-erp.profile.json` (does not exist) to `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json` while stating `(keep filenames verbatim, LF endings)`.
   - The actual source file is `standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json`.
   - Downstream files `ecosystems/_local/consede-erp/agentic/context/predev-charter.md` (line 52) and `ecosystems/_local/consede-erp/agentic/skills/pre-dev-shaping/SKILL.md` (line 143) already reference `agentic/tools/predev-schemas/enterprise-erp.profile.json`. Please confirm explicitly in the amended spec whether `standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json` should be copied/renamed to `agentic/tools/predev-schemas/enterprise-erp.profile.json` (replacing the `"keep filenames verbatim"` phrasing for the profile).
3. **Additional preflight observations (for clean single-pass resolution):**
   - `ecosystems/_local/consede-erp/agentic/harness/settings.json` currently has 4 allow entries absent from `ecosystems/_local/consede-erp/.claude/settings.json` (`Bash(py agentic/tools/next_id.py *)`, `Bash(py agentic/tools/proc_check.py *)`, `Bash(py agentic/tools/work_time.py *)`, `Bash(date -Iseconds)`). Byte-identical copy will propagate these 4 rules plus the 3 new Pre-Dev allow rules to `.claude/settings.json`.
   - `scripts/schema_lite.py`, `scripts/design_package_validator.py`, `scripts/design_package_compiler.py`, and `scripts/predev_bench.py` all pass `script_contract_linter.py --strict` with 0 errors and contain zero `../../` or `ecosystems/_local` strings; LF endings are clean on all source files and settings files.
   - Ephemeral dry-run of `spawn_brief_builder.py` + `spawn_prompt_auditor.py --strict` with `briefing-config.erp.json` for `business-analyst-agent` in Phase 1 and Phase 4 (`docs/design/reconciliations/module-anchor.json`) passed (`exit 0`, 0 findings). Note that `ecosystems/_local/consede-erp/docs/design/` does not exist yet on disk, so `test_predev_pack.py` should test Phase 4 using a temp spec / fixture path without assuming `docs/design/` exists.

### 2. Files written
None (read-only preflight; halted on `escalation_trigger`).

### 3. Checks run
- `py scripts/script_contract_linter.py scripts/schema_lite.py scripts/design_package_validator.py scripts/design_package_compiler.py scripts/predev_bench.py --strict` -> exit `0` (expected `0`; 4 files PASS, 0 errors, 0 warnings)
- `py -m unittest agentic.tools.tests.test_context_budget_check agentic.tools.tests.test_subagent_briefing` (in `ecosystems/_local/consede-erp`) -> exit `0` (expected `0`; Ran 200 tests, OK)

### 4. Acceptance
- **A1:** `FAIL` — Blocked before write by `escalation_trigger`: 5 schema filenames in the spec and `Granted paths` do not exist under `standards/upstream-agentic-standard/conformance/schemas/`, the actual 5 schema files (`contracts-ui.schema.json`, `domain-data-model.schema.json`, `profile.schema.json`, `spike-record.schema.json`, `state-machine.schema.json`) are outside `Granted paths`, and `standards/upstream-agentic-standard/profiles/enterprise-erp.profile.json` does not exist (actual source: `conformance/profiles/enterprise-erp.json`).
- **A2:** `FAIL` — Blocked by A1; `test_predev_pack.py` was not authored and the full 3-module `unittest` acceptance command could not be run cleanly against delivered artifacts. (Existing `test_context_budget_check` and `test_subagent_briefing` passed 200 tests, exit `0`.)
- **A3:** `FAIL` — Blocked by A1; target files under `ecosystems/_local/consede-erp/agentic/tools/` were not created. (Hub source scripts passed `script_contract_linter.py --strict` with 0 errors, and zero `../../` or `ecosystems/_local` strings exist in the Hub source scripts or the 4 checked `consede-erp` Pre-Dev markdown files.)

### 5. Deviations
None (`[]`). No files outside or inside the grant were written.

### 6. Open risks
- **Risk 1 (`HIGH`, owner: `cs-agentic-system-architect`):** `HUB-TLG-941.md` and its spawn grant specify non-existent schema filenames (`api-event-contracts.schema.json`, `business-model.schema.json`, `domain-model.schema.json`, `fsm-spec.schema.json`, `ui-screen-contract.schema.json`) and non-existent profile path (`standards/upstream-agentic-standard/profiles/enterprise-erp.profile.json`) instead of the actual files under `standards/upstream-agentic-standard/conformance/`.
- **Risk 2 (`LOW`, owner: `cs-agentic-system-architect`):** Syncing `agentic/harness/settings.json` byte-identically to `.claude/settings.json` will also add 4 pre-existing allow entries (`next_id.py`, `proc_check.py`, `work_time.py`, `date -Iseconds`) currently missing from `.claude/settings.json`.

### 7. Awaiting a human order
None (`[]`) — awaiting spec/manifest correction and updated Phase 4 grant from `cs-agentic-system-architect` (and Gate G1 amendment if required).

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-941", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "escalation_trigger", "files_written": [], "checks_run": [{"command": "py scripts/script_contract_linter.py scripts/schema_lite.py scripts/design_package_validator.py scripts/design_package_compiler.py scripts/predev_bench.py --strict", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -m unittest agentic.tools.tests.test_context_budget_check agentic.tools.tests.test_subagent_briefing", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "FAIL", "reason": "Blocked by escalation_trigger: 5 schema filenames and profile source path in spec/grant do not exist in standards/upstream-agentic-standard/conformance/, and actual schema files are outside Granted paths."}, {"row": "A2", "result": "FAIL", "reason": "Blocked by A1 schema/grant mismatch; test_predev_pack.py not written (baseline test_context_budget_check and test_subagent_briefing passed 200 tests)."}, {"row": "A3", "result": "FAIL", "reason": "Blocked by A1 schema/grant mismatch; target tools not written (Hub source scripts passed script_contract_linter.py --strict with 0 errors)."}], "deviations": [], "open_risks": [{"risk": "HUB-TLG-941 spec and Granted paths list 5 non-existent schema filenames and a non-existent profile path instead of the actual files in standards/upstream-agentic-standard/conformance/ (including filename rename vs verbatim rule for enterprise-erp.json -> enterprise-erp.profile.json).", "severity": "HIGH", "owner": "cs-agentic-system-architect"}, {"risk": "Making .claude/settings.json byte-identical to agentic/harness/settings.json will also sync 4 pre-existing allow entries (next_id.py, proc_check.py, work_time.py, date -Iseconds) currently absent from .claude/settings.json.", "severity": "LOW", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}
```
