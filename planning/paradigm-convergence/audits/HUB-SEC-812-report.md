# HUB-SEC-812 - H4 Audit Verdict: HUB-ARC-811, HUB-AGT-812, HUB-AGT-811 c2, HUB-TLG-811 c2/3/4, ARC-812c/d, checks, re-audit of HUB-SEC-811

**Coverage.** These were read in full:
- all four named checks: `checks/HUB-ARC-811.py`, `HUB-AGT-812.py`, `owner_quotes.py`, `recompile.py`
- `checks/snap.py`, which `recompile.py` depends on
- `templates/work-item-spec.md`
- the stored verdict `audits/HUB-SEC-811-verdict.md`
- both dry-run logs (`ARC-812c-dry-run.txt`, `ARC-812d-dry-run.txt`)

These were read in part:
- `HUB-AGT-811.py` lines 15-94 and `HUB-TLG-811.py` lines 96-127, plus a grep
- `briefing_lib.py` lines 55-89
- `agent_compiler.py` lines 1711-1750
- the architect file, lines 100-115 and 238-269
- greps of `spec-driven-workflow/SKILL.md`, `subagent-briefing/SKILL.md`, `manifest.md`, every `agents/cs-*.md` escalation row, `validate_repo.py` imports, and `.git/config` (count only, for `quotepath`; the content was not read)

The diffs of `spawn-contract.md`, `AGENTS.md`, both agent files and the builder come from the parent's attachment. I executed nothing: every exit code is the parent's or comes from reading the code. Tool calls used: 26 of 30.

## 1. Disposition table (HUB-SEC-811)

| id | Disposition | Evidence |
|---|---|---|
| F1 | CONFIRMED-FIXED | Builder diff: `scope_quote = lib.find_section(spec_text, scope_heading)`. It refuses when the label is absent, and `own_rows` and `other_rows` both come from `scope_quote`. `find_section` (`briefing_lib.py:75-82`) returns None when the heading is absent or ambiguous. `SKILL.md:110-116` now matches the code. Probe A10 exists (its weakness is under F6). |
| F2 (b) | CONFIRMED-FIXED | `work-item-spec.md:32-34`: "the orchestrator must escalate to the owner and never paraphrase the quote". |
| F3 | CONFIRMED-FIXED | `spec-driven-workflow/SKILL.md:178` "All RED tests MUST fail initially ... regression tests are the exception"; `:179` "contract checks and adversarial tests of a gate tool are always permitted"; `:181` the exit criteria let regression tests pass. Template `:59-64` says the same; "no other cases" is gone. |
| F4 | PARTIAL | `owner_quotes.py` and manifest section 0a now bind the spec quotes to a record, but (a) the check passes vacuously on the template's own quote format (finding N5), and (b) the record (`manifest.md:14-31`) is transcribed by the orchestrator, the same author as the specs, so nothing checks it against the owner's actual words. |
| F5 | DEFERRED | W2 backlog by decision. |
| F6 | PARTIAL | Fixed: `HUB-AGT-812.py` strips HTML comments and searches each phrase only in its own section (`:24,28-30`); `HUB-AGT-811.py` A9 is anchored to sentences (`:81-83`). Not fixed: `HUB-TLG-811.py` A10 (`:108` `code_f1 != 0`) and A12 (`:126` `code_f8 != 0`) accept any refusal, without checking that the message names section 0, so either can pass because of a lane or gate refusal. `HUB-ARC-811.py` does not strip comments either (N9). |
| F7 | CONFIRMED-FIXED | `subagent-briefing/SKILL.md:116-117` "byte for byte in the file written with `--out` ... stdout is ASCII-folded". The non-ASCII probe is `HUB-TLG-811.py:111-121`. |
| F8 | PARTIAL | `HUB-TLG-811.py:124` tests only a higher-level `# pasted heading`. A **same-level** `## x` line pasted into section 0 is not caught: the builder refuses only when `inner` is non-empty or the following heading is shallower (`len(following.group(1)) < len(start.group(1))`, builder diff). A `## x` line ends section 0 at equal depth, so the owner's words are silently cut. SB15 and `owner_quotes.py` (`:18`, `(?=^## )`) cut at the same place, so the loss stays invisible. This is still mitigated by the template's mandatory blockquote. Residual: LOW. |
| F9 | CONFIRMED-FIXED | `recompile.py` stores the dry-run log, the before-snapshot and the diff (`:53,66,81`). Both diffs show `extra: []`, `missing: []` and `git_unchanged: true`. |
| F10 | CONFIRMED-FIXED | `subagent-briefing/SKILL.md:116` "a spec written before section 0 existed is refused until section 0 is added". |

## 2. Findings

| id | Sev | Item | Evidence | Finding | Proposed fix | To |
|---|---|---|---|---|---|---|
| N1 | MEDIUM | HUB-ARC-811 | `spawn-contract.md` section 6: "The list is closed: a concern outside it is reported in the envelope, not escalated". Against: `cs-tooling-engineer.md:78` "a test that can only pass by weakening an assertion"; `cs-project-planner.md:101` "an un-resolvable CRITICAL finding, or the `max_iterations` cap hit"; `cs-prompt-engineer.md:58` "trigger safety alerts" | **Closing the list weakens triggers the agent files declare.** Several agent-level triggers are not on the list. As a child, an agent cannot tell which text wins: the agent files say the section 6 thresholds apply "wherever they are stricter", and section 6 only lets a spec set "stricter numbers", while triggers are not numbers. Separately, "a residual risk someone would have to accept" and "anything touching delivery (commit ...)" overlap the routine envelope fields `open_risks` and `awaiting_human_order`. Read literally, every child that proposes a commit, and every auditor that reports a MEDIUM, would have to fire `escalation_trigger` instead of `success_predicate`. The parent's step 1 ("reads which exit condition fired") then gets inconsistent signals. No trigger conflicts with a red line; S7 is compatible ("propose ... under awaiting_human_order", then stop). | Add a sentence: "a trigger declared in the child's agent file or its spec is part of this list". Add a second sentence: "an item recorded in `open_risks` or `awaiting_human_order` at the end of a completed deliverable does not by itself fire this trigger". | orchestrator (context, gated row) |
| N2 | MEDIUM | HUB-ARC-811 x HUB-AGT-812 | `spawn-contract.md` section 7 step 5: "The verdict lists the sha256 of every file it audited". Auditor Output Contract item 3: "copies the hashes the parent attached ... A verdict without this table is malformed" | **The hash binding works only for attached files, and the table cannot show what the auditor actually read.** (a) An auditor without a shell cannot hash any file the parent did not attach. In this audit that covers every check, the snapshot tool, the dry-run and diff evidence, `manifest.md` and `HUB-SEC-811-verdict.md`, all in scope but unhashed. So the rule "every file the verdict rules on" cannot be met, and an auditor can look well-formed by leaving those files out. (b) On Q3: an invented hash fails the comparison (fail-closed). But copying the attached hash for a file the auditor never opened passes. The table therefore proves "unchanged since the parent's attachment", which the before/after snapshot already proves, and nothing about coverage. Workable as a staleness check; overstated as an audit record. | The parent attaches the sha256 of every path in the spec's Reviewed line, generated from that line. The auditor lists any file it ruled on without an attached hash as `NOT PROVIDED`, and the parent fills those from its before-snapshot. Reword item 3 to say the table binds staleness, not coverage. | orchestrator (attachment), cs-agent-designer (item 3) |
| N3 | MEDIUM | HUB-AGT-812 | `cs-agentic-system-architect.md:109-111` "relayed whole: never summarized, reordered, merged or omitted. A summary may follow, labeled as the orchestrator's own" | **The relay rule is textually sound but cannot be observed.** A summary cannot replace the options ("may follow"). But a gate presentation leaves no artifact, so the owner, the party the rule protects, cannot detect an omission. The rule also does not cover presenting a verdict at a gate, because a verdict is neither "options" nor "a child's escalation". Check A1 (`HUB-AGT-812.py:58`) proves only that the sentence exists. | Require each gate presentation to cite the stored verbatim file of every child's words it relays (`audits/<item>-report.md` or `-verdict.md`), and extend the rule to verdicts. | cs-agent-designer |
| N4 | LOW | HUB-AGT-812 | `cs-agentic-system-architect.md:221` "reads back every write it makes to the ledger and to a spec (and to the manifest)"; harness Read tool description: "Do NOT re-read a file you just edited to verify" | **The read-back rule can only be checked through the transcript, and it misses the most important writes.** It omits `audits/*-verdict.md`, the files section 7 requires to be stored verbatim. It also conflicts with the harness's own tool instruction. Read-back can be checked only from the session transcript (a Read after each Write or Edit); "matches" has no stated criterion. | Add the verbatim audit records. State that this rule overrides the harness default. Define the criterion: the read text equals the intended text. | cs-agent-designer |
| N5 | MEDIUM | checks (`owner_quotes.py`) x HUB-AGT-811 | `owner_quotes.py:36` `^> [^"\n]*: "(.*)"\s*$`. Against template `:36-37`: `> <the owner's words ...>` then `> - <YYYY-MM-DD>, <chat ...>` | **The check passes for the wrong reason.** The engagement's specs put the date first and quote the words on one line, which is not the template's format. A spec that follows the template, or a section 0 holding an unquoted paraphrase, yields zero quotes and passes; so does an empty section 0. Only a missing section 0 fails (`:32-35`). | Fail any spec whose section 0 yields zero quotes, and accept the template's format (or change the template to the one-line form the check reads). | orchestrator |
| N6 | MEDIUM | checks (`recompile.py` via `snap.py`) | `snap.py:28-31` `path = line[3:].strip().strip('"')`. `.git/config` has no `quotepath` setting (the global config is unknown) | **`snap.py` cannot see writes to non-ASCII paths.** Under the default `core.quotepath=true`, `git status --porcelain=v1` prints non-ASCII paths as C-quoted octal escapes (for example `\303\251`). After `strip('"')`, `os.path.isfile` is false, so such a path is recorded as `"missing"` in both snapshots and a write to it is never `touched`. This is not reachable for ARC-812c/d, since the compiler writes only ASCII names. It is reachable in the parent's step 3 for any child (section 7), and this item's own A1 uses the same tool. | Use `git status --porcelain=v1 -z` (or `-c core.quotepath=false`) and split on NUL. | orchestrator / cs-tooling-engineer |
| N7 | LOW | checks (`recompile.py`) | `recompile.py:46-67`: the dry-runs, the `dry-run.txt` write and the `baseline/<STEP>/` copies all happen before `snap.py take` | **Part of each recompile is never observed.** The dry-run phase and the script's own evidence writes are outside the diff, and the check passes when the content written is wrong, because it compares paths only. Content is covered elsewhere by `validate_repo.py` (compiler `--check`). | Take the before-snapshot first and add the evidence files to `own`. Say in the docstring that content is checked by `--check`. | orchestrator |
| N8 | LOW | HUB-ARC-811 | S9: "is reported in the envelope" | **S9 restates S4 and is enforceable only through existing mechanisms**: section 7 step 3 for writes, the single-phase briefing for phase. It names no envelope field. Putting a finding in `deviations` would block `success_predicate` (ENV002), so the right field is `open_risks`, and S9 does not say so. | Append "under `open_risks`". | orchestrator |
| N9 | LOW | checks (`HUB-ARC-811.py`, `HUB-AGT-812.py`) | `HUB-ARC-811.py:41-49` are substring tests ("budget", "byte", "closed") with no comment stripping. `HUB-AGT-812.py:72` counts non-ASCII lines, not bytes | **Both checks could pass on text that does not say what they check.** The phrases could be satisfied by a negation or a comment, and a non-ASCII line can be swapped in without changing the count. Today every row holds for the right reason: I read the attached diff text. | Anchor each row to the row or sentence it tests, as `HUB-AGT-812.py` does. Compare the sets of non-ASCII lines, not their counts. | orchestrator |

**Questions with no defect found:**
- ARC-812c and ARC-812d wrote exactly their dry-run lists. 812c: 5 unique `WOULD-WRITE` paths equal `touched` minus the script's own snapshot. 812d: 7 unique paths, same result. Git was unchanged in both.
- The checking-order paragraph does not contradict section 7. The generated copies are not hash-bound by any verdict, but `validate_repo.py` drift checking covers them.
- The edit weakened no other rule: the four original triggers survive verbatim, and S1-S8 are unchanged.
- `validate_repo.py` imports only the standard library and passes the environment to its children, so A8 leaves no bytecode residue.
- Item 9 (commit cuts) stays a proposal with "never executed".

## 3. Audited files

The hashes are copied from the parent's attachment; I did not compute them.

| path | sha256 |
|---|---|
| context/spawn-contract.md | 390253e45cb96b9663b5bfdf676cb46a59c1de2f6695f71293cb45f45be6e0a2 |
| AGENTS.md | 334b01c427aa151b7c2eca5514eb01c66bb60e63f22a9222006d43cb01d40127 |
| agents/cs-agentic-system-architect.md | 5837694d556515e221a1bb82156d05df97aeea341f4a0cda87634ddd1eb39161 |
| agents/cs-agent-security-auditor.md | 935a6421dd7b67306c2a30f76ea4abb3e7fecc1d946cabbb6f4cfff73b2077f9 |
| templates/work-item-spec.md | 9268119fdb56bf22d9a9fb362b8dd31c6b998f09e36428c5e74ae75016491d49 |
| skills/spec-driven-workflow/SKILL.md | 23d79470c01919edc3172b51b0802d31f8e0911b0107e46b057ada779be0c92f |
| skills/subagent-briefing/scripts/spawn_brief_builder.py | 634dca4076e41988bf9711a89752a6e22489dc51201db9f04459bc08ca86314d |
| skills/subagent-briefing/SKILL.md | f3c50928517501686c2410128f5ad54ca701e11ae3bc8911bfb30c22f5a56435 |
| tests/test_subagent_briefing.py | 756dd5c17f132f48c11d06fc716db820b94530bf5797ae6629b83cd0d3f95e8d |

The verdict also rules on these files, but the parent attached no hash for them (see N2):
- `planning/paradigm-convergence/checks/{HUB-ARC-811.py, HUB-AGT-812.py, owner_quotes.py, recompile.py, snap.py, HUB-AGT-811.py, HUB-TLG-811.py}`
- `audits/{ARC-812c-dry-run.txt, ARC-812d-dry-run.txt, HUB-SEC-811-verdict.md}`
- `manifest.md`

The parent should fill these from its before-snapshot. I did not read `tests/test_subagent_briefing.py` in this cycle; it is listed only because the attachment hashed it.

## 4. Verdict

Item verdicts, under the spec's verdict rule:
- **HUB-ARC-811:** PASS_WITH_RISKS (N1, N2)
- **HUB-AGT-812:** PASS_WITH_RISKS (N2, N3)
- **HUB-AGT-811 cycle 2:** PASS_WITH_RISKS (N5, F4 PARTIAL)
- **HUB-TLG-811 cycles 2-4:** PASS (F6 and F8 residuals are LOW)
- **ARC-812c:** PASS
- **ARC-812d:** PASS
- **Checks:** PASS_WITH_RISKS (N5, N6)

VERDICT: PASS_WITH_RISKS

## 5. Open questions

1. Does section 0a of the manifest go to the owner at a gate? F4 closes only if a human compares the record with the owner's words.
2. For N1, which wins when a child is dispatched: the closed list, or a trigger in its own agent file? This is the owner's decision, because it sets how often children escalate.
3. Is `core.quotepath` set in the global git config? If it is false, N6 is latent rather than live; the repo's `.git/config` does not set it.
4. Were the stored HUB-TLG-811 and HUB-AGT-811 re-runs taken after ARC-812d? A8 passing suggests yes, but the attachment says only "after the 4th TLG-811 dispatch".

```json
{"envelope_version": "1.0", "work_item": "HUB-SEC-812", "producer": "cs-agent-security-auditor", "recipient": "cs-agentic-system-architect", "phase_reached": 1, "exit_condition_fired": "success_predicate", "files_written": [], "checks_run": [{"command": "read planning/paradigm-convergence/checks/HUB-ARC-811.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "read planning/paradigm-convergence/checks/HUB-AGT-812.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "read planning/paradigm-convergence/checks/owner_quotes.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "read planning/paradigm-convergence/checks/recompile.py and snap.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "read audits/ARC-812c-dry-run.txt and ARC-812d-dry-run.txt", "exit_code": 0, "expected_exit_code": 0}, {"command": "read templates/work-item-spec.md", "exit_code": 0, "expected_exit_code": 0}, {"command": "read audits/HUB-SEC-811-verdict.md", "exit_code": 0, "expected_exit_code": 0}, {"command": "read checks/HUB-AGT-811.py and HUB-TLG-811.py (parts)", "exit_code": 0, "expected_exit_code": 0}, {"command": "grep briefing_lib.py, agent_compiler.py, validate_repo.py, agents/cs-*.md, manifest.md, both SKILL.md", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS", "reason": "Read, Grep and Glob only; the parent's before/after snapshots are the proof"}, {"row": "A2", "result": "PASS", "reason": "one envelope; producer, work item and phase 1 as briefed; dod rows A1-A3"}, {"row": "A3", "result": "PASS", "reason": "every finding N1-N9 and disposition cites a file and line or a quote and names its item; audited-files table carries the attached sha256; unattached files listed as not provided"}], "deviations": [], "open_risks": [{"risk": "N1 closed escalation list overrides agent-declared triggers and overlaps open_risks/awaiting_human_order", "severity": "MEDIUM", "owner": "cs-agentic-system-architect"}, {"risk": "N2 audited-files hashes cover only attached files and attest staleness, not coverage", "severity": "MEDIUM", "owner": "cs-agentic-system-architect"}, {"risk": "N3 lossless gate relay leaves no artifact; owner cannot detect an omission", "severity": "MEDIUM", "owner": "cs-agent-designer"}, {"risk": "N5 owner_quotes.py passes vacuously on the template quote format or a section 0 with no quote", "severity": "MEDIUM", "owner": "cs-agentic-system-architect"}, {"risk": "N6 snap.py records C-quoted non-ASCII paths as missing in both snapshots, hiding writes", "severity": "MEDIUM", "owner": "cs-tooling-engineer"}], "awaiting_human_order": []}
```