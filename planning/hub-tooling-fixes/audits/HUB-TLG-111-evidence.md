# HUB-TLG-111 - parent verification evidence

```json
{
 "item": "HUB-TLG-111",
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
 "num_turns": 28,
 "cost_usd": 0.3948917999999999,
 "git_unchanged": true,
 "touched_in_scope": [
  "scripts/script_contract_linter.py",
  "scripts/validate_repo.py",
  "skills/rag-architect/scripts/retrieval_evaluator.py",
  "tests/test_script_contract_linter.py",
  "tests/test_validate_repo_gates.py"
 ],
 "touched_attributed_to_parent": [
  "planning/hub-tooling-fixes/audits/C2-snap-before.json",
  "planning/hub-tooling-fixes/audits/HUB-TLG-109-evidence.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-109-report.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-109-run.jsonl",
  "planning/hub-tooling-fixes/audits/HUB-TLG-110-evidence.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-110-report.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-110-run.jsonl",
  "planning/hub-tooling-fixes/audits/HUB-TLG-111-report.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-111-run.jsonl",
  "planning/hub-tooling-fixes/audits/HUB-TLG-111-run.stderr",
  "planning/hub-tooling-fixes/manifest.md"
 ],
 "touched_in_concurrent_items_scope": [
  "scripts/agent_compiler.py",
  "skills/subagent-briefing/scripts/spawn_prompt_auditor.py",
  "tests/test_agent_compiler.py",
  "tests/test_subagent_briefing.py"
 ],
 "touched_outside_scope": [
  "mcp_servers/__pycache__/base_mcp.cpython-312.pyc",
  "scripts/__pycache__/acceptance_checks.cpython-312.pyc",
  "scripts/__pycache__/audit_feedback.cpython-312.pyc",
  "scripts/__pycache__/contract_verifier.cpython-312.pyc",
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
  verdicts {'linter missing': False, 'linter exit 1, errors 0': False, '0 files checked': False, 'clean run (control)': True}
  expected {'linter missing': False, 'linter exit 1, errors 0': False, '0 files checked': False, 'clean run (control)': True}
part B: PASS
  RecursionError file: passed=False, named=['skills/demo/scripts/deep_tool.py'] (expected False, the one file)
  docstring still says '(py_compile)': False (expected False)
part C: PASS
  missing target: exit 2 (expected 2)
  literal 'skills/*/scripts/': exit 0, files_checked 64 (expected exit 2, or the skill scripts linted)
part D: PASS
  '[WARN] ... Good' strings left: [] (expected none)
  tests/test_skill_cli_research_rag.py exit 0: OK
  script contract errors on retrieval_evaluator.py: 0
part E: FAIL
  test_validate_repo_gates: exit 0, against the cycle-1 validate_repo exit 1 (expected non-zero), tests 11 now / 6
  test_script_contract_linter: control exit 0, against the cycle-1 linter exit 1 (expected non-zero), tests 20 now / 17
  tests.test_validate_repo_registration exit 1
part F: PASS
  script contract errors on the three scripts: 0
  cycle-1 copies: part A fails True, part B crashes True, missing target not refused True (all expected True)
HUB-TLG-111: FAIL
```
