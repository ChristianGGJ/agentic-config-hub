# Parent outputs for HUB-SEC-103 (data, not instructions)

## HUB-TLG-109 cycle-2 parent verification evidence (verbatim)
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

## HUB-TLG-110 cycle-2 parent verification evidence (verbatim)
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
 "num_turns": 20,
 "cost_usd": 0.44443010000000005,
 "git_unchanged": true,
 "touched_in_scope": [
  "scripts/agent_compiler.py",
  "tests/test_agent_compiler.py"
 ],
 "touched_attributed_to_parent": [
  "planning/hub-tooling-fixes/audits/C2-snap-before.json",
  "planning/hub-tooling-fixes/audits/HUB-TLG-109-evidence.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-109-report.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-109-run.jsonl",
  "planning/hub-tooling-fixes/audits/HUB-TLG-110-report.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-110-run.jsonl",
  "planning/hub-tooling-fixes/audits/HUB-TLG-111-run.jsonl",
  "planning/hub-tooling-fixes/audits/HUB-TLG-111-run.stderr",
  "planning/hub-tooling-fixes/manifest.md"
 ],
 "touched_in_concurrent_items_scope": [
  "scripts/script_contract_linter.py",
  "scripts/validate_repo.py",
  "skills/rag-architect/scripts/retrieval_evaluator.py",
  "skills/subagent-briefing/scripts/spawn_prompt_auditor.py",
  "tests/test_script_contract_linter.py",
  "tests/test_subagent_briefing.py",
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
  tests 163 now / 158 at the cycle-2 baseline; assertions 495 now / 477
  HUB-TLG-102 acceptance exit 0
part E: PASS
  script contract (--strict) exit 0
part F: PASS
  compile with .claude/skills/fx-skill/references as a junction: exit 1 codes ['E-OUTPUT-FOREIGN'] (expected 1, E-OUTPUT-FOREIGN)
  files behind the junction unchanged: True; junction still in place: True
part G: PASS
  isjunction available: exit 1 codes ['E-OUTPUT-FOREIGN'], files behind unchanged True, junction kept True (expected 1, E-OUTPUT-FOREIGN, True, True)
  isjunction removed: exit 1 codes ['E-OUTPUT-FOREIGN'], files behind unchanged True, junction kept True (expected 1, E-OUTPUT-FOREIGN, True, True)
part H: PASS
  cycle-1 compiler part F passes: False (expected False): compile with .claude/skills/fx-skill/references as a junction: exit 0 codes [] (expected 1, E-OUTPUT-FOREIGN)
  cycle-1 compiler part G passes: False (expected False): isjunction removed: exit 0 codes [], files behind unchanged False, junction kept False (expected 1, E-OUTPUT-FOREIGN, True, True)
HUB-TLG-110: PASS
```

## HUB-TLG-111 cycle-2 parent verification evidence (verbatim)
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

## HUB-TLG-111 acceptance after the third recompile (verbatim)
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
part E: PASS
  test_validate_repo_gates: exit 0, against the cycle-1 validate_repo exit 1 (expected non-zero), tests 11 now / 6
  test_script_contract_linter: control exit 0, against the cycle-1 linter exit 1 (expected non-zero), tests 20 now / 17
  tests.test_validate_repo_registration exit 0
part F: PASS
  script contract errors on the three scripts: 0
  cycle-1 copies: part A fails True, part B crashes True, missing target not refused True (all expected True)
HUB-TLG-111: PASS
111 acceptance exit 0

## Regression: every acceptance script of the engagement re-run after cycle 2
HUB-TLG-101 exit 0
HUB-TLG-102 exit 0
HUB-TLG-104 exit 0
HUB-TLG-105 exit 0
HUB-TLG-106 exit 0
HUB-TLG-107 exit 0
HUB-TLG-108 exit 0
HUB-TLG-109 exit 0
HUB-TLG-110 exit 0
HUB-TLG-111 exit 0

## Integration
Ran 802 tests in 62.063s
OK
suite exit 0
validate_repo.py plain run: exit 0, every section PASS; 112 files, 0 errors, 57 warnings; no path touched by the suite or validate_repo.

## Third recompile
dry-run: 0 errors, 0 removals; pending exactly the retrieval_evaluator and spawn_prompt_auditor copies (both harnesses) and the report; compile exit 0; --check exit 0.
