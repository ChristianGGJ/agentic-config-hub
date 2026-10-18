# Handoff (H5) - hub-tooling-fixes, 2026-10-18

The full record (decisions D-1 to D-3, deviations DV-1 to DV-9, every ledger row with its evidence) is in
`manifest.md`. This report closes the engagement once the owner decides the two items of section 8.

## 1. Summary

Four hub tool defects found by godot-harness-native, plus everything the wider gate then exposed, are fixed:

- the briefing builder writes an explicit empty grant list, and the auditor reads grants only from it, while it
  still scans the parent's free text outside phase 4 (HUB-TLG-101, HUB-TLG-109 r1-r2);
- the agent compiler removes the outputs it no longer produces, recovers a killed run through a hash journal,
  names failed restores, and refuses links and junctions at any depth, with or without `os.path.isjunction`
  (HUB-TLG-102, HUB-TLG-110 r1-r2) - the defect that deleted a file outside the repository is closed;
- the contract linter accepts ArgumentParser subclasses, expands globs and refuses a missing target; `validate_repo.py`
  lints every skill's scripts, leaves no file behind and fails closed (HUB-TLG-104, -108, -111);
- the 97 real script-contract errors in 6 skills are fixed, each with a regression test (HUB-TLG-105..107);
- `CLAUDE.md` gate 3 cites the skill scripts (HUB-ARC-101); the hub registration was recompiled three times,
  each after a read dry-run with 0 removals (HUB-ARC-102).

## 2. Gate status

| Gate | Owner's words | Record |
|---|---|---|
| 1 | "ok procede" | D-1 |
| 2 | "ok procede con la recomendacion. recompila y haz los comits" | D-2 (commits executed: section 7) |
| 3 | "ok procede" | D-3 |

## 3. Manifest diff

Every approved row delivered. Deviations DV-1 to DV-9 are disclosed in `manifest.md` (caches left by test
subprocesses, three vacuous check parts found before dispatch, three ENV004 envelopes caused by my remarks, one
child over its turn cap by one, one acceptance part that could not hold mid-wave).

## 4. Verification results

| Check | Result | Evidence |
|---|---|---|
| Every acceptance script (101, 102, 104-111), re-run after cycle 2 | all exit 0 | `audits/C2-regression-*.txt` |
| Full suite | 802 tests OK | `audits/C2-full-suite.txt` |
| `validate_repo.py`, plain run | exit 0, every section PASS; script contract 112 files, 0 errors, 57 warnings (159 before) | `audits/C2-validate.json` |
| Registration | `--check` exit 0 after the third recompile | `audits/HUB-ARC-102-r3-check.txt` |
| Audits | HUB-SEC-101 PASS_WITH_RISKS; HUB-SEC-102 FAIL (SEC102-01 HIGH, confirmed by fixture); HUB-SEC-103 PASS_WITH_RISKS (SEC102-01 closed; SEC103-01 MEDIUM) | `audits/HUB-SEC-10*-report.md` |

## 5. Shared Iteration Ledger

`manifest.md` sections 9, 15, 16, 19, 20.

## 6. Budget

About 770 of 900 calls (251 main-thread calls since gate 1 plus 519 child turns); 15 of 16 dispatches.

## 7. Commits already executed (gate 2 order)

`unknow`: 26c7148, 18ec816, d2f73ad. Hub: af344a0, 684e6f6, 8fe271b, 8215b78, b7f51ff. Nothing pushed.

## 8. Items awaiting the owner

1. **Accept HUB-SEC-103 PASS_WITH_RISKS** with SEC103-01 (MEDIUM: a verb list stays incomplete - "Change",
   "Rewrite", "Apply the patch to ...") as a residual, and SEC103-02 to -09 (LOW) as backlog. Recommendation:
   accept. Chasing paraphrases did not converge in hub-orchestration W3 (closed by D-16 there); "Writes
   permitted NO" and the parent's own derivation of touched files are the enforcement, the scan is a hint.
2. **The commits below**, each on its own order.
3. A product-plane item (godot-harness-native or its successor) copies the fixed `subagent-briefing` scripts and
   gate tools into the game ecosystem, keeping its text and default configuration.

## 9. Proposed atomic commits for the hub (NOT executed - await a per-action human order)

Explicit paths only; other engagements' uncommitted files stay out.

```bash
# 1. the 97 script-contract errors (HUB-TLG-105..107, SEC102-10)
git add -- skills/agenthub/scripts/board_manager.py skills/agenthub/scripts/dag_analyzer.py skills/agenthub/scripts/dry_run.py skills/agenthub/scripts/hub_init.py skills/agenthub/scripts/result_ranker.py skills/agenthub/scripts/session_manager.py skills/autoresearch-agent/scripts/log_results.py skills/autoresearch-agent/scripts/run_experiment.py skills/autoresearch-agent/scripts/setup_experiment.py skills/rag-architect/scripts/chunking_optimizer.py skills/rag-architect/scripts/rag_pipeline_designer.py skills/rag-architect/scripts/retrieval_evaluator.py skills/skill-security-auditor/scripts/skill_security_auditor.py skills/ai-security/scripts/ai_threat_scanner.py skills/skill-tester/scripts/quality_scorer.py skills/skill-tester/scripts/skill_validator.py skills/mcp-server-builder/scripts/openapi_to_mcp.py tests/test_skill_cli_agenthub.py tests/test_skill_cli_research_rag.py tests/test_skill_cli_ascii.py
git commit -m "fix(skills): bring six skills' scripts to the script contract"

# 2. validate_repo (HUB-TLG-108, -111)
git add -- scripts/validate_repo.py tests/test_validate_repo_gates.py
git commit -m "fix(scripts): make validate_repo leave no file behind and fail closed"

# 3. linter (HUB-TLG-111)
git add -- scripts/script_contract_linter.py tests/test_script_contract_linter.py
git commit -m "fix(scripts): expand globs and refuse missing targets in the contract linter"

# 4. briefing auditor (HUB-TLG-109)
git add -- skills/subagent-briefing/scripts/spawn_prompt_auditor.py tests/test_subagent_briefing.py
git commit -m "fix(skills): scan the parent's free text outside phase 4 in the briefing auditor"

# 5. compiler (HUB-TLG-110)
git add -- scripts/agent_compiler.py tests/test_agent_compiler.py
git commit -m "fix(scripts): refuse links at any depth and name failed restores in the agent compiler"

# 6. registration (HUB-ARC-102): the 24 changed copies under .claude/skills and .agents/skills, and the report
git add -- .claude/skills .agents/skills planning/hub-orchestration/compile-report.json
git commit -m "chore(agents): recompile the hub registration"

# 7. CLAUDE.md (HUB-ARC-101)
git add -- CLAUDE.md
git commit -m "docs: lint every skill's scripts in the gate 3 command"

# 8. the engagement record: manifest, handoff, specs, checks, baselines, prompt audits, reports, evidence
#    (raw run transcripts, .stderr and snapshot files stay out, as in 8215b78)
git add -- <the explicit list, generated and shown before the order>
git commit -m "docs(planning): record hub-tooling-fixes gate 2 and cycle 2"
```

Each commit ends with the attribution line `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
