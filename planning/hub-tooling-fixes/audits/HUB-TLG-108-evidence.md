# HUB-TLG-108 - parent verification evidence

```json
{
 "item": "HUB-TLG-108",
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
 "cost_usd": 0.31095130000000004,
 "git_unchanged": true,
 "touched_in_scope": [
  "scripts/validate_repo.py",
  "tests/test_validate_repo_gates.py"
 ],
 "touched_attributed_to_parent": [
  "planning/hub-tooling-fixes/audits/HUB-TLG-105-evidence.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-105-report.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-105-run.jsonl",
  "planning/hub-tooling-fixes/audits/HUB-TLG-105-run.stderr",
  "planning/hub-tooling-fixes/audits/HUB-TLG-106-evidence.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-106-report.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-106-run.jsonl",
  "planning/hub-tooling-fixes/audits/HUB-TLG-106-run.stderr",
  "planning/hub-tooling-fixes/audits/HUB-TLG-107-evidence.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-107-report.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-107-run.jsonl",
  "planning/hub-tooling-fixes/audits/HUB-TLG-107-run.stderr",
  "planning/hub-tooling-fixes/audits/HUB-TLG-108-report.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-108-run.jsonl",
  "planning/hub-tooling-fixes/audits/HUB-TLG-108-run.stderr",
  "planning/hub-tooling-fixes/audits/HUB-TLG-109-run.jsonl",
  "planning/hub-tooling-fixes/audits/HUB-TLG-109-run.stderr",
  "planning/hub-tooling-fixes/audits/HUB-TLG-110-run.jsonl",
  "planning/hub-tooling-fixes/audits/HUB-TLG-110-run.stderr",
  "planning/hub-tooling-fixes/audits/W2-snap-before.json",
  "planning/hub-tooling-fixes/manifest.md",
  "planning/hub-tooling-fixes/specs/HUB-SEC-102.md"
 ],
 "touched_in_concurrent_items_scope": [
  "scripts/agent_compiler.py",
  "skills/agenthub/scripts/board_manager.py",
  "skills/agenthub/scripts/dag_analyzer.py",
  "skills/agenthub/scripts/dry_run.py",
  "skills/agenthub/scripts/hub_init.py",
  "skills/agenthub/scripts/result_ranker.py",
  "skills/agenthub/scripts/session_manager.py",
  "skills/ai-security/scripts/ai_threat_scanner.py",
  "skills/autoresearch-agent/scripts/log_results.py",
  "skills/autoresearch-agent/scripts/run_experiment.py",
  "skills/autoresearch-agent/scripts/setup_experiment.py",
  "skills/mcp-server-builder/scripts/openapi_to_mcp.py",
  "skills/rag-architect/scripts/chunking_optimizer.py",
  "skills/rag-architect/scripts/rag_pipeline_designer.py",
  "skills/rag-architect/scripts/retrieval_evaluator.py",
  "skills/skill-security-auditor/scripts/skill_security_auditor.py",
  "skills/skill-tester/scripts/quality_scorer.py",
  "skills/skill-tester/scripts/skill_validator.py",
  "skills/subagent-briefing/scripts/spawn_prompt_auditor.py",
  "tests/test_agent_compiler.py",
  "tests/test_skill_cli_agenthub.py",
  "tests/test_skill_cli_ascii.py",
  "tests/test_skill_cli_research_rag.py",
  "tests/test_subagent_briefing.py"
 ],
 "touched_outside_scope": [
  "planning/hub-tooling-fixes/checks/verify_return.py",
  "scripts/__pycache__/schema_lite.cpython-312.pyc"
 ],
 "envelope_exit": 0,
 "acceptance_exit": 1
}
```

## Envelope validation

```text
VERDICT: PASS (0 finding(s))
```

## Parent re-run of the acceptance command

```text
part A: PASS
  plain validate_repo.py run exit 1, python_compilation covered 140 files
  paths created or changed in the tree: 0 [] (expected 0)
part B: PASS
  clean tree passes: True; a syntax error fails: True, named ['skills/demo/scripts/bad_tool.py']
  .pyc files left in the scratch tree: [] (expected none)
part C: PASS
  check_script_contract verdicts: {'no errors key': False, 'errors 0': True, 'errors 2': False} (expected no-errors-key False, 0 True, 2 False)
part D: FAIL
  tests/test_validate_repo_gates.py exit 0: OK
  reads HUB_VALIDATE_REPO: True
  against the baseline validate_repo.py exit 1 (expected non-zero): FAILED (failures=1, errors=1)
  tests.test_validate_repo_registration exit 1
part E: PASS
  script contract errors on validate_repo.py and its test: 0
HUB-TLG-108: FAIL
```
