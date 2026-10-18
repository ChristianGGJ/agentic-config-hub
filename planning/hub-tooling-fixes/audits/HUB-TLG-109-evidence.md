# HUB-TLG-109 - parent verification evidence

```json
{
 "item": "HUB-TLG-109",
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
 "num_turns": 23,
 "cost_usd": 0.44939930000000006,
 "git_unchanged": true,
 "touched_in_scope": [
  "skills/subagent-briefing/scripts/spawn_prompt_auditor.py",
  "tests/test_subagent_briefing.py"
 ],
 "touched_attributed_to_parent": [
  "planning/hub-tooling-fixes/audits/C2-snap-before.json",
  "planning/hub-tooling-fixes/audits/HUB-TLG-109-report.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-109-run.jsonl",
  "planning/hub-tooling-fixes/audits/HUB-TLG-110-run.jsonl",
  "planning/hub-tooling-fixes/audits/HUB-TLG-111-run.jsonl",
  "planning/hub-tooling-fixes/audits/HUB-TLG-111-run.stderr",
  "planning/hub-tooling-fixes/manifest.md"
 ],
 "touched_in_concurrent_items_scope": [
  "scripts/agent_compiler.py",
  "scripts/script_contract_linter.py",
  "scripts/validate_repo.py",
  "skills/rag-architect/scripts/retrieval_evaluator.py",
  "tests/test_agent_compiler.py",
  "tests/test_script_contract_linter.py",
  "tests/test_validate_repo_gates.py"
 ],
 "touched_outside_scope": [
  "mcp_servers/__pycache__/base_mcp.cpython-312.pyc",
  "scripts/__pycache__/acceptance_checks.cpython-312.pyc",
  "scripts/__pycache__/audit_feedback.cpython-312.pyc",
  "scripts/__pycache__/contract_verifier.cpython-312.pyc",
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
  prose grant in --remarks -> ['SB12'] (expected SB12)
  prose grant in --task -> ['SB12'] (expected SB12)
  inflected verb in --remarks -> ['SB12'] (expected SB12)
  verb off the list in --remarks -> ['SB12'] (expected SB12)
  negation elsewhere in the sentence in --remarks -> ['SB12'] (expected SB12)
  level-2 heading typed in the remarks in --remarks -> ['SB12'] (expected SB12)
part B: PASS
  HUB-SEC-101 (cs-agent-security-auditor) -> PASS
  HUB-SEC-102 (cs-agent-security-auditor) -> PASS
  HUB-TLG-101 (cs-tooling-engineer) -> PASS
  HUB-TLG-102 (cs-tooling-engineer) -> PASS
  HUB-TLG-104 (cs-tooling-engineer) -> PASS
  HUB-TLG-105 (cs-tooling-engineer) -> PASS
  HUB-TLG-106 (cs-tooling-engineer) -> PASS
  HUB-TLG-107 (cs-tooling-engineer) -> PASS
  HUB-TLG-108 (cs-tooling-engineer) -> PASS
  HUB-TLG-109 (cs-tooling-engineer) -> PASS
  HUB-TLG-110 (cs-tooling-engineer) -> PASS
  HUB-TLG-111 (cs-tooling-engineer) -> PASS
  HUB-TLG-101 acceptance (T1 stays fixed) exit 0
part C: PASS
  hand prompt with a stray 'Briefing status' row and a prose grant -> ['SB1', 'SB10', 'SB11', 'SB12', 'SB14', 'SB15', 'SB2', 'SB5', 'SB6', 'SB7', 'SB8', 'SB9'] (expected SB12: it is still read as a hand prompt)
  generated briefing -> [] (expected none)
part D: PASS
  '* `scripts/model_map.json`' under the section -> ['SB11', 'SB12'] (expected SB12)
  '1. `scripts/model_map.json`' under the section -> ['SB11', 'SB12'] (expected SB12)
  '- `scripts/model_map.json`' under the section -> ['SB11', 'SB12'] (expected SB12)
  '+ `scripts/model_map.json`' under the section -> ['SB11', 'SB12'] (expected SB12)
  '1) `scripts/model_map.json`' under the section -> ['SB11', 'SB12'] (expected SB12)
part E: PASS
  suite exit 0: OK
  tests 39 now / 37 baseline; assertions 99 now / 95 baseline
  new suite against the control auditor exit 0: OK
  new suite against the baseline auditor exit 1: FAILED (failures=2)
part F: PASS
  script contract (--strict) on the skill's scripts exit 0
HUB-TLG-109: PASS
```
