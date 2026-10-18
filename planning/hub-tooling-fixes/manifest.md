# Manifest: hub tool defects found by godot-harness-native (hub plane)

## 0. Metadata

| Field | Value |
|---|---|
| Engagement | `hub-tooling-fixes` (hub plane; B2: separate from the product engagement that found the defects) |
| Orchestrator | `cs-agentic-system-architect` (sole writer of this manifest and its ledger) |
| Origin | `planning/godot-harness-native/manifest.md`, Q-9 and decision D-24 |
| Gate 1 | APPROVED 2026-10-18, owner: "ok procede" (Q-1 yes, Q-2 budget 5 dispatches / about 300 calls) |
| State | Phase 4 in progress; session tool calls at approval: 1555 (the engagement meters its own calls from there) |

## 1. Objective and exit condition

Fix four defects of hub tools that the godot-harness-native engagement worked around, so the next product
engagement does not need the workarounds, and so a gate covers what it claims to cover.

`success_predicate`: every item below PASS or PASS_WITH_RISKS accepted; `python -m unittest discover -s tests`
green; `python scripts/validate_repo.py` PASS; each defect reproduced by a test that fails before the fix
and passes after it.

## 2. The defects (Phase 1 facts)

| id | Tool | Defect | Evidence in the product engagement |
|---|---|---|---|
| T1 | `skills/subagent-briefing/scripts/spawn_brief_builder.py` (with `spawn_prompt_auditor.py`) | Outside phase 4 the builder writes "Granted paths: none" as plain text (line 219), so the auditor falls back to reading every line of the brief for a write verb next to a backticked path; a read-only brief that quotes a writing spec, or a ground-truth line that wraps "write" next to a path, fails `--strict` (SB11/SB12) | DV-13, SEC2-03 |
| T2 | `scripts/agent_compiler.py` | A compile does not remove files it no longer produces: after a source file is deleted, its copies stay in `.claude/skills/` and `.agents/skills/`, and `--check` reports them as `extra` drift (line 1410) | DV-26 (twice) |
| T3 | `scripts/agent_compiler.py` | One run wrote part of a registration, ended "produced no output and the run wrote nothing" and left the report unchanged, so later runs read its own files as hand edits; a later transient write error rolled back correctly (DV-27), so the trigger of DV-21 is not reconstructed | DV-21 |
| T4 | `scripts/script_contract_linter.py` and `scripts/validate_repo.py` | C2 is detected only for calls named `...ArgumentParser` (line 365), so a parser that subclasses `argparse.ArgumentParser` reads as "no argparse"; `validate_repo.py` lints `scripts/`, `mcp_servers/` and `tests/` only, never `skills/*/scripts/`, which is why the hub's own gate tools never showed it | DV-23 |

## 3. Work items (proposed)

| id | Owner | Scope | Acceptance |
|---|---|---|---|
| HUB-TLG-101 | cs-tooling-engineer | `skills/subagent-briefing/scripts/spawn_brief_builder.py`, `spawn_prompt_auditor.py` (gated: gate tools), `tests/test_subagent_briefing.py` | a read-only brief carries a `### Granted paths` section listing none, and the auditor reads grants only from it; a phase-5 brief on a spec with `create:` rows passes `--strict`; the existing tests stay green |
| HUB-TLG-102 | cs-tooling-engineer | `scripts/agent_compiler.py` (gated), `tests/test_agent_compiler.py` | a compile removes, from an output folder its report records as its own, every file it no longer produces, and nothing else; a test deletes a source file and finds 0 drift after one compile |
| HUB-TLG-103 | cs-tooling-engineer | `scripts/agent_compiler.py`, `tests/test_agent_compiler.py` | a test that makes a write fail mid-run proves either a full rollback or a report that matches the files on disk (no state where the compiler reads its own output as a hand edit) |
| HUB-TLG-104 | cs-tooling-engineer | `scripts/script_contract_linter.py` (gated), `tests/test_script_contract_linter.py`; Q-1 for `scripts/validate_repo.py` | an `argparse.ArgumentParser` subclass instantiated in `main` satisfies C2; a test proves it; the three hub gate tools lint clean |
| HUB-SEC-101 | cs-agent-security-auditor | read-only verdict on all four items | PASS or PASS_WITH_RISKS |

Out of scope: the product copies. After this engagement, a product-plane item in godot-harness-native
(or its successor) copies the fixed `subagent-briefing` scripts and gate tools into the ecosystem, keeping
the game-repository text and the godot default configuration.

## 4. Questions for the gate

- **Q-1.** Extend `validate_repo.py` to lint `skills/*/scripts/` too ("a gate only covers what it looks at").
  It may surface existing violations in other hub skills, which would become items of their own. Proposal:
  yes, as part of HUB-TLG-104, with the first run's findings listed before any fix.
- **Q-2.** Budget: 5 dispatches, about 300 tool calls; warn at 80%.

## 5. Rollback

Each item touches files tracked in git; rollback is the owner's `git restore` of the listed paths before a
commit. No commit by any agent.

## 6. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | T3's trigger is not reconstructed; a test may not reproduce it | MEDIUM | cs-tooling-engineer (report what was and was not reproduced) |
| R2 | Q-1 surfaces many findings in hub skills | MEDIUM | cs-agentic-system-architect (lists them, the owner gates) |
| R3 | The gate tools change what every role is judged by | MEDIUM | cs-agent-security-auditor |

## 7. Decisions

| id | Decision |
|---|---|
| D-1 | 2026-10-18, owner: "ok procede" on this manifest: gate 1 approved; Q-1 yes (validate_repo lints `skills/*/scripts/`, first-run findings listed before any fix); Q-2 budget 5 dispatches / about 300 calls. HUB-TLG-102 and HUB-TLG-103 touch the same file, so they run as one item, HUB-TLG-102 (one writer per file). |

## 8. Q-1 first-run findings (listed before any fix)

Run 2026-10-18: `py scripts/script_contract_linter.py skills/*/scripts/ --strict --json` - 64 files, exit 1,
111 errors, 159 warnings (C7). Raw output kept in the session scratchpad; the counts below are from it.
`validate_repo.py` fails only on errors (it does not pass `--strict-warnings`), so the 159 C7 warnings do not
block the gate.

| Class | Count | Files | Reading |
|---|---|---|---|
| C2 "no argparse" | 14 | 14 files in 12 skills, every one a `class ...(argparse.ArgumentParser)` (checked line by line) | false positive, defect T4; HUB-TLG-104 removes all 14 |
| C4 non-ASCII reaching output | 82 | 12 files: agenthub x6, ai-security x1, autoresearch-agent x2, rag-architect x1, skill-security-auditor x1 (35), skill-tester x1 | real: box-drawing and em dash in printed text |
| C3 no `--json` | 12 | agenthub x6, autoresearch-agent x3, rag-architect x3 | real |
| C1 non-stdlib import | 3 | `yaml` in mcp-server-builder `openapi_to_mcp.py` (inside a try for YAML input), skill-tester `quality_scorer.py` and `skill_validator.py` (try/except ImportError with a stdlib stub) | guarded optional imports; the repo's mechanism for a reasoned exception is a declared `SCRIPT_CONTRACT_EXEMPT` in the file |
| C7 warnings | 159 | 8 skills | not gating |

Consequence: once HUB-TLG-104 extends the gate, `validate_repo.py` FAILS on 97 real errors in 6 skills
until they are fixed. That red is the truth the gate was not showing. Fixing them is new work (Q-3, gate 2).

## 9. Shared Iteration Ledger (sole writer: the orchestrator)

| Item | Owner | State | Cycles | Evidence |
|---|---|---|---|---|
| HUB-TLG-101 | cs-tooling-engineer | returned, parent-verified (acceptance PASS 5/5, envelope PASS, git unchanged, 21 turns); HUB-SEC-101 ruled | 1/3 | `audits/HUB-TLG-101-evidence.md`; check proven FAIL on the baseline first |
| HUB-TLG-102 | cs-tooling-engineer | returned, parent-verified (acceptance PASS 7/7, git unchanged, 41 turns of 70); envelope ENV004 accepted with reason (DV-3); HUB-SEC-101 ruled | 1/3 | `audits/HUB-TLG-102-evidence.md`; check proven FAIL on the baseline: parts A, B, D, E, F; C, G guards |
| HUB-TLG-104 | cs-tooling-engineer | returned, parent-verified (acceptance PASS 5/5, envelope PASS, git unchanged, nothing outside scope, 21 turns of 45); `validate_repo.py` now lints 108 files and reports the 97 predicted errors; HUB-SEC-101 ruled | 1/3 | check proven FAIL on the baseline: parts A-D |
| HUB-SEC-101 | cs-agent-security-auditor | returned: verdict PASS_WITH_RISKS (101 PASS_WITH_RISKS on SEC101-01 MEDIUM; 102 PASS; 104 PASS), 45 turns, read-only (snapshot unchanged, nothing outside scope); envelope ENV004 (DV-6) | 1/1 | `audits/HUB-SEC-101-report.md`, `audits/HUB-SEC-101-evidence.md` |

## 10. Deviations

| id | Deviation | Disposition |
|---|---|---|
| DV-1 | HUB-TLG-101's child left 4 new git-ignored `__pycache__/*.pyc` files (its test runs; my remarks did not ask for `-B`) | Removed by literal path after verifying they did not exist in the before-snapshot; remarks of later items require `py -B` |
| DV-2 | My first drafts of the checks had three vacuous parts (101 part C quoted a heading that closed the quoted section; 101 part D retargeted without the skill's assets; 104 part B read a non-strict linter exit code) | Each found by running the check on the baseline before dispatch and fixed before the brief was built; 102 part G dropped the hub `--check` (that is the orchestrator's integration step, and it drifts while items are open) |
| DV-3 | HUB-TLG-102's envelope fails ENV004: it declares `success_predicate` and lists `py -B -m unittest discover -s tests` with exit 1 | Accepted with reason, not bounced: the check is outside the item's acceptance, the child listed its real exit code and explained it, and the one failing test is `test_real_tree_has_no_drift`, the registration drift of HUB-TLG-101 recorded in section 11 before the dispatch. No audit cycle consumed; HUB-SEC-101 sees this row |
| DV-4 | 134 new git-ignored `__pycache__/*.pyc` files across `scripts/`, `skills/`, `tests/`, `mcp_servers/` and `ecosystems/` appeared during HUB-TLG-102's run; the child never ran `validate_repo.py`, the parent did (the HUB-TLG-104 check, part C) | Mine. Removed by a script that deletes only listed `.pyc` paths absent from the before-snapshot; the HUB-TLG-104 check now sets `PYTHONPYCACHEPREFIX` to a temp folder, and a probe proved it touches nothing in the tree |
| DV-5 | HUB-TLG-104's child wrote its report in Spanish (the brief and the repository are English) | Kept verbatim as evidence; the envelope fields are English and valid. Later remarks state the report language |
| DV-6 | HUB-SEC-101's envelope fails ENV004: it declares `success_predicate` and lists, under checks_run, two parent outputs whose results are failures (the HUB-TLG-102 envelope ENV004 and the full suite) | Caused by my remarks, which told the auditor to list the parent outputs under checks_run without warning that two of them carry failing results - the lesson of hub-orchestration-backlog repeated. Not overridden by me: with DV-3 it goes to the owner at gate 2 (SEC101-09). Remarks to an auditor will state which attached outputs fail |

## 11. Facts found during W1

- R1 (T3 trigger) is resolved: a run killed right after its first write reproduces DV-21 exactly (the next compile exits 1 with E-OUTPUT-FOREIGN on the compiler's own file).
- `validate_repo.py` exits 1 while items are open: the hub registration drifts because HUB-TLG-101 changed `skills/subagent-briefing/scripts/` (`tests/test_validate_repo_registration.py` `test_real_tree_has_no_drift` fails for the same reason). The orchestrator recompiles at integration, after HUB-TLG-102, with `--dry-run` first (spec HUB-TLG-102 R2).
- Without `--strict`, `script_contract_linter.py` exits 0 even with errors; `validate_repo.py` reads the JSON error count, so the gate is not affected.
- `validate_repo.py` writes `.pyc` files across the whole tree on every run: its python_compilation check calls `py -m py_compile`, which ignores `-B` and `PYTHONDONTWRITEBYTECODE`. A gate that leaves files behind; proposed for gate 2 (HUB-TLG-108).
- `CLAUDE.md` Quality Gates item 3 cites the linter over `scripts/ mcp_servers/ tests/` only; after HUB-TLG-104 it is stale. CLAUDE.md is gated and no row of this manifest names it: proposed for gate 2.

## 12. Gate 2 proposal (Q-3): the 97 real Q-1 findings

Proposed new rows, same owner and method as W1 (spec, check proven FAIL first, generated brief, verify, audit):

| id | Owner | Scope | Acceptance |
|---|---|---|---|
| HUB-TLG-105 | cs-tooling-engineer | `skills/agenthub/scripts/*.py` (6 files: C3 + C4) | 0 errors on the folder; each tool's `--json` prints parseable JSON; output otherwise unchanged except the ASCII replacements |
| HUB-TLG-106 | cs-tooling-engineer | `skills/autoresearch-agent/scripts/*.py`, `skills/rag-architect/scripts/*.py` (6 files: C3 + C4) | same |
| HUB-TLG-107 | cs-tooling-engineer | `skills/skill-security-auditor/scripts/skill_security_auditor.py`, `skills/ai-security/scripts/ai_threat_scanner.py`, `skills/skill-tester/scripts/*.py`, `skills/mcp-server-builder/scripts/openapi_to_mcp.py` (C4 + C1) | 0 errors; C1 resolved by a declared `SCRIPT_CONTRACT_EXEMPT` with a stated reason where the import is optional with a stdlib path (the repo's mechanism), never by a linter special case |
| HUB-TLG-108 | cs-tooling-engineer | `scripts/validate_repo.py` (gated) | a run leaves no new file in the tree (snapshot before and after equal) and a syntax error still FAILS; linter JSON without an `errors` key FAILS the gate (SEC101-11) |
| HUB-ARC-101 | cs-agentic-system-architect | `CLAUDE.md` (gated) Quality Gates item 3 | the cited linter command names the four target groups `validate_repo.py` lints |
| HUB-ARC-102 | cs-agentic-system-architect | the hub registration: `.claude/skills/**`, `.agents/**` (generated, only by `scripts/agent_compiler.py`) and `planning/hub-orchestration/compile-report.json`, compiled with `--agent` for every `agents/cs-*.md` and `--report planning/hub-orchestration/compile-report.json` | `--dry-run` read first (2026-10-18: exactly the 4 changed `subagent-briefing` copies and the report, 0 removals, 0 errors); after the compile `--check` exits 0 and `test_real_tree_has_no_drift` passes. Missing from gate 1 (lesson of hub-orchestration-backlog: every change to a registered skill needs a recompile row); runs once after HUB-SEC-101 and again after gate-2 items if they touch registered skills |
| HUB-TLG-109 | cs-tooling-engineer | `skills/subagent-briefing/scripts/spawn_prompt_auditor.py` (gated), `tests/test_subagent_briefing.py` | SEC101-01, -02, -04, -05 each reproduced by a test that fails first |
| HUB-TLG-110 | cs-tooling-engineer | `scripts/agent_compiler.py`, `tests/test_agent_compiler.py` | SEC101-07, -08 each reproduced by a test that fails first |
| HUB-SEC-102 | cs-agent-security-auditor | verdict on 105-107 and ARC-101 | PASS or PASS_WITH_RISKS |

C7 warnings (159) stay out of scope: they do not gate. Budget raise: +7 dispatches (12 in all) and +420 calls (about 720 in all).
After gate 2 closes, `validate_repo.py` is PASS with the wider coverage, which the success predicate of section 1 requires.

## 13. HUB-SEC-101 findings and their disposition

| id | Sev | Item | Disposition |
|---|---|---|---|
| SEC101-01 | MEDIUM | 101 | CONFIRMED by the parent with the right comparison (baseline builder + baseline auditor vs current pair; my first try mixed the current builder with the baseline auditor and proved nothing): a write-verb path in `--remarks` or `--task` of a phase-1 briefing fired SB11+SB12 before and audits clean now. Proposed HUB-TLG-109 (gate 2): outside phase 4 also scan the remarks section and the task line, with the negation list |
| SEC101-02 | LOW | 101 | HUB-TLG-109: anchor the "generated" row to the section-1 table |
| SEC101-03 | LOW | 101 check | CLOSED by the parent: `QUOTED_GRANT` carries a write-verb line; check re-run PASS on the current files |
| SEC101-04 | LOW | 101 tests | HUB-TLG-109: a mutation that exercises the older SB4 branch |
| SEC101-05 | LOW | 101 | HUB-TLG-109: `*` and numbered list items count as grants |
| SEC101-06 | LOW | 102 check | CLOSED by the parent: the wrapper ignores the `.pending` journal and `.tmp` files; part E also injects a failure on the second removal and asserts the injection point is reached. Parts D and E re-run: PASS on the current compiler, FAIL on the baseline for the defect (part D: E-OUTPUT-FOREIGN after the kill), not for a crash of the wrapper |
| SEC101-07 | LOW | 102 | HUB-TLG-110 (gate 2): name failed restores in the E-WRITE-FAILED message |
| SEC101-08 | LOW | 102 | HUB-TLG-110: refuse a recorded folder or output that is a link or junction |
| SEC101-09 | LOW | process | To the owner at gate 2: decide DV-3 and DV-6 (both ENV004) |
| SEC101-10 | LOW | 104 | no fix required (no broader than the pre-existing dotted rule); backlog |
| SEC101-11 | LOW | 104 check | CLOSED by the parent: part C asserts that errors fail the gate (passed False, exit 1) and that the passed flag follows errors only; re-run PASS. The fail-open on a missing `errors` key in `validate_repo.py` joins HUB-TLG-108 |

Budget at this stop (metered 2026-10-18): 124 main-thread calls since gate 1 plus 128 child turns = 252 of about 300 (84%, past the 80% warning); 4 of 5 dispatches.

## 14. Gate 2 decision

| id | Decision |
|---|---|
| D-2 | 2026-10-18, owner: "ok procede con la recomendacion. recompila y haz los comits". Gate 2 approved as proposed in section 12: HUB-TLG-105..110, HUB-ARC-101, HUB-ARC-102, HUB-SEC-102; DV-3 and DV-6 accepted (SEC101-09 closed by this decision); budget 12 dispatches / about 720 calls. Recompile (HUB-ARC-102) ordered now. Commit order: the three proposed commits of `unknow` (godot-harness-native handoff section 9) and hub commits of verified, audited work, each listed with explicit paths; it is not standing consent for later commits |
