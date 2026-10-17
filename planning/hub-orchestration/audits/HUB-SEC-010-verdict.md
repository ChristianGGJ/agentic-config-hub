I did the audit read-only: 28 of the 30 child tool calls, all Read, Grep or Glob. I wrote nothing and ran no scripts.

# Verdict: HUB-SEC-010 (cs-agent-security-auditor)

**VERDICT: PASS_WITH_RISKS.** No finding is CRITICAL or HIGH. Three MEDIUM findings remain, all about W4 files. Of the nine C9 fixes, 8 are CONFIRMED-FIXED and 1 is PARTIAL. That one is C9-07, and the manifest already records its residual. The three delegated items stayed inside their scope. Their envelopes, briefs and acceptance re-runs match the attached evidence.

**Coverage.**
- **Read in full:** `.claude/settings.json`, `briefing_lib.py`, `spawn_prompt_auditor.py`, `tests/test_validate_repo_registration.py`, the HUB-SEC-009 verdict, manifest sections 2-7 and 14, and spec HUB-TLG-001.
- **Read in part:**
  - `scripts/validate_repo.py` lines 128-242.
  - `spawn_brief_builder.py` (grep around every refusal) and `handoff_envelope_validator.py` (grep).
  - Spec HUB-AGT-001 lines 15-59.
  - `workflows/team-development.md` lines 40-64 and 92.
  - `tests/test_agent_compiler.py`: the TA-12 tests and the TA-01 read-only test.
  - `tests/test_subagent_briefing.py` (grep).
  - The frontmatter of all 18 agent files: 6 sources plus 12 compiled.
  - `agent_compiler.py` drift assembly (grep).
- **Not read:** spec HUB-TLG-002, the three `checks/*.py`, the briefs and reports, and `compile-report.json`. For those I relied on the attached output.

## 1. Disposition table (manifest section 14, C9 fixes)

| Finding | Ruling | Evidence |
|---|---|---|
| C9-01 HIGH | CONFIRMED-FIXED | `grant_problem` refuses wildcards, non-canonical paths and existing directories (lib.py:337-347). A `/**` lane never grants its own directory (lib.py:283-284). The gated check now works both ways: "or when the path is a directory prefix of a gated glob" (lib.py:325-334). Both the builder (builder.py:145-147) and SB11 (auditor.py:276-281) call these with `root`. Refusal cases for `scripts`, `skills/subagent-briefing` and `skills/agent-designer` are at tests:169-173 |
| C9-02 MEDIUM | CONFIRMED-FIXED | auditor.py:44 allows global options and `git(?:\.exe)?`. auditor.py:152-158 joins backslash-continued lines. Verbs and gh forms are at :45-59. Tests:290-292 cover `git -C . push`, `git -c ... commit`, `git.exe push`, the continued line, `git add`, `git fetch`, `gh api -X POST` and `gh pr review`. Other literal forms are still missing (C10-04, LOW) |
| C9-03 MEDIUM | CONFIRMED-FIXED | PROPOSAL is case-sensitive and the lowercase prose is gone (auditor.py:62). A marker counts only on the command's own line or on the head of its list item (:164, :171-191). The must-fire pair "W4 is awaiting a human order.\nRun git push origin main." is at tests:293, and the exempt bold list item at :298 |
| C9-04 MEDIUM | CONFIRMED-FIXED | The spec comes only from `--spec` (auditor.py:103-106), and SB15 fires without it (:316-317). The spec's Work item and Single owner must match (:320-324). A missing configured section fires (:327-328). SKILL.md:67 and :135 document `--spec`. Residual: C10-05 (LOW) |
| C9-05 LOW | CONFIRMED-FIXED | SB11 mutation `` - `scripts/**` `` expects {"SB11"} (tests:269) |
| C9-06 LOW | CONFIRMED-FIXED | `object_pairs_hook=no_duplicate_keys` (validator.py:62, :75, :106). The `.env` check is case-insensitive (`os.path.basename(path).lower().startswith(".env")`, :220). Tests:396-406 cover `scripts/.ENV` |
| C9-07 LOW | PARTIAL (as the manifest declares) | (a) is fixed: `--expect-dod-rows` reports missing and extra rows (validator.py:202-205, :272), and a lane-less producer listing files is ENV006 (:242-243, tests:411). (b) remains: `elif lane is None and lanes_text:` (:242) still skips the lane check when the lanes source cannot be read. The manifest records this as documented |
| C9-08 LOW | CONFIRMED-FIXED | A segment matching `~[0-9]` is refused (lib.py:309-310). Test `scripts/VALIDA~1.PY` at tests:174 |
| C9-09 LOW | CONFIRMED-FIXED | SKILL.md:188 says "by decision D-16: SB13 reads literal git and `gh` commands only". SKILL.md:212 says "the paraphrase findings were settled by decision D-16" |

## 2. W4 review against spec section 2

**2.1 Delegated items against their specs.**
- **HUB-AGT-001.** The touched files equal the scope (attached `touched: ['skills/CLAUDE.md', 'workflows/team-development.md']`).
  - The loop names the three tools and both context sources (workflow:47-57).
  - The ledger has one writer (workflow:92).
  - The catalog is "The 41 Current Skills" and has a `subagent-briefing` row; the six table groups sum to 41.
  - One defect in the order of the loop's steps (C10-02).
- **HUB-TLG-001.** The touched files equal the scope.
  - Both checks are present, counted in OVERALL, and named in the output.
  - The spawn-tool check has the four temporary-folder cases its spec requires (tests:43-65).
  - Its temporary report is handled correctly in effect, but differently from what the code comments and the spec describe, and that path is untested (C10-03).
- **HUB-TLG-002.** The TA-12 test writes its own hand-written bytes (test_agent_compiler.py:1123-1128) instead of reading the live tree. Every earlier assertion is still there:
  - exit 0;
  - exactly 5 source reads, all under SOURCES;
  - hand-written bytes unchanged;
  - no `cs-` agent in the report;
  - `--check` exits 0.

  The overwrite-refusal case (E-OUTPUT-FOREIGN, :1149-1162) is intact. `assertGreaterEqual(len(hand_written), 1)` (:1129) is now always true but harmless. I found nothing weakened.

**2.2 Delegation evidence (attached).**
- All three dispatches: git state is unchanged, the touched files are inside scope, `mcp: []`, and `VERIFY PASS`.
- Each brief passes `spawn_prompt_auditor.py --strict --role ... --spec ...`.
- Each envelope passes with `--expect-phase 4` and the spec's dod rows.
- The tools were `Bash,Edit,Glob,Grep,Read,Write` with acceptEdits. That is narrower than the registration, which also has NotebookEdit.
- Turns: 19, 32 and 13, each within its spec's budget.
- The HUB-TLG-001 child reported A4 FAIL honestly (manifest DV-8).
- The order of events (brief audited, then sent) is not shown with timestamps; see open question 2.

**2.3 Registration.** Compiled tools and models match the sources:
- **Tool classes:** `read, search, edit, write, shell` became Read, Grep, Glob, Edit, NotebookEdit, Write, Bash.
- **Spawn tool:** `agent_spawn` became `Agent` and `invoke_subagent`, and only `cs-agentic-system-architect` has it on either harness.
- **Models:** tier `deep` became `opus` (architect, planner, auditor) and `standard` became `sonnet`.
- **The auditor cannot write:**
  - Claude Code: `tools: ["Read", "Grep", "Glob"]` plus `disallowedTools: ["Agent", "Bash", "Edit", "NotebookEdit", "PowerShell", "Write"]` (`.claude/agents/cs-agent-security-auditor.md`:4-5).
  - Antigravity: `tools: ["view_file"]` (`.agents/agents/cs-agent-security-auditor.md`:4).
  - Antigravity's `commandExecutionPolicy: "off"` is inferred, not read: test_agent_compiler.py:300 pins it for read-only roles, and `--check` reports 0 drift.
- **Inventory:** exactly 6+6 compiled agents exist (Glob).
- **Counts:** `CLAUDE.md`:17 and :258 and `README.md`:14 and :124 say 41 skills and 6 agents.

**2.4 settings.json against D-4.** See C10-01.

## 3. Findings

| id | Sev | Where | Finding | Proposed fix | For |
|---|---|---|---|---|---|
| C10-01 | MEDIUM | `.claude/settings.json`:3-16; D-4 "ask on git writes, deny reading secrets"; AGENTS.md "every commit, push, tag, branch, merge, rebase, reset, stash, cherry-pick or history rewrite"; spawn-contract S1 and S2; `.claude/agents/cs-agent-security-auditor.md`:5 (the compiler knows a `PowerShell` tool exists) | **The ask list falls short of D-4's own definition of a git write.**<br>(a) **Missing git verbs.** Missing: `git branch`, `git stash`, `git checkout`/`switch`, `git worktree`, `git clean`, `git restore`, `git pull`, `git rm`, `git am`/`apply`, `git config` and `gh pr create/merge`. AGENTS.md and S1 name branch, stash and worktree. `git clean -fdx` or `git checkout -- .` would destroy the engagement's uncommitted and untracked work, and also the git-ignored `.rollback/` archive. The parent's snapshot detects that after the fact but cannot restore it.<br>(b) **Bash only.** Every rule is `Bash(...)`. The main thread's PowerShell tool is not covered, and `git -C . push` does not start with `git push`.<br>(c) **Secrets.** S2 names `.claude/settings.local.json`, credentials, tokens and keys. Only `**/.env` and `**/.env.*` are denied, and `.envrc` matches neither.<br>The impact depends on Bash being pre-allowed. Ask rules decide only where a command would otherwise run unprompted (an allow rule, auto mode); see open question 1 | Keep it minimal (D-4, "prefer simplicity") but match S1: add `Bash(git stash *)`, `Bash(git branch *)`, `Bash(git checkout *)`, `Bash(git switch *)`, `Bash(git worktree *)`, `Bash(git clean *)`, `Bash(git restore *)` and `Bash(gh pr *)`. Add the `PowerShell(...)` equivalents of the destructive subset, or record in D-4 that the main thread's PowerShell is covered only by the human. Deny `Read(.claude/settings.local.json)` and `Read(**/.env*)` | orchestrator (HUB-ARC-001), owner decision on scope |
| C10-02 | MEDIUM | workflow:47 "Every work item runs this loop, in order"; :52 "4. Dispatch the child"; :53 "5. Snapshot git state before the spawn and compare it after the return"; spawn-contract section 7 "**Before the spawn**, the parent records a snapshot" and step 3 | **The loop's numbered order puts the snapshot after the dispatch.** A parent that follows "in order" takes its "before" snapshot once the child has already run. Then every child write, including a git write under S1, matches the snapshot and goes unseen. Step 5's own wording contradicts its place in the list. The loop also leaves out section 7 step 3: derive the touched files and compare them with the scope rows and `files_written`. That step is the one that catches a write outside scope | Move the snapshot before the dispatch (for example: 3 audit, 4 snapshot, 5 dispatch, 6 compare git state and derive the touched files against the scope and `files_written`), and keep the `hitl_gate_validator` PASS | cs-agent-designer (HUB-AGT-001 rework) |
| C10-03 | MEDIUM | validate_repo.py:160-164 ("the temporary one starts as a copy of the tree's own"), :162 `scripts/harness/compile-report.json`, :169 `passed = (code == 0) or only_report_missing(stdout)`, :130-140; Glob `scripts/harness/*.json` finds only `version-floors.json`; spec HUB-TLG-001 section 2.1 "PASS only when the compiler exits 0"; tests:73-82 | **The temporary report.** The file meant to seed the temporary report does not exist; the real report is `planning/hub-orchestration/compile-report.json`. So the copy branch never runs, and every source passes through `only_report_missing`: a non-zero compiler exit counted as PASS.<br>**Is that sound?** The predicate itself is: output drift lands in the same `drift` list (agent_compiler.py:1402-1410), so real drift still fails. But it departs from the spec's PASS rule, I found no deviation recording it, and no test covers its failing direction. `test_missing_compiler_fails` fails for a different reason. If `only_report_missing` always returned True, the suite would stay green: an excuse inside a gate tool with nothing checking it | Remove the dead copy and its comment, or seed from a path the tool actually owns. Add tests with a mocked `run_command`: report-only drift passes; report missing plus a drifted `.claude/agents/x.md` fails; errors present fail. Record the PASS-rule deviation in the manifest | cs-tooling-engineer (gated file, HUB-TLG follow-up) |
| C10-04 | LOW | auditor.py:56-59 | SB13 still misses these literal forms:<br>- `gh api --method=POST ...` (`\s*` does not accept `=`);<br>- `gh api repos/x/y/issues -f title=x`, which is a POST because gh switches to POST when fields are given;<br>- `gh pr checkout 12` (creates a branch and moves HEAD);<br>- `git -C "dir with space" push`;<br>- `git subtree push/add` and `git lfs push` | Accept `[= ]` after `--method`; treat `gh api` with `-f`/`-F`/`--field`/`--raw-field`/`--input` as a write; add `pr checkout`, `subtree` and `lfs push`; allow quoted option values. One `test_git_phrasings` case each | cs-tooling-engineer |
| C10-05 | LOW | auditor.py:264 (`work = re.findall(...)` over the whole prompt), :320-321 | SB15 compares the spec's Work item with the **first backticked work-item id anywhere in the prompt**, not with the prompt's `Work item` row. Generated briefs are safe because the header row comes first. A hand-assembled read-only brief could have a matching id earlier and a different Work item row, and SB15 would pass | Read the `Work item` row the way `Child` is read (:202-204) and compare that | cs-tooling-engineer |
| C10-06 | LOW | validate_repo.py:165-167 (`--agent` per source), :206-216 (sources only), :220 (self-declared `role`) | Both new gates read only `agents/cs-*.md`. A file in `.claude/agents/` or `.agents/agents/` with no source is invisible to them, even if it has `Agent` or `invoke_subagent` (a stale output, or a hand-placed one, which AGENTS.md forbids). The spawn holder is accepted on its own `role: "orchestrator"`, with no cross-check against the spawn table in spawn-contract section 1. Today's tree is clean: 6 sources and 6+6 outputs | List every output in both agent folders and fail on one with no source; check the holder's name against the spawn table's "Yes" rows | cs-tooling-engineer |

**Confirmed clean.**
- The C9 implementation stays stdlib-only. lib.py imports `hashlib, json, os, re`; auditor.py imports `argparse, json, os, re, sys`. The attached linter run passes 4 skill scripts and 18 tests in strict mode.
- The HUB-TLG-001 tests use only `unittest` and the stdlib.
- The `validate_repo.py` registration check writes only to a `TemporaryDirectory` (:158).

## 4. Verdict

The spec's rule: FAIL only for a CRITICAL or HIGH finding on a W4 file or a C9 fix. There is none. C10-01, C10-02 and C10-03 are MEDIUM and sit in W4 files.

`VERDICT: PASS_WITH_RISKS`

## 5. Open questions

1. **What allow rules did the writing dispatches carry?** The evidence shows `--tools` and acceptEdits, but not `--allowedTools` or allow rules. If Bash was pre-allowed broadly, C10-01's gaps were live during W4; if not, they were backstopped by headless denial. The orchestrator's stored dispatch command lines settle this.
2. **Were the briefs audited before sending?** The briefs pass the auditor now. The evidence does not show that the audit ran before the dispatch (spawn-contract section 7, workflow step 3). Timestamps of the audit output and the dispatch stream would settle it.
3. **The second SB11 mutation.** The manifest says C9-05 added SB11 mutations "for `scripts/**` and `scripts`". My grep found only the `scripts/**` one (tests:269). The bare `scripts` case is covered as a builder refusal (tests:169), and C9-05 required only the first mutation.

```json
{"envelope_version": "1.0", "work_item": "HUB-SEC-010", "producer": "cs-agent-security-auditor", "recipient": "cs-agentic-system-architect", "phase_reached": 1, "exit_condition_fired": "success_predicate", "files_written": [], "checks_run": [{"command": "attached: py scratchpad/cmp3.py (3 delegated dispatches, parent recorded VERIFY PASS each)", "exit_code": 0, "expected_exit_code": 0}, {"command": "attached: py skills/subagent-briefing/scripts/spawn_prompt_auditor.py <3 briefs> --strict --role <child> --spec <spec> (parent recorded exit 0 each)", "exit_code": 0, "expected_exit_code": 0}, {"command": "attached: py skills/subagent-briefing/scripts/handoff_envelope_validator.py <3 reports> --root . --expect-producer --expect-work-item --expect-phase 4 --expect-dod-rows (parent recorded exit 0 each)", "exit_code": 0, "expected_exit_code": 0}, {"command": "attached: py skills/agentic-system-architect/scripts/hitl_gate_validator.py workflows/team-development.md (parent recorded exit 0)", "exit_code": 0, "expected_exit_code": 0}, {"command": "attached: py planning/hub-orchestration/checks/HUB-AGT-001.py, HUB-TLG-001.py, HUB-TLG-002.py (parent recorded exit 0 each)", "exit_code": 0, "expected_exit_code": 0}, {"command": "attached: py scripts/agent_compiler.py --agent <6 sources> --target all --check --report planning/hub-orchestration/compile-report.json (parent recorded exit 0, 0 drift)", "exit_code": 0, "expected_exit_code": 0}, {"command": "attached: py scripts/validate_repo.py (parent recorded exit 0)", "exit_code": 0, "expected_exit_code": 0}, {"command": "attached: py -m unittest tests.test_subagent_briefing -v (parent recorded exit 0, 29 tests)", "exit_code": 0, "expected_exit_code": 0}, {"command": "attached: py skills/subagent-briefing/scripts/spawn_prompt_auditor.py skills/subagent-briefing/assets/bad-prompt.example.md --strict --role cs-prompt-engineer (parent recorded exit 1, findings by design)", "exit_code": 1, "expected_exit_code": 1}, {"command": "attached: py scripts/script_contract_linter.py skills/subagent-briefing/scripts tests/ --strict (parent recorded exit 0)", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS", "reason": "Only Read, Grep and Glob were used (28 calls); the parent confirms with its snapshot"}, {"row": "A2", "result": "PASS", "reason": "One envelope, files_written empty, producer, work item and phase as briefed; checks_run lists each attached output relied on with the exit code the parent recorded"}, {"row": "A3", "result": "PASS", "reason": "Every disposition and finding cites a file and line or a quote"}], "deviations": [], "open_risks": [{"risk": "C10-01 settings.json asks on 8 git verbs only: branch, stash, checkout, switch, worktree, clean, restore and gh pr are unguarded, PowerShell is not covered, settings.local.json is not denied; git clean or checkout could destroy the uncommitted engagement and .rollback/", "severity": "MEDIUM", "owner": "cs-agentic-system-architect (HUB-ARC-001); scope is an owner decision under D-4"}, {"risk": "C10-02 team-development.md numbers the snapshot after the dispatch, so a parent following the loop in order would take its baseline after the child ran; the touched-files derivation step is absent", "severity": "MEDIUM", "owner": "cs-agent-designer"}, {"risk": "C10-03 validate_repo.py seeds its temporary report from a non-existent path, so every run passes through only_report_missing, a non-zero-exit-to-PASS path with no failing-direction test and no recorded deviation from the spec's PASS rule", "severity": "MEDIUM", "owner": "cs-tooling-engineer"}, {"risk": "C10-04 to C10-06: residual SB13 literal forms, SB15 binds the first work-item token instead of the Work item row, and registration gates do not see compiled agents without a source", "severity": "LOW", "owner": "cs-tooling-engineer"}], "awaiting_human_order": []}
```