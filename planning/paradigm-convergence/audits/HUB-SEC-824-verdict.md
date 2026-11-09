# HUB-SEC-824 - H4 Audit Verdict (paradigm-convergence W2, amendment A-W2-3: re-audit of SEC823-01 on HUB-ARC-826 and HUB-AGT-824, the parent's change to `checks/HUB-AGT-823.py`, HUB-ARC-827, and the closures of the three new specs)

**Scope and coverage.**
- **Read in full:**
  - `audits/HUB-SEC-823-verdict.md`
  - `checks/HUB-AGT-823.py`, `checks/HUB-AGT-824.py`, `checks/HUB-ARC-826.py`
  - `specs/HUB-AGT-824.md`, `specs/HUB-ARC-826.md`, `specs/HUB-ARC-827.md`
  - `audits/HUB-AGT-824-report.md`, `audits/ARC-827-diff.json`
- **Read in part:**
  - `context/spawn-contract.md` lines 96-147, plus a search for runner, observation and D-3
  - `manifest-w2.md` lines 170-213 (7d and the ledger)
  - `agents/cs-tooling-engineer.md` lines 70-79
  - `tests/test_stale_rules.py` lines 20-69
- **Read through targeted searches:**
  - the Observation rows of the template, `baseline-w2b` and `baseline-w2c`
  - the A1-A8 rows of `specs/HUB-AGT-823.md`
  - D-OBS-1, observation and real input in every `agents/cs-*.md`
  - old and new D-OBS-1 wording across the repo outside `planning/`
  - any Python under `scripts/`, `skills/`, `tests/` or `mcp_servers/` that parses an Observation row
  - any surviving before-copy of `HUB-AGT-823.py`
- **Ruled on through the attachment only:** the three diffs against `baseline-w2c`, and the parent's evidence and re-runs.

I ran nothing and wrote nothing, in about 28 tool calls. MITRE ATLAS: no technique applies. These are governance and contract-consistency findings, not attacks on a model.

## 1. Disposition table

| id | Disposition | Evidence |
|---|---|---|
| SEC823-01 | CONFIRMED-FIXED | **Contract.** `spawn-contract.md:140-146` (1.4.1): "The spec's Observation row names its runner. A writing child whose spec names the child as its runner runs the observation ... An observation that is a dispatch - of an agent or a workflow - names the parent as its runner: the parent runs it after the return and records it, and the child's `success_predicate` does not wait for it. A row that names no runner is the child's when the artifact is a script or tool, and the parent's otherwise."<br><br>**Template.** `templates/work-item-spec.md:73` offers runner `child` or `parent (dispatch)` ("an agent or a workflow, observed by a dispatch after the return").<br><br>**Tooling engineer.** `cs-tooling-engineer.md:77`: "when the spec assigns the observation to the child ... (D-OBS-1); an observation the spec assigns to the parent (dispatch) does not wait on the child".<br><br>**Can every role now meet D-OBS-1? Yes.** A child is bound only when it is the runner, and a dispatch is never the child's. The cs-agent-designer and cs-prompt-engineer rows stay silent, but they are never runners of a dispatch, and the briefing quotes contract section 7 to every child. HUB-AGT-823's "returned clean" (ledger `manifest-w2.md:206`) now matches the contract's own reading. That answers SEC823 open question 1.<br><br>**Do the three files say the same thing?** Yes, for both named runners. The one gap is the default, which the tooling row does not repeat (SEC824-02, LOW).<br><br>**Is the no-runner default unambiguous?** Yes, for an item with one artifact class. It is not, for mixed items (SEC824-03, LOW).<br><br>**Old wording.** No stale D-OBS-1 wording remains outside `planning/`: a repo search for "names an observation" finds nothing. The compiled copies `.claude/agents/cs-tooling-engineer.md:75` and `.agents/agents/cs-tooling-engineer.md:75` carry the new wording.<br><br>**Residual.** The parent's leg now carries the observation for agents and workflows, and that leg has no bound (SEC824-01, LOW, the SEC823-08 class). |

**Target of the amendment:** no MEDIUM is left on SEC823-01. **Met.**

## 2. Findings

| id | Sev | Item | Evidence (file:line or quote) | Finding | Proposed fix | Addressed to |
|---|---|---|---|---|---|---|
| SEC824-01 | LOW | HUB-ARC-826 (contract step 4); instance in HUB-AGT-824 | `spawn-contract.md:123` "On every return, before any ledger cell changes, the parent:". `:143-145` "the parent runs it after the return and records it". `:104` (section 6, unchanged) "the spec also names one observation of it running on real input (the command and where its output is stored)". `specs/HUB-AGT-824.md:62` "runner `parent (dispatch)`: the tooling engineer's row is observed in its next dispatch, after this wave; until then recorded as not yet observed". Ledger `manifest-w2.md:211` "the tooling engineer's row is not yet observed (its next dispatch)". Template `:73` dropped the baseline wording "one run of the delivered artifact on real input" (`baseline-w2c/templates/work-item-spec.md:73`). | **A parent-run observation has no bound.** It has no deadline and no state it blocks. The first spec under 1.4.1 names no command, input or output path, although section 6 still requires one. Step 4 is headed "before any ledger cell changes", yet a dispatch observation runs "after the return", and the ledger cell was written with "not yet observed". So an agent or workflow change can reach `done` and be delivered without ever being seen running. The template's `parent (dispatch)` form no longer says "on real input". The ledger discloses the deferral and the human sees it at the gate, which keeps this LOW. | A `parent (dispatch)` row names the dispatch that will observe it (a work item or a probe dispatch), the input and the output path. Define in `standards/spec-lifecycle.md` that the item may reach `done` with the observation pending but not `closed` until it is recorded or the owner accepts it at a gate. Restore "one run on real input" in the template row. | orchestrator (contract gated row, standard; W3); cs-agent-designer (template) |
| SEC824-02 | LOW | HUB-AGT-824 (`agents/cs-tooling-engineer.md`) | `cs-tooling-engineer.md:77` "when the spec assigns the observation to the child, the child runs it". Contract `:145-146` "A row that names no runner is the child's when the artifact is a script or tool". | **The tooling row conditions D-OBS-1 on an explicit assignment and omits the contract default.** A tooling engineer reading only its own row, under a spec written before 1.4.1 with no runner, could conclude that D-OBS-1 does not bind. The contract binds it, because a script or tool defaults to the child. The briefing quotes contract section 7, which mitigates this. | Append: "a row that names no runner assigns a script or tool to the child (`context/spawn-contract.md` section 7 step 4)". | cs-agent-designer (W3) |
| SEC824-03 | LOW | HUB-ARC-826 (default and runner rule) | `spawn-contract.md:143-146` (quoted above). Template `:73` limits `parent (dispatch)` to "an agent or a workflow". A search of `scripts/`, `skills/`, `tests/` and `mcp_servers/` Python for `Observation` or `exempt:` finds only `script_contract_linter.py` and `react_trace_analyzer.py`, both unrelated. | **The default is silent on two cases.** (a) An item that delivers both a script and an agent or workflow has no single default. (b) Nothing forbids a spec from naming the parent as runner for a non-dispatch script, which would release a writing child from D-OBS-1. No tool reads the Observation row, so a missing or wrong runner token goes undetected. The parent re-runs the observation anyway, so nothing goes unobserved. | One runner per runnable artifact. Name the parent only for a dispatch. Optionally add a W3 check that every spec's Observation row carries `child`, `parent (dispatch)` or `exempt:`. | orchestrator (contract, W3); cs-tooling-engineer (check, W3) |
| SEC824-04 | LOW | The parent's change to `checks/HUB-AGT-823.py` | `HUB-AGT-823.py:63-66` `ident()` adds `"child", "parent (dispatch)"`. `:69-73` `drop_observation_row` filters `ln.startswith("| Observation | ")`. `:108` applies it to both sides of A4. Spec `specs/HUB-AGT-823.md:55` "sections 0-6 byte for byte" and `:57` "an identifier, a path or an uppercase token". A glob of `planning/paradigm-convergence/**/*AGT-823*` finds no before-copy of the check, and `baseline-w2c/` holds only the contract, the template and the tooling engineer. | **The change weakens nothing material beyond the superseded row and the two tokens, but this rests on the after-state.**<br><br>Read against the spec's A1-A8 criteria, every row still implements its criterion except the two disclosed relaxations. The filter removes exactly one line on each side today (`templates/work-item-spec.md:73`, `baseline-w2b/templates/work-item-spec.md:73`), and the header `:71` is kept.<br><br>Residual weakening:<br>(a) The before-state survives only as a hash (022f627c...), so "only these two changes" cannot be diffed.<br>(b) The filter is pattern-based. A4 of HUB-AGT-823 no longer detects deletion or later change of the Observation row. That row is now pinned only by the one-shot HUB-AGT-824 A1 against `baseline-w2c`, and the HUB-AGT-824 closure S1 admits it has no lasting guard.<br>(c) `ident()` accepts the two tokens in new spans of all three files, not only in the template row.<br>(d) The HUB-AGT-823 spec text for A4 and A6 no longer matches its check, and the spec has no revision row recording the change. | Before editing any check of a recorded item, copy it into the wave baseline with its sha256. Add a revision row to `specs/HUB-AGT-823.md` section 6 citing A-W2-3 and this change. Limit the token exemption to spans of the template's Observation row. | orchestrator |
| SEC824-05 | LOW | HUB-ARC-827 | `specs/HUB-ARC-827.md:12` "`done` before issue (issued after the run, disclosed in the ledger)". `:62` "Issued after the run". | **The SEC821-09 lapse recurs.** The spec was issued after the step it governs, as already disclosed for HUB-ARC-825. The run itself is clean: `ARC-827-diff.json` has `extra` and `missing` empty and `git_unchanged` true, and `pending` holds only the two compiled copies and the compile report. | Issue the spec before the run, even for a recompile. A precomputed spec for every amendment's recompile step removes the habit. | orchestrator |

Verified, no finding:
- **HUB-AGT-824's files.** Each file changed exactly one line, inside its scope rows. The template changed only the section 3 Observation row and the tooling engineer only its `success_predicate` row (attachment diffs; HUB-AGT-824 A1 and A2 logic, `checks/HUB-AGT-824.py:54-64`). The written-file hashes in the child's report (`HUB-AGT-824-report.md:4-5`) equal the attached sha256.
- **The child's report.** Its diagnosis of the A4 failure is accurate. HUB-AGT-823's A4 pinned sections 0-6 to `baseline-w2b`, and A6 rejected the two tokens HUB-AGT-824 A1 requires. The child declared `escalation_trigger` with the FAIL row and edited no check, which is correct under section 8.
- **D-ESC-3.** The unfenced envelope is a contract violation (section 8, "one fenced `json` block"). The owner accepted it, so it is not a finding against the files. The ledger counts it as malformed handoff 1/2 for cs-agent-designer, which is the right tally.
- **HUB-ARC-826 acceptance.** `checks/HUB-ARC-826.py` checks the runner sentences, D-OBS-1, the script-or-tool default, the version and the log, the non-ASCII guard, `test_stale_rules` and `validate_repo`. The parent's re-run is A1-A4 PASS.

## 3. Audited files

I copied the hashes from the parent's attachment; I have no shell and computed none. The table shows the files did not change after they were hashed; it does not show coverage (see Scope). `NOT PROVIDED` rows are files I ruled on without an attached hash (D-HASH-1). I list each file individually.

| Path | sha256 |
|---|---|
| context/spawn-contract.md | 2bda6a48d2efa09100cbf593ce2f735dd5a054de2a479320e9ebc05db995c805 (lines 96-147, the search and the diff) |
| templates/work-item-spec.md | 882c280c4f157e0595cff6b95242d0915789c3913e2f141222009c5bc21257bd (the Observation rows and the diff) |
| agents/cs-tooling-engineer.md | f4baecea06c03e0271f357b0ac4caa6b2563b46c93742bec373cd153eca7abab (lines 70-79 and the diff) |
| planning/paradigm-convergence/checks/HUB-AGT-823.py | c7a947efbd6b09d544df68ae1e1c3bb431254189434549c7f0f60bcf5604c584 |
| planning/paradigm-convergence/checks/HUB-ARC-826.py | 233611646a745bd48798f08a82d722af277c9d722149b05e6448e210f4c14f94 |
| planning/paradigm-convergence/checks/HUB-AGT-824.py | d95ea4a124350a4b6bbd7b90e6e412d333fda6e1dcc135f26f44f73bd003a5c6 |
| planning/paradigm-convergence/audits/HUB-AGT-824-report.md | b83605aff18cb07d58b5ba50ae7d026d3a49a4c7d8ee70442f2570c7240e13c0 |
| planning/paradigm-convergence/audits/ARC-827-diff.json | d008a828492db2ced0e842a1cfd77dae501a726bc605c45987955e6e23e34b05 |
| planning/paradigm-convergence/specs/HUB-ARC-826.md | a6d3b60a4f6b17de45f41bcf0cdcf89f5001b045b6a37eeeaa681eebf6647593 |
| planning/paradigm-convergence/specs/HUB-AGT-824.md | 89e0dd493bb250c4d572459f1d50c1c03a47ae822ea56046b15989a877a4c696 |
| planning/paradigm-convergence/specs/HUB-ARC-827.md | 8636c21d66af9c37318841dfee2e91936cd43816e4b263830648cf642f916815 |
| planning/paradigm-convergence/manifest-w2.md | ff7de8e21aa1be2b9c880e3e7df7829f8988151354f19104e1b72be0968706c5 (lines 170-213) |
| planning/paradigm-convergence/audits/HUB-SEC-823-verdict.md | a4377c4c689a6b5a3ef1e571bcad07b4a914426d1d1e1e7ef38d07f739dbaa47 |
| planning/paradigm-convergence/specs/HUB-AGT-823.md | NOT PROVIDED (acceptance rows, lines 52-59; SEC824-04) |
| planning/paradigm-convergence/baseline-w2b/templates/work-item-spec.md | NOT PROVIDED (lines 71, 73; SEC824-04) |
| planning/paradigm-convergence/baseline-w2c/templates/work-item-spec.md | NOT PROVIDED (line 73; SEC824-01) |
| tests/test_stale_rules.py | NOT PROVIDED (lines 24-64; closure pointers at :42 and :47) |
| .claude/agents/cs-tooling-engineer.md | NOT PROVIDED (search hit at line 75, new wording compiled) |
| .agents/agents/cs-tooling-engineer.md | NOT PROVIDED (search hit at line 75, new wording compiled) |
| agents/cs-agent-designer.md | NOT PROVIDED (search: no D-OBS-1 or real-input clause) |
| agents/cs-prompt-engineer.md | NOT PROVIDED (search: no D-OBS-1 or real-input clause) |

## 4. Closure read (D-CLOSE-1): 3 new specs, 4 rows

| Spec | Row | Ruling |
|---|---|---|
| HUB-ARC-826 | S1 context/ | Supported. The pointer exists (`spawn-contract.md:140-146`). The label is guarded (`test_stale_rules.py:42`). The row states honestly that the runner wording is not guarded (W3, SEC823-02). |
| HUB-AGT-824 | S1 template | Supported. The pointer exists (`templates/work-item-spec.md:73`), and "not guarded by a test" is disclosed. The class `template` is outside the pointer list, which is the known SEC823-04 class (W3); no new finding. |
| HUB-AGT-824 | S2 agent | Supported. The pointer exists (`cs-tooling-engineer.md:77`), and the label is guarded (`test_stale_rules.py:47`). |
| HUB-ARC-827 | S1 validator | Supported. `agent_compiler.py --check` runs in `validate_repo.py`; the attachment shows validate_repo exit 0 after ARC-827, and `ARC-827-diff.json` has `extra` and `missing` empty. |

## 5. Verdict line

| Item | Item verdict | Reason |
|---|---|---|
| HUB-ARC-826 (contract 1.4.1) | PASS | LOW only (SEC824-01, 03); SEC823-01 CONFIRMED-FIXED |
| HUB-AGT-824 (template, tooling engineer row) | PASS | LOW only (SEC824-02); the envelope violation was accepted by the owner (D-ESC-3) |
| The parent's change to `checks/HUB-AGT-823.py` | PASS | LOW only (SEC824-04) |
| HUB-ARC-827 | PASS | LOW only (SEC824-05) |
| Closures of the 3 new specs (D-CLOSE-1) | PASS | all 4 rows supported |

There is no CRITICAL, HIGH or MEDIUM finding. The overall verdict is the worst item verdict.

VERDICT: PASS

## 6. Open questions

1. Can an agent or workflow item reach `done`, or `closed`, while its parent-run observation is still "not yet observed"? Neither the contract nor the standard says so (SEC824-01).
2. Was the parent's check change put to the owner, or only the envelope question? The D-ESC-3 quote ("A") covers accepting HUB-AGT-824 despite the envelope. This verdict is the only review of the check change.
3. HUB-SEC-824 is the last verdict of A-W2-3. Its own section 7, if any, is read by no verdict, so it falls to the owner at the `exited` gate (SEC823-05, W3).
4. The ledger and the specs use `exempt:` classes outside the D-3 list: `generated registration`, `verdict`, `planning record`. Step 4 says an exempt entry "is checked against D-3". Are these meant as D-3 classes?
5. ENV004 for shell-less verdict items stays deferred to W3. As before, I list my reads under `checks_run` with exit code 0.

```json
{"envelope_version": "1.0", "work_item": "HUB-SEC-824", "producer": "cs-agent-security-auditor", "recipient": "cs-agentic-system-architect", "phase_reached": 1, "exit_condition_fired": "success_predicate", "files_written": [], "checks_run": [{"command": "Read planning/paradigm-convergence/audits/HUB-SEC-823-verdict.md", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read planning/paradigm-convergence/checks/HUB-AGT-823.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read planning/paradigm-convergence/checks/HUB-AGT-824.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read planning/paradigm-convergence/checks/HUB-ARC-826.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read planning/paradigm-convergence/specs/HUB-AGT-824.md, HUB-ARC-826.md, HUB-ARC-827.md", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read planning/paradigm-convergence/audits/HUB-AGT-824-report.md and ARC-827-diff.json", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read planning/paradigm-convergence/manifest-w2.md lines 170-213", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read context/spawn-contract.md lines 96-147 and Grep runner|observation|D-3", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read agents/cs-tooling-engineer.md lines 70-79", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read tests/test_stale_rules.py lines 20-69", "exit_code": 0, "expected_exit_code": 0}, {"command": "Grep Observation rows in templates/work-item-spec.md, baseline-w2b and baseline-w2c copies", "exit_code": 0, "expected_exit_code": 0}, {"command": "Grep A1-A8 rows of planning/paradigm-convergence/specs/HUB-AGT-823.md", "exit_code": 0, "expected_exit_code": 0}, {"command": "Grep D-OBS-1|observation|real input in agents/cs-*.md", "exit_code": 0, "expected_exit_code": 0}, {"command": "Grep old and new D-OBS-1 wording outside planning/", "exit_code": 0, "expected_exit_code": 0}, {"command": "Grep Observation|exempt: in scripts, skills, tests, mcp_servers Python", "exit_code": 0, "expected_exit_code": 0}, {"command": "Glob planning/paradigm-convergence/**/*AGT-823* and baseline-w2*/**", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS", "reason": "Read, Grep and Glob only; nothing written; the parent's before/after snapshot comparison is the binding check"}, {"row": "A2", "result": "PASS", "reason": "exactly one fenced envelope; producer, work item and phase 1 as briefed; rows A1-A3; checks_run lists the reads"}, {"row": "A3", "result": "PASS", "reason": "every finding cites file:line or a quote and names its item; the audited-files table copies the 13 attached sha256 and lists 9 other ruled-on files as NOT PROVIDED, each a single file"}], "deviations": [], "open_risks": [{"risk": "SEC824-01: a parent-run (dispatch) observation has no bound, command or output path; HUB-AGT-824's is deferred to an unnamed later dispatch, and the item can be delivered unobserved", "severity": "LOW", "owner": "cs-agentic-system-architect"}, {"risk": "SEC824-02: the tooling engineer row does not repeat the contract default (no runner + script or tool = child)", "severity": "LOW", "owner": "cs-agent-designer"}, {"risk": "SEC824-03: the no-runner default is silent on mixed items and does not forbid naming the parent for a non-dispatch script; no tool reads the runner token", "severity": "LOW", "owner": "cs-agentic-system-architect"}, {"risk": "SEC824-04: HUB-AGT-823.py was edited with no before-copy; its A4 no longer guards the Observation row; tokens accepted in all three files; HUB-AGT-823 spec has no revision row", "severity": "LOW", "owner": "cs-agentic-system-architect"}, {"risk": "SEC824-05: HUB-ARC-827 spec issued after the run (SEC821-09 recurrence)", "severity": "LOW", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}
```