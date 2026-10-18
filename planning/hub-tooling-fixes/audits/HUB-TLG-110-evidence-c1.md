# HUB-TLG-110 - parent verification evidence

```json
{
 "item": "HUB-TLG-110",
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
 "cost_usd": 0.38069269999999994,
 "git_unchanged": true,
 "touched_in_scope": [
  "scripts/agent_compiler.py",
  "tests/test_agent_compiler.py"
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
  "planning/hub-tooling-fixes/audits/HUB-TLG-108-evidence.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-108-report.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-108-run.jsonl",
  "planning/hub-tooling-fixes/audits/HUB-TLG-108-run.stderr",
  "planning/hub-tooling-fixes/audits/HUB-TLG-109-evidence.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-109-report.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-109-run.jsonl",
  "planning/hub-tooling-fixes/audits/HUB-TLG-109-run.stderr",
  "planning/hub-tooling-fixes/audits/HUB-TLG-110-report.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-110-run.jsonl",
  "planning/hub-tooling-fixes/audits/HUB-TLG-110-run.stderr",
  "planning/hub-tooling-fixes/audits/W2-snap-before.json",
  "planning/hub-tooling-fixes/manifest.md",
  "planning/hub-tooling-fixes/specs/HUB-SEC-102.md"
 ],
 "touched_in_concurrent_items_scope": [
  "scripts/validate_repo.py",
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
  "tests/test_skill_cli_agenthub.py",
  "tests/test_skill_cli_ascii.py",
  "tests/test_skill_cli_research_rag.py",
  "tests/test_subagent_briefing.py",
  "tests/test_validate_repo_gates.py"
 ],
 "touched_outside_scope": [
  "planning/hub-tooling-fixes/checks/verify_return.py",
  "scripts/__pycache__/schema_lite.cpython-312.pyc"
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
  run exit 1, E-WRITE-FAILED present True
  restore of .claude/skills/fx-skill/SKILL.md failed; message names it: True; message still claims a full rollback: False
  message: write failed (injected write failure); the rollback is incomplete, 1 file(s) could not be restored: .claude/skills/fx-skill/SKILL.md
part B: PASS
  compile with .claude/skills/fx-skill as a junction: exit 1 codes ['E-OUTPUT-FOREIGN'] (expected 1, E-OUTPUT-FOREIGN)
  files behind the junction unchanged: True (the orphan references/notes.md must not be removed through it); junction still in place: True
part C: PASS
  baseline part A passes: False (expected False): restore of .claude/skills/fx-skill/SKILL.md failed; message names it: False; message still claims a full rollback: True
  baseline part B passes: False (expected False): compile with .claude/skills/fx-skill as a junction: exit 0 codes [] (expected 1, E-OUTPUT-FOREIGN)
part D: PASS
  compiler suite exit 0: OK
  tests 158 now / 152 baseline; assertions 477 now / 453 baseline
  HUB-TLG-102 acceptance exit 0
part E: PASS
  script contract (--strict) exit 0
HUB-TLG-110: PASS
```
