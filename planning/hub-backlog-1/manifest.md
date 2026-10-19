# Manifest: hub backlog, first batch (hub plane)

## 0. Metadata

| Field | Value |
|---|---|
| Engagement | `hub-backlog-1` (hub plane; B1-B2: no product file is written; the game repository gets its own follow-up) |
| Orchestrator | `cs-agentic-system-architect` (sole writer of this manifest and its ledger) |
| Origin | the backlogs of `planning/hub-tooling-fixes/handoff.md` (SEC103-02..09, D-4), `planning/godot-briefing-sync/manifest.md` (SEC201-07 hub copy, SEC203-04), `planning/hub-orchestration-backlog/handoff.md` section 4 |
| Gate 1 | APPROVED 2026-10-18, owner: "ok procede con las recomendaciones" (Q-1 the five rows; Q-2 the migration rule; Q-3 5 dispatches, about 320 calls) |
| State | Phase 4 in progress |

## 1. Objective and exit condition

Fix the backlog defects that can break a user's run or hide a failure, starting with the one that makes the agent
compiler depend on how a repository was checked out.

`success_predicate`: every item below PASS or PASS_WITH_RISKS accepted; `python -m unittest discover -s tests` green;
`python scripts/validate_repo.py` PASS; each defect reproduced by a test that fails before the fix; the hub
registration recompiled with a read dry-run first.

## 2. Discovery facts (Phase 1, read-only, 2026-10-18)

- **SEC203-04 is real and worse than its LOW rating.** Probe in a scratch folder with the compiler fixtures: compile,
  then convert the source skill, its two registrations and the agent sources to CRLF (what a checkout with
  `core.autocrlf=true` does): `--check` exits 1 (the report differs) and a compile exits 1 with four
  `E-OUTPUT-FOREIGN` errors on `.claude/skills/fx-skill` and `.agents/skills/fx-skill`. The compiler hashes and
  compares skill files byte for byte (`_same`, `skill_overwrite_problem`, the report's skill records), while agents
  are already compared with line endings normalised. Consequence: a fresh clone whose line-ending setting differs
  from the machine that compiled (the hub, the game repository) cannot recompile its registration without a human
  deleting it. Both the hub (`core.autocrlf` copies are CRLF on this machine) and `unknow` (`core.autocrlf=true`,
  no `.gitattributes`) are exposed.
- **SEC103-03, SEC103-04** (same file): the report and the interrupted-run journal are written without the link
  check; a source skill folder that is itself a link or junction is read through it, and a link inside a source is
  skipped silently.
- **SEC103-05:** the standalone contract linter prints PASS and exits 0 on a run that checked 0 files, even under
  `--strict` (the unified gate already guards it; the CLAUDE.md command does not).
- **SEC103-09:** a plain `py -B -m unittest discover -s tests` leaves 5 `.pyc` files (`mcp_servers/__pycache__/base_mcp`,
  `scripts/__pycache__/acceptance_checks`, `audit_feedback`, `contract_verifier`, `schema_lite`): tests start Python
  subprocesses without `-B` or `PYTHONDONTWRITEBYTECODE` (confirmed by the parent on 2026-10-18).
- **SEC201-07, hub copy:** `skills/subagent-briefing/SKILL.md` does not say that every generated briefing now carries a
  `### Granted paths` section and that SB4 fires without it (the game copy says it since abce687).

## 3. Work items (proposed)

| id | Owner | Scope | Findings | Acceptance (machine-checkable) |
|---|---|---|---|---|
| HUB-TLG-301 | cs-tooling-engineer | `scripts/agent_compiler.py`, `tests/test_agent_compiler.py` | SEC203-04, SEC103-03, SEC103-04 | after a CRLF (and an LF) checkout of a compiled fixture tree, `--check` exits 0 and a compile exits 0 with no write; text skill files are hashed and compared with line endings normalised, binary files byte for byte; an existing report with raw-byte hashes keeps working (Q-2); the report and journal paths and every source skill folder pass the link check; a link skipped inside a source is reported |
| HUB-TLG-302 | cs-tooling-engineer | `scripts/script_contract_linter.py`, `tests/test_script_contract_linter.py`, `skills/subagent-briefing/SKILL.md` | SEC103-05, SEC201-07 (hub copy) | a run that checks 0 files exits 2 (not PASS); SKILL.md names the mandatory empty section and SB4 |
| HUB-TLG-303 | cs-tooling-engineer | the test files that start Python subprocesses (named in the spec after a parent grep) | SEC103-09 | a plain `py -B -m unittest discover -s tests` leaves no new file in the tree (snapshot before and after) |
| HUB-ARC-301 | cs-agentic-system-architect | the hub registration (`.claude/skills/**`, `.agents/**`, `planning/hub-orchestration/compile-report.json`) | - | dry-run read first, 0 removals; `--check` 0; then the same probe as section 2 on the hub registration itself: a CRLF/LF rewrite of the working tree leaves `--check` clean |
| HUB-SEC-301 | cs-agent-security-auditor | verdict on all of the above | - | PASS or PASS_WITH_RISKS |

The three tooling items touch disjoint files and run one after another (lesson of godot-briefing-sync SEC202-01:
writing children that share a tree do not run in parallel).

## 4. Stays in the backlog (with the reason)

| Item | Reason |
|---|---|
| SEC103-01, SEC103-02 | accepted residual of the free-text scan (D-4 of hub-tooling-fixes): verb lists never close |
| SEC103-06 | a bare list item under `Granted paths`; no generated briefing can contain one |
| SEC103-07, SEC103-08 | checks of a closed engagement |
| SEC102-04, SEC102-11 | an unforgeable "generated" proof; the skill-tester fallback parser keeps quotes - LOW, no user impact found |
| N2-N5 (hub-orchestration-backlog) | SB13 edge forms, hand-assembled briefs, test strength - LOW |
| N7, C10-01, DV-3 wording | owner decisions (AGENTS.md, `.claude/settings.json`, spawn-contract wording) |
| godot scan rule gaps (SEC10-02/03, SEC11-03, SEC12-02/03) | checks of a closed product engagement, no live line |

## 5. Questions for the gate

- **Q-1.** Scope: the five rows of section 3. Proposal: yes.
- **Q-2.** Migration for existing reports (the hub's and the game's record raw-byte hashes today): a file whose bytes
  match its recorded hash under either rule (raw, or line endings normalised) is the compiler's own; the next compile
  rewrites the report with normalised hashes. Without this, the fix itself would make the first recompile refuse
  every registered skill. Proposal: yes.
- **Q-3.** Budget: 4 dispatches plus 1 in reserve (5), about 320 tool calls; warn at 80%.
- **Follow-up, not in this manifest (B1-B2):** a short product item recompiles `unknow` with the fixed compiler, so its
  report carries normalised hashes.

## 6. Rollback

Every scope file is tracked; the parent keeps baseline copies under `planning/hub-backlog-1/baseline/`. Rollback is
copying them back (or the owner's `git restore`). No commit by any agent.

## 7. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | Normalising line endings hides a real hand edit that only changed line endings | LOW | accepted: a line-ending-only change carries no content; the report then records the normalised hash |
| R2 | A binary skill asset is misread as text and normalised | MEDIUM | HUB-TLG-301 acceptance (binary files compared byte for byte; a test with a binary asset containing `\r\n` bytes) |
| R3 | The migration rule lets a stale report pass longer than intended | LOW | the next compile rewrites the report; HUB-SEC-301 |

## 8. Ledger

| Item | State | Evidence |
|---|---|---|
| HUB-TLG-301 | returned, parent-verified: acceptance PASS 9/9 (CRLF and LF checkouts clean, raw-hash reports migrated, binary assets byte for byte, hand edits refused, report folder and source skill junctions refused, `W-SKILL-LINK` for a junction inside a source), envelope PASS, git unchanged, nothing outside scope, 38 turns of 70 | check proven FAIL first on parts A, B, C, D, F, G, H (E, I guards); `audits/HUB-TLG-301-evidence.md` |
| HUB-TLG-302 | dispatched (serial; prompt audit PASS with both auditors) | check proven FAIL first on A1, A2, A4, A5 (A3, A6 guards) |
| HUB-TLG-303 | spec, check and brief ready (prompt audit PASS); dispatch after 302 | check proven FAIL first on A1 (three modules) and A2; it removes the caches it measures |
| HUB-ARC-301, HUB-SEC-301 | pending | - |

Discovery addendum: the `.pyc` producers are exactly `test_approval_binding`, `test_gate_conformance` and
`test_mcp_servers` (each module run alone, plain environment); the untracked test files of another engagement
produce none, so HUB-TLG-303 does not touch them.

## 9. W1 returns, recompile and integration

| Item | Turns (cap) | Envelope | Acceptance (parent re-run) | Notes |
|---|---|---|---|---|
| HUB-TLG-301 | 38 (70) | PASS | PASS 9/9 | source skill folder that is a link refused with `E-SKILL-MISSING` (an existing code reused; for HUB-SEC-301) |
| HUB-TLG-302 | 18 (40) | PASS | PASS 6/6 | |
| HUB-TLG-303 | 17 (30) | PASS | A1 PASS; A2 FAIL before the recompile (`test_real_tree_has_no_drift`, the registration not yet recompiled - the DV-8 case of earlier engagements), PASS after it | the child escalated correctly |

HUB-ARC-301: dry-run exactly the two `subagent-briefing/SKILL.md` copies and the report, 0 errors, 0 removals (the
skill copies already CRLF in the working tree are equal under the normalised comparison and are not rewritten);
compile 0; `--check` 0; the report migrated every skill record to the normalised hash (about 600 lines, Q-2). Probe on
the hub's real registration in a scratch copy (`checks/HUB-ARC-301-probe.py`): after an LF rewrite and after a CRLF
rewrite of every text file, `--check` exits 0 with no drift and a compile exits 0 writing nothing.

Integration: the three acceptance scripts exit 0; full suite 813 tests OK; a plain `validate_repo.py` run exit 0, every
section PASS, no path touched. HUB-SEC-301 dispatched (opus, read-only; prompt audit PASS with both auditors).

## 10. HUB-SEC-301 verdict and the cycle-2 proposal (gate 2)

Verified: git unchanged, nothing outside scope, read-only tools, envelope PASS, 54 turns. **Verdict FAIL.**
301 FAIL (SEC301-01 HIGH), 302 PASS, 303 PASS, ARC-301 PASS_WITH_RISKS (SEC301-13).

**SEC301-01 CONFIRMED by the parent (2026-10-18):** `scripts/harness_parity_check.py` (rule P7) hashes the raw
bytes of every registered skill file and compares them with the report, which the fixed compiler now writes with
normalised hashes: on the hub, after the recompile, P7 reports **768 failures** (every CRLF copy). On `unknow` the
parity check now fails P2 (its report differs from what the new compiler would write: the migration is still
pending there); recompiling `unknow` before P7 is fixed would add the same P7 failures. Nothing is committed, so
nothing outside this machine is affected yet. `validate_repo.py` does not run the parity check, which is why the
integration stayed green (the discovery of section 2 looked at the compiler's own readers only - DV-1).

**Ownership.** `scripts/harness_parity_check.py`, `tests/test_harness_parity_check.py` and `tests/fixtures/harness/**`
are untracked: uncommitted work of the earlier engagement `harness-native-standards`. Changing them is outside this
manifest (Q-4).

| id | Deviation | Disposition |
|---|---|---|
| DV-1 | My Phase 1 discovery listed the compiler's own readers of the skill hashes and missed the parity check, which reads the same report | Disclosed; cycle 2 fixes it; a change to a shared record format greps every reader of that record first |

**Proposed cycle 2:**

| id | Owner | Scope | Findings | Acceptance |
|---|---|---|---|---|
| HUB-TLG-304 | cs-tooling-engineer | `scripts/harness_parity_check.py`, `tests/test_harness_parity_check.py` (Q-4) | SEC301-01 | P7 hashes with the compiler's rule (normalised unless a NUL byte) and accepts the same migration forms; a parity test with a CRLF registered copy fails today; the hub parity run after the recompile has 0 P7 failures |
| HUB-TLG-301 c2 | cs-tooling-engineer | `scripts/agent_compiler.py`, `tests/test_agent_compiler.py` | SEC301-02 (normalise each side exactly once), -03 (file links named, never copied), -04 (a distinct `E-SKILL-LINK` code), -05 (copy skill files unchanged; state the binary rule's limit), -06 (the journal accepts the migration forms) | each reproduced by a test that fails first |
| HUB-TLG-305 | cs-tooling-engineer | `scripts/script_contract_linter.py`, `tests/test_script_contract_linter.py`, `skills/subagent-briefing/SKILL.md`, the three test modules of HUB-TLG-303 | SEC301-08 (unknown `--rule` ids exit 2), -09 (`empty_targets` in the JSON, counted by `--strict-warnings`), -10 (SB4 also on a duplicated section; rewrap), -11 (`PYTHONDONTWRITEBYTECODE` reaches grandchildren) | each reproduced by a test that fails first |
| parent | cs-agentic-system-architect | `planning/hub-backlog-1/checks/**` | SEC301-07 (assert the error codes; a hand edit against a raw-hash report), -12 (the 303 check measures by path and modification time), -13 (the probe runs the parity check and an `--all` pass) | the hardened checks re-run |
| HUB-ARC-302 | cs-agentic-system-architect | the hub registration | - | dry-run read first; `--check` 0; parity 0 P7 failures; the probe with parity passes |
| HUB-SEC-302 | cs-agent-security-auditor | verdict on cycle 2 | - | PASS or PASS_WITH_RISKS |

Budget: 4 of 5 dispatches used; cycle 2 needs 4 more (9 in all) and about 280 calls (about 600 in all).

**Q-4 (owner):** fix `harness_parity_check.py` and its test here, although they belong to `harness-native-standards`
and were never committed. They stay uncommitted after the fix (committing them needs their fixtures and that
engagement's other files: a separate decision). Proposal: yes - the parity check is in use (the game deploy runs it)
and this engagement broke it; leaving it broken is not an option.
- The cache scripts/__pycache__/schema_lite.cpython-312.pyc (auditor's open question 2) predates this engagement's first snapshot or came from a compiler run without -B; removed by the parent 2026-10-18. HUB-TLG-305 (SEC301-11) and the hardened 303 check (SEC301-12) cover the rest.

## 11. Gate 2 decision

| id | Decision |
|---|---|
| D-2 | 2026-10-18, owner: "ok procede" on section 10: cycle 2 approved (HUB-TLG-304, HUB-TLG-301 c2, HUB-TLG-305, the parent's check fixes, HUB-ARC-302, HUB-SEC-302); Q-4 yes - fix `scripts/harness_parity_check.py` and `tests/test_harness_parity_check.py` here, left uncommitted after the fix (committing them is a separate decision); budget 9 dispatches, about 600 calls. The `unknow` recompile waits until P7 is fixed. Not a commit order |

## 12. Cycle 2 - state and Q-5

| Item | State | Evidence |
|---|---|---|
| parent check fixes | DONE: `HUB-TLG-301.py` F and G assert their codes and that nothing is written, new parts J-N (N passes today: a hand edit against a raw-hash report is refused); `HUB-TLG-303.py` measures new AND rewritten caches by modification time; `HUB-ARC-301-probe.py` also runs the parity check after each rewrite - it now FAILS on the hub (CRLF rewrite: 992 P7 failures), so it is no longer blind to SEC301-01 | the checks |
| HUB-TLG-304 | dispatched (spec r1, prompt audit PASS with both auditors) | check FAILS first: A1 768 P7 failures on the hub, A2 8 on CRLF copies, A3 no new tests |
| HUB-TLG-301 c2 | brief ready (spec r2; cycle-1 records kept with `-c1`); after 304 | check FAILS first on G (code), H, J, K, L, M |
| HUB-TLG-305 | spec pending Q-5 | check FAILS first on A1-A5 |
| HUB-ARC-302, HUB-SEC-302 | pending | - |

**New fact (hardened 303 check):** with `scripts/__pycache__/schema_lite.cpython-312.pyc` removed, a plain full
suite run recreates it. Producers, each module run alone: `test_contract_check`, `test_engine_preflight`,
`test_harness_parity_check` - all three untracked files of `harness-native-standards`. The last is already in
HUB-TLG-304's scope (Q-4) and its spec requires `-B`; the other two are not covered by Q-4.

**Q-5 (owner):** let HUB-TLG-305 also add `-B` / `PYTHONDONTWRITEBYTECODE` to the Python subprocesses of
`tests/test_contract_check.py` and `tests/test_engine_preflight.py` (untracked, `harness-native-standards`), left
uncommitted like Q-4's files. Without it the success predicate "a plain suite run leaves no file" cannot hold.
Proposal: yes.

HUB-TLG-304 returned, parent-verified: acceptance PASS 4/4 (hub: 0 P7 failures; CRLF copies and raw-hash reports
pass P7; a real content edit still fails it; parity suite 32 -> 37 tests, failing on the cycle-2 baseline), envelope
PASS, git unchanged, nothing outside scope, 28 turns of 45. My A1 first invoked the parity check with
`--sources agents`, which also feeds it `agents/CLAUDE.md` (not a source) and makes it exit 1 for that reason; A1 now
uses the `cs-*` sources the hub compiles and requires exit 0 (PASS). HUB-TLG-301 c2 dispatched.

HUB-TLG-301 c2 returned, parent-verified: acceptance PASS 14/14 (cycle-1 parts A-I with F and G asserting their
codes, J `\r\r\n` source stable, K a file link named and not copied, L CRLF source copied byte for byte, M a raw-hash
journal from an interrupted cycle-0 run accepted, N a hand edit against a raw-hash report refused), envelope PASS, git
unchanged, 34 turns of 55. The only path outside scope: `scripts/__pycache__/schema_lite.cpython-312.pyc`, recreated
by the child's full-suite run through the untracked test files of Q-5; removed by the parent. HUB-TLG-305 waits for Q-5.

| id | Decision |
|---|---|
| D-3 | 2026-10-18, owner: "ok procede" on Q-5: HUB-TLG-305 also adds `-B` / `PYTHONDONTWRITEBYTECODE` to the Python subprocesses of `tests/test_contract_check.py` and `tests/test_engine_preflight.py` (untracked, `harness-native-standards`), left uncommitted like Q-4's files. Not a commit order |

HUB-TLG-305 returned, parent-verified: A1, A2, A3, A5, A6 PASS; A4 FAIL only because the full suite failed
`test_real_tree_has_no_drift` before the recompile (SKILL.md of subagent-briefing changed; the DV-8 case), with no
new or rewritten cache in the tree - the `schema_lite` cache is no longer recreated. Envelope PASS, git unchanged,
nothing outside scope, 46 turns of 45 (one over the cap: DV-2).

| id | Deviation | Disposition |
|---|---|---|
| DV-2 | HUB-TLG-305's child used 46 turns against 45 | Recorded; counted against the budget |

HUB-ARC-302: dry-run exactly the two subagent-briefing SKILL.md copies and the report, 0 errors, 0 removals; compile 0;
`--check` 0; hub parity (cs-* sources) PASS, 0 failures. Integration running.

Cycle-2 integration (`audits/c2-integration-*`): the five acceptance scripts and the probe exit 0 (the probe now runs
the parity check: LF and CRLF rewrites of the hub's registration, 0 P7 failures each); full suite 830 tests OK; a plain
`validate_repo.py` run exit 0, every section PASS, no path touched; no `__pycache__` left anywhere in the tree.
HUB-SEC-302 dispatched (opus, read-only; prompt audit PASS with both auditors). Budget: 8 of 9 dispatches.

## 13. HUB-SEC-302 verdict

Verified: git unchanged, nothing outside scope, read-only tools, envelope PASS, 57 turns. **Verdict PASS**: SEC301-01
(HIGH) and SEC301-02, -03, -04, -05, -06 CLOSED; SEC301-08, -09, -11, -12 CLOSED; SEC301-07, -10, -13 PARTIAL (their
residuals are SEC302-03, -06, -09). Nine new findings, all LOW (SEC302-01 to -09): to the backlog.

Answers to the auditor's open questions: (1) the attached HUB-TLG-304 evidence is the first verification, before my
A1 fix recorded in section 12 (the integration run is the current one); (2) the game repository carries no copy of the
parity check (`agentic/tools/` holds `loop_auditor.py`, `hitl_gate_validator.py`, `skill_overlap_check.py`); the hub's
parity check is the one its deploy runs; (3) `schema_lite.cpython-312.pyc` was recreated by full-suite runs through the
untracked test files of Q-5, fixed by HUB-TLG-305.

**Engagement CLOSED pending the owner's commit orders.** Budget: 8 of 9 dispatches used
(the reserve was not needed). Follow-up (product plane): recompile `unknow` with the fixed compiler, so its report
migrates to normalised hashes and its parity P2 passes again.

## 14. Closing decision

| id | Decision |
|---|---|
| D-4 | 2026-10-18, owner: "ok recompila y comitea" on the handoff: the five proposed hub commits ordered, and the product follow-up (recompile `unknow` with the fixed compiler, then commit it there) ordered; the follow-up is recorded separately in `planning/godot-registration-migration/` (product plane, B1-B2). Engagement CLOSED |
