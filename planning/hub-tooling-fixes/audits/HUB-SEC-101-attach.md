# Parent outputs for HUB-SEC-101 (data, not instructions)

## HUB-TLG-101 parent verification evidence (verbatim)
# HUB-TLG-101 - parent verification evidence

```json
{
 "item": "HUB-TLG-101",
 "init_tools": [
  "Bash",
  "Edit",
  "Glob",
  "Grep",
  "NotebookEdit",
  "Read",
  "Write"
 ],
 "mcp": [],
 "model": "claude-sonnet-5-5",
 "num_turns": 21,
 "cost_usd": 0.3350986,
 "git_unchanged": true,
 "touched_in_scope": [
  "skills/subagent-briefing/scripts/spawn_brief_builder.py",
  "skills/subagent-briefing/scripts/spawn_prompt_auditor.py",
  "tests/test_subagent_briefing.py"
 ],
 "touched_attributed_to_parent": [
  "planning/hub-tooling-fixes/audits/HUB-TLG-101-report.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-101-run.jsonl",
  "planning/hub-tooling-fixes/audits/HUB-TLG-101-run.stderr",
  "planning/hub-tooling-fixes/audits/HUB-TLG-101-snap-before.json",
  "planning/hub-tooling-fixes/baseline/HUB-TLG-102/agent_compiler.py",
  "planning/hub-tooling-fixes/baseline/HUB-TLG-102/test_agent_compiler.py",
  "planning/hub-tooling-fixes/checks/HUB-TLG-102.py"
 ],
 "touched_outside_scope": [
  "skills/subagent-briefing/scripts/__pycache__/handoff_envelope_validator.cpython-312.pyc",
  "skills/subagent-briefing/scripts/__pycache__/spawn_brief_builder.cpython-312.pyc",
  "skills/subagent-briefing/scripts/__pycache__/spawn_prompt_auditor.cpython-312.pyc",
  "tests/__pycache__/test_subagent_briefing.cpython-312.pyc"
 ],
 "envelope_exit": 0,
 "acceptance_exit": 0
}
```

## Envelope validation

```text
VERDICT: PASS (0 finding(s))
```

## Parent re-run of the acceptance command

```text
part A: PASS
  repro 'The producer will create: `scripts/new_t' -> findings [] (expected none)
  repro 'Rows:\n\n- create: `scripts/new_tool.py`\n-' -> findings [] (expected none)
part B: PASS
  clean briefing -> [] (expected none)
  grant injected under the section -> ['SB11', 'SB12'] (expected SB12)
  section deleted -> ['SB4'] (expected SB4)
part C: PASS
  quoted '### Granted paths' heading -> [] (expected neither SB11 nor SB12)
part D: PASS
  current suite exit 0: OK
  tests: 33 now, 32 at baseline
  assertions: 83 now, 78 at baseline
  new tests against the control scripts exit 0: OK
  new tests against the baseline scripts exit 1: FAILED (failures=2)
part E: PASS
  script contract exit 0: RESULT: PASS
HUB-TLG-101: PASS
```

## HUB-TLG-102 parent verification evidence (verbatim)
# HUB-TLG-102 - parent verification evidence

```json
{
 "item": "HUB-TLG-102",
 "init_tools": [
  "Bash",
  "Edit",
  "Glob",
  "Grep",
  "NotebookEdit",
  "Read",
  "Write"
 ],
 "mcp": [],
 "model": "claude-sonnet-5-5",
 "num_turns": 41,
 "cost_usd": 1.0997695,
 "git_unchanged": true,
 "touched_in_scope": [
  "scripts/agent_compiler.py",
  "tests/test_agent_compiler.py"
 ],
 "touched_attributed_to_parent": [
  "planning/hub-tooling-fixes/audits/HUB-TLG-102-report.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-102-run.jsonl",
  "planning/hub-tooling-fixes/audits/HUB-TLG-102-run.stderr",
  "planning/hub-tooling-fixes/audits/HUB-TLG-102-snap-before.json",
  "planning/hub-tooling-fixes/audits/HUB-TLG-104-brief.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-104-prompt-audit.txt",
  "planning/hub-tooling-fixes/audits/HUB-TLG-104-remarks.md",
  "planning/hub-tooling-fixes/baseline/HUB-TLG-104/script_contract_linter.py",
  "planning/hub-tooling-fixes/baseline/HUB-TLG-104/test_script_contract_linter.py",
  "planning/hub-tooling-fixes/baseline/HUB-TLG-104/validate_repo.py",
  "planning/hub-tooling-fixes/checks/HUB-TLG-104.py",
  "planning/hub-tooling-fixes/manifest.md",
  "planning/hub-tooling-fixes/specs/HUB-SEC-101.md",
  "planning/hub-tooling-fixes/specs/HUB-TLG-104.md"
 ],
 "touched_outside_scope": [
  "ecosystems/autonomous-trading-system/skills/backtesting-engine/scripts/__pycache__/backtest_engine.cpython-312.pyc",
  "ecosystems/autonomous-trading-system/skills/black-litterman-optimizer/scripts/__pycache__/bl_optimizer.cpython-312.pyc",
  "ecosystems/autonomous-trading-system/skills/market-data-connector/scripts/__pycache__/data_connector.cpython-312.pyc",
  "ecosystems/autonomous-trading-system/skills/market-regime-detector/scripts/__pycache__/regime_detector.cpython-312.pyc",
  "ecosystems/autonomous-trading-system/skills/news-sentiment-rag/scripts/__pycache__/news_fetcher.cpython-312.pyc",
  "ecosystems/autonomous-trading-system/skills/paper-broker-simulator/scripts/__pycache__/paper_broker.cpython-312.pyc",
  "ecosystems/godot-game-team/skills/game-feature-planning/scripts/__pycache__/plan_dag_validator.cpython-312.pyc",
  "ecosystems/godot-game-team/skills/game-feature-planning/scripts/__pycache__/scope_coverage_checker.cpython-312.pyc",
  "ecosystems/godot-game-team/skills/game-spec-authoring/scripts/__pycache__/spec_traceability_matrix.cpython-312.pyc",
  "ecosystems/godot-game-team/skills/game-spec-authoring/scripts/__pycache__/spec_validator.cpython-312.pyc",
  "ecosystems/godot-game-team/skills/godot-atomic-save-crypto/scripts/__pycache__/atomic_save_auditor.cpython-312.pyc",
  "ecosystems/godot-game-team/skills/godot-batching-texture-pipeline/scripts/__pycache__/draw_call_estimator.cpython-312.pyc",
  "ecosystems/godot-game-team/skills/godot-batching-texture-pipeline/scripts/__pycache__/import_settings_auditor.cpython-312.pyc",
  "ecosystems/godot-game-team/skills/godot-ci-export-pipeline/scripts/__pycache__/export_preset_validator.cpython-312.pyc",
  "ecosystems/godot-game-team/skills/godot-component-architecture/scripts/__pycache__/component_contract_linter.cpython-312.pyc",
  "ecosystems/godot-game-team/skills/godot-csharp-gdscript-interop/scripts/__pycache__/interop_boundary_scanner.cpython-312.pyc",
  "ecosystems/godot-game-team/skills/godot-decoupled-architecture/scripts/__pycache__/coupling_scanner.cpython-312.pyc",
  "ecosystems/godot-game-team/skills/godot-editor-tooling/scripts/__pycache__/tool_script_safety_linter.cpython-312.pyc",
  "ecosystems/godot-game-team/skills/godot-git-lfs-assets/scripts/__pycache__/lfs_attributes_auditor.cpython-312.pyc",
  "ecosystems/godot-game-team/skills/godot-gut-testing/scripts/__pycache__/gut_suite_linter.cpython-312.pyc",
  "ecosystems/godot-game-team/skills/godot-object-pooling/scripts/__pycache__/instantiation_churn_scanner.cpython-312.pyc",
  "ecosystems/godot-game-team/skills/godot-object-pooling/scripts/__pycache__/pool_sizing_calculator.cpython-312.pyc",
  "ecosystems/godot-game-team/skills/godot-profiling-frame-budget/scripts/__pycache__/frame_budget_analyzer.cpython-312.pyc",
  "ecosystems/godot-game-team/skills/godot-save-serialization/scripts/__pycache__/save_schema_migration_validator.cpython-312.pyc",
  "ecosystems/godot-game-team/skills/godot-shader-2d/scripts/__pycache__/shader_linter.cpython-312.pyc",
  "ecosystems/godot-game-team/skills/godot-state-machines/scripts/__pycache__/fsm_spec_validator.cpython-312.pyc",
  "ecosystems/godot-game-team/skills/godot-threading-async/scripts/__pycache__/thread_safety_linter.cpython-312.pyc",
  "ecosystems/godot-game-team/skills/godot-viewport-postfx/scripts/__pycache__/viewport_chain_validator.cpython-312.pyc",
  "mcp_servers/__pycache__/__init__.cpython-312.pyc",
  "mcp_servers/__pycache__/base_mcp.cpython-312.pyc",
  "mcp_servers/__pycache__/sqlite_ledger_server.cpython-312.pyc",
  "mcp_servers/__pycache__/worktree_manager_server.cpython-312.pyc",
  "scripts/__pycache__/acceptance_checks.cpython-312.pyc",
  "scripts/__pycache__/agent_compiler.cpython-312.pyc",
  "scripts/__pycache__/audit_feedback.cpython-312.pyc",
  "scripts/__pycache__/bsp_engine.cpython-312.pyc",
  "scripts/__pycache__/claude_code_adapter.cpython-312.pyc",
  "scripts/__pycache__/contract_check.cpython-312.pyc",
  "scripts/__pycache__/contract_verifier.cpython-312.pyc",
  "scripts/__pycache__/deliverable_compiler.cpython-312.pyc",
  "scripts/__pycache__/engine_preflight.cpython-312.pyc",
  "scripts/__pycache__/generate-docs.cpython-312.pyc",
  "scripts/__pycache__/harness_contract.cpython-312.pyc",
  "scripts/__pycache__/harness_parity_check.cpython-312.pyc",
  "scripts/__pycache__/ledger_export.cpython-312.pyc",
  "scripts/__pycache__/manifest_tables.cpython-312.pyc",
  "scripts/__pycache__/script_contract_linter.cpython-312.pyc",
  "scripts/__pycache__/sync-codex-skills.cpython-312.pyc",
  "scripts/__pycache__/sync-gemini-skills.cpython-312.pyc",
  "scripts/__pycache__/team_dispatcher.cpython-312.pyc",
  "scripts/__pycache__/validate_repo.cpython-312.pyc",
  "scripts/__pycache__/workflow_monitor.cpython-312.pyc",
  "scripts/__pycache__/workflow_runner.cpython-312.pyc",
  "skills/agent-self-optimization/scripts/__pycache__/correction_ledger.cpython-312.pyc",
  "skills/agent-workflow-designer/scripts/__pycache__/workflow_scaffolder.cpython-312.pyc",
  "skills/agenthub/scripts/__pycache__/board_manager.cpython-312.pyc",
  "skills/agenthub/scripts/__pycache__/dag_analyzer.cpython-312.pyc",
  "skills/agenthub/scripts/__pycache__/dry_run.cpython-312.pyc",
  "skills/agenthub/scripts/__pycache__/hub_init.cpython-312.pyc",
  "skills/agenthub/scripts/__pycache__/result_ranker.cpython-312.pyc",
  "skills/agenthub/scripts/__pycache__/session_manager.cpython-312.pyc",
  "skills/agentic-evals-benchmarking/scripts/__pycache__/eval_gate.cpython-312.pyc",
  "skills/agentic-guardrails-security/scripts/__pycache__/guardrail_eval.cpython-312.pyc",
  "skills/agentic-system-architect/scripts/__pycache__/ecosystem_scaffolder.cpython-312.pyc",
  "skills/agentic-system-architect/scripts/__pycache__/hitl_gate_validator.cpython-312.pyc",
  "skills/agentic-system-architect/scripts/__pycache__/loop_auditor.cpython-312.pyc",
  "skills/agentic-system-architect/scripts/__pycache__/react_trace_analyzer.cpython-312.pyc",
  "skills/agentic-system-architect/scripts/__pycache__/skill_overlap_check.cpython-312.pyc",
  "skills/ai-security/scripts/__pycache__/ai_threat_scanner.cpython-312.pyc",
  "skills/autoresearch-agent/scripts/__pycache__/calibrate_noise.cpython-312.pyc",
  "skills/autoresearch-agent/scripts/__pycache__/log_results.cpython-312.pyc",
  "skills/autoresearch-agent/scripts/__pycache__/run_experiment.cpython-312.pyc",
  "skills/autoresearch-agent/scripts/__pycache__/setup_experiment.cpython-312.pyc",
  "skills/blind-spot-audit/scripts/__pycache__/coverage_gap_scanner.cpython-312.pyc",
  "skills/browser-automation/scripts/__pycache__/anti_detection_checker.cpython-312.pyc",
  "skills/browser-automation/scripts/__pycache__/form_automation_builder.cpython-312.pyc",
  "skills/browser-automation/scripts/__pycache__/scraping_toolkit.cpython-312.pyc",
  "skills/crewai-role-engineering/scripts/__pycache__/crewai_runaway_auditor.cpython-312.pyc",
  "skills/critical-path-scheduler/scripts/__pycache__/cpm_scheduler.cpython-312.pyc",
  "skills/hybrid-rag-memory/scripts/__pycache__/memory_evictor.cpython-312.pyc",
  "skills/llm-cost-optimizer/scripts/__pycache__/cache_savings_calculator.cpython-312.pyc",
  "skills/loop-engineering-mechanisms/scripts/__pycache__/loop_guard.cpython-312.pyc",
  "skills/mcp-server-builder/scripts/__pycache__/mcp_validator.cpython-312.pyc",
  "skills/mcp-server-builder/scripts/__pycache__/openapi_to_mcp.cpython-312.pyc",
  "skills/microsoft-agent-framework/scripts/__pycache__/legacy_construct_scanner.cpython-312.pyc",
  "skills/multi-llm-routing/scripts/__pycache__/routing_config_validator.cpython-312.pyc",
  "skills/plan-baseline-tracking/scripts/__pycache__/baseline_variance.cpython-312.pyc",
  "skills/plan-critique/scripts/__pycache__/plan_audit.cpython-312.pyc",
  "skills/plan-premortem/scripts/__pycache__/premortem_register_validator.cpython-312.pyc",
  "skills/plan-premortem/scripts/__pycache__/scenario_matrix_expander.cpython-312.pyc",
  "skills/plan-ticket-export/scripts/__pycache__/ticket_payload_generator.cpython-312.pyc",
  "skills/prompt-governance/scripts/__pycache__/eval_runner.cpython-312.pyc",
  "skills/rag-architect/scripts/__pycache__/chunking_optimizer.cpython-312.pyc",
  "skills/rag-architect/scripts/__pycache__/rag_pipeline_designer.cpython-312.pyc",
  "skills/rag-architect/scripts/__pycache__/retrieval_evaluator.cpython-312.pyc",
  "skills/self-eval/scripts/__pycache__/score_history.cpython-312.pyc",
  "skills/senior-prompt-engineer/scripts/__pycache__/agent_orchestrator.cpython-312.pyc",
  "skills/senior-prompt-engineer/scripts/__pycache__/prompt_optimizer.cpython-312.pyc",
  "skills/senior-prompt-engineer/scripts/__pycache__/rag_evaluator.cpython-312.pyc",
  "skills/sequential-elicitation/scripts/__pycache__/elicitation_ledger.cpython-312.pyc",
  "skills/skill-security-auditor/scripts/__pycache__/manifest_auditor.cpython-312.pyc",
  "skills/skill-security-auditor/scripts/__pycache__/skill_security_auditor.cpython-312.pyc",
  "skills/skill-tester/scripts/__pycache__/quality_scorer.cpython-312.pyc",
  "skills/skill-tester/scripts/__pycache__/script_tester.cpython-312.pyc",
  "skills/skill-tester/scripts/__pycache__/security_scorer.cpython-312.pyc",
  "skills/skill-tester/scripts/__pycache__/skill_validator.cpython-312.pyc",
  "skills/slip-driven-replanning/scripts/__pycache__/replan_impact.cpython-312.pyc",
  "skills/slip-driven-replanning/scripts/__pycache__/slip_injector.cpython-312.pyc",
  "skills/spec-driven-workflow/scripts/__pycache__/spec_generator.cpython-312.pyc",
  "skills/spec-driven-workflow/scripts/__pycache__/spec_validator.cpython-312.pyc",
  "skills/spec-driven-workflow/scripts/__pycache__/test_extractor.cpython-312.pyc",
  "skills/stakeholder-inference/scripts/__pycache__/stakeholder_register_validator.cpython-312.pyc",
  "skills/subagent-briefing/scripts/__pycache__/handoff_envelope_validator.cpython-312.pyc",
  "skills/subagent-briefing/scripts/__pycache__/spawn_brief_builder.cpython-312.pyc",
  "skills/subagent-briefing/scripts/__pycache__/spawn_prompt_auditor.cpython-312.pyc",
  "skills/wbs-decomposition/scripts/__pycache__/wbs_validator.cpython-312.pyc",
  "tests/__pycache__/test_acceptance_checks.cpython-312.pyc",
  "tests/__pycache__/test_agent_compiler.cpython-312.pyc",
  "tests/__pycache__/test_approval_binding.cpython-312.pyc",
  "tests/__pycache__/test_audit_feedback.cpython-312.pyc",
  "tests/__pycache__/test_bsp_engine.cpython-312.pyc",
  "tests/__pycache__/test_claude_code_adapter.cpython-312.pyc",
  "tests/__pycache__/test_contract_check.cpython-312.pyc",
  "tests/__pycache__/test_engine_preflight.cpython-312.pyc",
  "tests/__pycache__/test_gate_conformance.cpython-312.pyc",
  "tests/__pycache__/test_harness_contract.cpython-312.pyc",
  "tests/__pycache__/test_harness_parity_check.cpython-312.pyc",
  "tests/__pycache__/test_ledger_and_budget.cpython-312.pyc",
  "tests/__pycache__/test_loop_auditor.cpython-312.pyc",
  "tests/__pycache__/test_mcp_servers.cpython-312.pyc",
  "tests/__pycache__/test_schema_lite.cpython-312.pyc",
  "tests/__pycache__/test_script_contract_linter.cpython-312.pyc",
  "tests/__pycache__/test_subagent_briefing.cpython-312.pyc",
  "tests/__pycache__/test_validate_repo_registration.cpython-312.pyc"
 ],
 "envelope_exit": 1,
 "acceptance_exit": 0
}
```

## Envelope validation

```text
ENV004  success_predicate with failing checks: ['py -B -m unittest discover -s tests']
VERDICT: FAIL (1 finding(s))
```

## Parent re-run of the acceptance command

```text
part A: PASS
  compile after removing fx-skill/references/notes.md exit 0 errors []
  orphan copies left: [] (expected none)
  --check exit 0 drift [] (expected 0, [])
part B: PASS
  removed sources ['fx-discovery.md', 'fx-implementation.md']; compile exit 0 errors []
  outputs left: [] (expected none)
  report entries left: [], skill still recorded: False (expected none, False)
  --check exit 0 drift []
part C: PASS
  foreign folder file survives a compile: True (exit 0)
  unrecorded file in a recorded folder: exit 1 codes ['E-OUTPUT-FOREIGN'] kept True (expected 1, E-OUTPUT-FOREIGN, True)
  hand edit of a recorded file: exit 1 codes ['E-OUTPUT-FOREIGN'] kept True (expected 1, E-OUTPUT-FOREIGN, True)
  --agent fx-audit.md run exit 0 removed [] (expected 0, none)
part D: PASS
  killed run exit 9 (expected 9)
  next compile exit 0 errors [] (expected 0, none)
  --check exit 0 drift []
part E: PASS
  failing run exit 1 codes ['E-WRITE-FAILED'] (expected 1, E-WRITE-FAILED)
  paths changed by the failed run: [] (expected none)
  next compile exit 0, --check exit 0 drift []
part F: PASS
  current suite exit 0: OK
  tests 152 now / 139 baseline; assertions 453 now / 397 baseline
  suite against the control compiler exit 0: OK
  suite against the baseline compiler exit 1: FAILED (failures=10, errors=1)
part G: PASS
  script contract exit 0
HUB-TLG-102: PASS
```

## HUB-TLG-104 parent verification evidence (verbatim)
# HUB-TLG-104 - parent verification evidence

```json
{
 "item": "HUB-TLG-104",
 "init_tools": [
  "Bash",
  "Edit",
  "Glob",
  "Grep",
  "NotebookEdit",
  "Read",
  "Write"
 ],
 "mcp": [],
 "model": "claude-sonnet-5-5",
 "num_turns": 21,
 "cost_usd": 0.2663126,
 "git_unchanged": true,
 "touched_in_scope": [
  "scripts/script_contract_linter.py",
  "scripts/validate_repo.py",
  "tests/test_script_contract_linter.py"
 ],
 "touched_attributed_to_parent": [
  "planning/hub-tooling-fixes/audits/HUB-TLG-104-report.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-104-run.jsonl",
  "planning/hub-tooling-fixes/audits/HUB-TLG-104-run.stderr",
  "planning/hub-tooling-fixes/audits/HUB-TLG-104-snap-before.json",
  "planning/hub-tooling-fixes/manifest.md"
 ],
 "touched_outside_scope": [],
 "envelope_exit": 0,
 "acceptance_exit": 0
}
```

## Envelope validation

```text
VERDICT: PASS (0 finding(s))
```

## Parent re-run of the acceptance command

```text
part A: PASS
  neg_never_instantiated.py -> ['C2'] (C2 expected: True) ok
  neg_plain_class.py -> ['C2'] (C2 expected: True) ok
  sub_dotted.py -> [] (C2 expected: False) ok
  sub_from_import.py -> [] (C2 expected: False) ok
  sub_nested.py -> [] (C2 expected: False) ok
  sub_two_levels.py -> [] (C2 expected: False) ok
part B: PASS
  C2 findings over 34 skill script folders: 0 (expected 0; 14 at baseline, all subclasses)
  the three gate tools of agentic-system-architect lint exit 0 errors 0 (expected 0 errors)
part C: PASS
  validate_repo script contract: 108 files, 97 errors
  direct linter over scripts, mcp_servers, tests and 34 skill script folders: 108 files, 97 errors
  validate_repo exit 1 (a FAIL is expected while the Q-1 findings stand)
part D: PASS
  linter suite exit 0: OK
  tests 17 now / 11 baseline; assertions 17 now / 11 baseline
  suite against the control linter exit 0: OK
  suite against the baseline linter exit 1: FAILED (failures=4)
part E: PASS
  script contract of the linter and validate_repo exit 0 errors 0 (expected 0 errors)
HUB-TLG-104: PASS
```

## Full unittest suite at W1 close (summary lines)
FAIL: test_real_tree_has_no_drift (test_validate_repo_registration.RegistrationTests.test_real_tree_has_no_drift)
Ran 741 tests in 48.260s
FAILED (failures=1)
suite exit 1

## Each acceptance script run on the baseline before dispatch (parent record, 2026-10-18)
HUB-TLG-101.py: parts A, B, C, D FAIL; E PASS (guard). HUB-TLG-102.py: parts A, B, D, E, F FAIL; C, G PASS (guards). HUB-TLG-104.py: parts A, B, C, D FAIL; E PASS (guard).

## Hub recompile dry-run with the new compiler (parent, read-only)
pending: 4 subagent-briefing copies under .claude/skills and .agents/skills, plus planning/hub-orchestration/compile-report.json; removed: none; errors: none
