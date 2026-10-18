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

## 15. W2 (gate 2) - state

| Item | Owner | State | Cycles | Evidence |
|---|---|---|---|---|
| HUB-ARC-102 | cs-agentic-system-architect | DONE 2026-10-18: dry-run (4 subagent-briefing copies + report, 0 removals) then compile; `--check` exit 0; full suite 741 OK; validate_repo registration PASS (it fails only on the 97 Q-1 errors) | - | `audits/HUB-ARC-102-*` |
| commits | owner's order D-2 | `unknow`: 26c7148, 18ec816, d2f73ad (the three of godot-harness-native handoff section 9, pre-checked: index empty, 472 paths all inside the three sets, deployed tree equal to the workspace). Hub: af344a0 (101 + recompile), 684e6f6 (102), 8fe271b (104), 8215b78 (this engagement's W1 record), b7f51ff (godot-harness-native record + `ecosystems/README.md`). Raw transcripts, `.stderr`, snapshots, ecosystem baselines and the godot specs' auxiliary scope files stay untracked; other engagements' uncommitted files untouched. Nothing pushed | - | `git log` |
| HUB-ARC-101 | cs-agentic-system-architect | DONE: `CLAUDE.md` Quality Gates item 3 cites `scripts/ mcp_servers/ tests/ skills/*/scripts/` (one line, ASCII, baseline copy kept) | - | `git diff CLAUDE.md` |
| HUB-TLG-105..110 | cs-tooling-engineer | dispatched in parallel 2026-10-18 (6 of max 10; disjoint scopes; one W2 snapshot; prompt audit PASS with both auditors each; brief 106 first failed SB13 on the literal words of a version-control command in my spec, reworded) | 1/3 each | each check proven FAIL on the baseline first: 105-107 parts A-D; 108 A-E; 109 A, C, D, E (B, F guards); 110 A, B, D (C, E guards) |
| HUB-SEC-102 | cs-agent-security-auditor | pending | 0/1 | - |

Facts: SEC101-08 raised to HIGH by the parent - the current compiler, given a junction in place of a recorded
skill folder, deleted an orphan file OUTSIDE the root through the junction and removed the junction
(`os.path.islink` is False for a junction on Python 3.12; `os.path.isjunction` is True; `os.walk` enters it).
The W2 checks that snapshot the tree ignore the other W2 scopes (`checks/w2_scope.py`); `verify_return.py`
gained `--concurrent` to attribute a sibling's scope files to that sibling.

## 16. W2 - returns, recompile and integration

| Item | Turns (cap) | Envelope | Acceptance (parent re-run) | Notes |
|---|---|---|---|---|
| HUB-TLG-105 | 50 (65) | PASS | PASS | |
| HUB-TLG-106 | 66 (65) | PASS | PASS | one turn over the cap (DV-7) |
| HUB-TLG-107 | 25 (65) | PASS | PASS | |
| HUB-TLG-108 | 21 (45) | PASS | FAIL on part D before the recompile, PASS after it (`audits/HUB-TLG-108-acceptance-after-recompile.txt`) | the child escalated honestly: part D needs the registration suite green, which my spec could not get mid-wave (DV-8). It also closed a second cache source (the compiler child process importing `schema_lite`) inside its grant |
| HUB-TLG-109 | 22 (55) | PASS | PASS | |
| HUB-TLG-110 | 21 (55) | PASS | PASS | |

Every verification also flagged `checks/verify_return.py` (my patch during the loop: a sibling's report and evidence files are attributed to the sibling) and `scripts/__pycache__/schema_lite.cpython-312.pyc` (absent from the W2 snapshot; created by a plain validate_repo run before HUB-TLG-108's fix; removed). git unchanged for every child.

HUB-ARC-102 second run: dry-run 0 errors, 0 removals, exactly the W2 files of the 7 registered skills (both harnesses) and the report; compile exit 0; `--check` exit 0.

Integration at W2 close: full suite 787 tests OK; `validate_repo.py` plain run exit 0 with every section PASS (script contract 112 files, 0 errors, 57 warnings, down from 159); a snapshot around the suite and validate_repo shows no path touched. The success predicate of section 1 holds pending HUB-SEC-102.

| id | Deviation | Disposition |
|---|---|---|
| DV-7 | HUB-TLG-106's child used 66 turns against 65 (fourth overrun of this kind across engagements; headless `claude -p` has no turn-cap flag) | Recorded; counted against the budget |
| DV-8 | HUB-TLG-108's acceptance part D (registration suite green) could not hold while siblings changed registered skills: a defect of my spec for a parallel wave | Re-run after the recompile: PASS; no cycle consumed |

## 17. HUB-SEC-102 verdict and the cycle-2 proposal (Q-4)

The auditor's run completed in the previous session (result event present: success, 59 turns, USD 3.16);
only the background notice was lost when that session ended. Not relaunched: the run exists, the brief is
unchanged since its prompt audit, and the tree is unchanged since the auditor's snapshot except my files.
Parent verification: git unchanged, nothing outside scope, read-only tools only.

**Verdict FAIL.** Per item: 105 PASS, 106 PASS, 107 PASS, 108 PASS_WITH_RISKS (SEC102-06), 109 PASS_WITH_RISKS
(SEC102-03), 110 FAIL (SEC102-01 HIGH), ARC-101 PASS_WITH_RISKS (SEC102-09), ARC-102 PASS.

SEC102-01 CONFIRMED by the parent with a real fixture (2026-10-18): `.claude/skills/fx-skill/references` made a
junction to a folder outside the root; after the source file was removed, one compile exited 0 with no error,
deleted `notes.md` OUTSIDE the root through the junction, and removed the junction.

| id | Deviation | Disposition |
|---|---|---|
| DV-9 | HUB-SEC-102's envelope fails ENV004 ("success_predicate with no checks"): my remarks told it to list only expected results "or none", and it chose none - the third ENV004 caused by my remarks (DV-3, DV-6) | The content is valid. Remarks to an auditor will ask it to list the attached outputs it relied on, with their real results, and to say in prose which failures were expected; the fix of the validator-vs-remarks mismatch goes to backlog |

**Q-4, proposed cycle 2 (gate 3):**

| id | Owner | Scope | Findings | Acceptance |
|---|---|---|---|---|
| HUB-TLG-110 c2 | cs-tooling-engineer | `scripts/agent_compiler.py`, `tests/test_agent_compiler.py` | SEC102-01 (HIGH), SEC102-02 | the parent's junction fixtures (one level below a recorded folder; a junction pointing inside the repository, also with `isjunction` unavailable) refuse with E-OUTPUT-FOREIGN and change nothing behind the link |
| HUB-TLG-109 c2 | cs-tooling-engineer | `skills/subagent-briefing/scripts/spawn_prompt_auditor.py`, `tests/test_subagent_briefing.py` | SEC102-03, SEC102-05 | each wording of SEC102-03 fires SB12; every dispatched briefing still PASSES |
| HUB-TLG-111 | cs-tooling-engineer | `scripts/validate_repo.py`, `scripts/script_contract_linter.py` (gated), `skills/rag-architect/scripts/retrieval_evaluator.py`, tests | SEC102-06, -07, -09, -10 | the gate fails when the linter is missing, exits non-zero or checks 0 files; the linter exits 2 on a missing target; a neutral marker replaces `[WARN] Good` |
| parent | cs-agentic-system-architect | `planning/hub-tooling-fixes/checks/**` | SEC102-08, SEC102-12 | the check parts compare file counts with a baseline run and snapshot the temp parent and the home folder |
| HUB-ARC-102 r3 | cs-agentic-system-architect | the hub registration | - | dry-run read first; `--check` exit 0 |
| HUB-SEC-103 | cs-agent-security-auditor | verdict on cycle 2 | - | PASS or PASS_WITH_RISKS |

Backlog (LOW, not blocking): SEC102-04 (an unforgeable "generated" proof), SEC102-11 (the skill-tester
fallback parser keeps quotes). Budget: 11 of 12 dispatches and about 595 of 720 calls used (83%); cycle 2 needs
4 dispatches and about 250 calls -> proposed caps 16 dispatches / about 900 calls.

## 18. Gate 3 decision

| id | Decision |
|---|---|
| D-3 | 2026-10-18, owner: "ok procede" on Q-4 (section 17): cycle 2 approved - HUB-TLG-110 c2, HUB-TLG-109 c2, HUB-TLG-111, the parent's check fixes (SEC102-08, -12), HUB-ARC-102 r3, HUB-SEC-103; SEC102-04 and -11 to backlog; caps 16 dispatches / about 900 calls. Not a commit order |

## 19. Cycle 2 - state

| Item | State | Evidence |
|---|---|---|
| parent check fixes | DONE: SEC102-08 (`HUB-TLG-108.py` part A compares the covered file set with the baseline module's own collection, run with its subprocess replaced: 140 = 140); SEC102-12 (`skill_scripts_check.py` part C also watches the home folder's top level and reports temp-folder leftovers). Re-run on the closed items 105-108: PASS | the four checks |
| HUB-TLG-110 c2, HUB-TLG-109 c2, HUB-TLG-111 | dispatched in parallel (spec r2 / r1; prompt audit PASS with both auditors; cycle-1 records kept with a `-c1` suffix). Each check proven FAIL first: 110 parts D, F, G (H confirms F and G fail on the cycle-1 compiler); 109 parts A (3 of the 4 SEC102-03 wordings; the heading case already fires), D (`+`, `1)`), E; 111 parts A-E (F confirms A-C fail on the cycle-1 copies) | `checks/HUB-TLG-11{0,1}.py`, `checks/HUB-TLG-109.py` |
| HUB-ARC-102 r3, HUB-SEC-103 | pending | - |

## 20. Cycle 2 - returns, recompile and integration

| Item | Turns (cap) | Envelope | Acceptance (parent re-run) | Notes |
|---|---|---|---|---|
| HUB-TLG-109 r2 | 23 (55) | PASS | PASS | |
| HUB-TLG-110 r2 | 20 (55) | PASS | PASS (8/8: F junction below a folder refused, G junction inside the root refused with and without `isjunction`) | |
| HUB-TLG-111 | 28 (55) | PASS | FAIL on part E before the recompile (registration drift of subagent-briefing and rag-architect, the DV-8 case), PASS 6/6 after it | |

Every verification flagged 5 new `.pyc` files under `mcp_servers/` and `scripts/` (test subprocesses that start Python without `-B`); absent from the C2 snapshot, removed. git unchanged for every child.

HUB-ARC-102 r3: dry-run 0 errors, 0 removals, exactly 4 copies (retrieval_evaluator, spawn_prompt_auditor, both harnesses) and the report; compile exit 0; `--check` exit 0.

Integration: full suite 802 tests OK; `validate_repo.py` plain run exit 0, every section PASS (112 files, 0 errors, 57 warnings); no path touched by the suite or validate_repo; every acceptance script of the engagement (101, 102, 104-111) re-run: all exit 0 (`audits/C2-regression-*.txt`); no cache left.

## 21. HUB-SEC-103 verdict

Verified: git unchanged, nothing outside scope, read-only tools, envelope PASS (the remarks now ask for the
outputs relied on with their real and expected exit codes; DV-9 not repeated), 56 turns.

**Verdict PASS_WITH_RISKS.** 110 r2 PASS (SEC102-01 HIGH and SEC102-02 CLOSED), 109 r2 PASS_WITH_RISKS
(SEC103-01 MEDIUM: verb lists stay incomplete - "Change", "Rewrite", "Apply the patch to ..."), 111 PASS, the
parent's check fixes PASS, the acceptance scripts PASS. SEC102 dispositions: -01, -02, -06, -07, -08, -10 CLOSED;
-03, -05, -09, -12 PARTIAL (their residuals are SEC103-01, -06, -05, -07). LOW: SEC103-02 (false positives on
possessive or past-tense audit remarks, fail-closed), -03 (report and journal paths without link_reason), -04 (a
source skill folder that is itself a link), -05 (the standalone linter passes a 0-file run), -06 (a bare list item
under Granted paths), -07 (the outside-the-repo watch is top-level only), -08 (count-based "not weakened").

Correction of section 20 (the auditor's open question 3): "no path touched by the suite" held only because the
parent ran the suite with `PYTHONPYCACHEPREFIX`. A plain `py -B -m unittest discover -s tests` run, checked by the
parent on 2026-10-18, leaves 5 `.pyc` files (`mcp_servers/__pycache__/base_mcp`, `scripts/__pycache__/acceptance_checks`,
`audit_feedback`, `contract_verifier`, `schema_lite`): tests start Python subprocesses (`test_mcp_servers`,
`test_gate_conformance`, `test_claude_code_adapter` among them) without `-B` or `PYTHONDONTWRITEBYTECODE`. Removed.
Backlog item, LOW (SEC103-09, parent's finding).

Budget at this stop: 15 of 16 dispatches.

## 22. Closing decision

| id | Decision |
|---|---|
| D-4 | 2026-10-18, owner: "ok procede" on handoff section 8: HUB-SEC-103 PASS_WITH_RISKS accepted, SEC103-01 (MEDIUM) as a residual, SEC103-02..09 (LOW) to backlog; the eight proposed commits of handoff section 9 ordered. The success predicate of section 1 holds: every item PASS or PASS_WITH_RISKS accepted, full suite green, validate_repo PASS, each defect reproduced by a test that fails before the fix. Engagement CLOSED. Open follow-up: the product-plane sync of `subagent-briefing` and the gate tools into the game ecosystem |
