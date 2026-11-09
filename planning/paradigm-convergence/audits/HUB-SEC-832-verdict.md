# HUB-SEC-832: re-audit of amendment A-W3-1 (paradigm-convergence W3)

Auditor: cs-agent-security-auditor. Phase 1, read-only: I used only Read, Grep and Glob and wrote nothing. Work class L, so this is a full adversarial review. Tool calls: 25 of 30.

**Overall: all five MEDIUM findings SEC831-01..05 are resolved and no MEDIUM, HIGH or CRITICAL is left.** Seven LOW findings remain (SEC832-01..07).

**Coverage.**
- **Read on disk:**
  - the HUB-SEC-831 verdict;
  - `context/spawn-contract.md` lines 135-269 (section 7 step 5, verdict items, sections 8-11, the Change Log);
  - `templates/work-item-spec.md` in full;
  - `spawn_brief_builder.py` lines 55-204;
  - `tests/test_subagent_briefing.py` lines 805-899, plus a Grep of its spec fixture headings (lines 61-75);
  - `agents/cs-agentic-system-architect.md` lines 196-270 and 478-491, plus a Grep of every auditor mention;
  - the AGENTS.md Grep (lines 23-24);
  - `manifest-w3.md` in full;
  - specs HUB-ARC-833, HUB-AGT-832, HUB-TLG-832 and HUB-ARC-834 in full;
  - the Work class rows of every W3 spec (Grep);
  - checks HUB-ARC-833.py, HUB-AGT-832.py and HUB-TLG-832.py in full, and HUB-ARC-831.py lines 40-79;
  - ARC-834a-diff.json, ARC-834b-diff.json and HUB-TLG-832-observation.txt;
  - the `spec_sections` key of `briefing-config.hub.json`;
  - Greps of `standards/spec-lifecycle.md` and of the auditor-step wording across `context/`, `agents/cs-*.md`, `workflows/`, `AGENTS.md`, `CLAUDE.md` and `templates/`;
  - `agents/cs-tooling-engineer.md` lines 198-207.
- **From the attachment only:**
  - the diffs against `baseline-w3b/`, which I did not open myself;
  - the integration output (`W3-integration-b.txt`);
  - the parent's evidence for AGT-832 and TLG-832.
- **Not read:** the HUB-AGT-832 and HUB-TLG-832 reports, the RED files (`*-red.txt`), and the HUB-ARC-832 spec body beyond its attached diff.

## 1. Disposition table (SEC831-01..05)

| Finding | Disposition | Evidence |
|---|---|---|
| SEC831-01 (class S exception contradicted where the auditor step is stated) | **PARTIAL. Residual is LOW (SEC832-01).** | Fixed at every place the original finding cited. Contract `:147-155`, step 5 now says: "A class S item is the one exception: it is not sent to the auditor and closes on the parent's re-run of step 4 (section 11, D-4)". The architect's On-return paragraph `:266-267` says "except a class S item, which is not sent and closes on that re-run". `AGENTS.md:23-24` matches. The ground truth (`context/`) now settles which rule binds. HUB-ARC-833 S1 asked for "everywhere the auditor step is stated", and that is not met: several non-ground-truth statements still send every artifact to the auditor. All of them err toward auditing more, which is the safe direction. |
| SEC831-02 (class S spec not buildable as written) | **CONFIRMED-FIXED** | Contract `:238`, template `:17` and `briefing-config.hub.json:79-84` (`spec_sections` = 0, 1, 2, 3) now agree on sections 0 to 3. The test fixture spec has exactly sections 0-3 (`tests/test_subagent_briefing.py:61-75`), and `test_class_s_with_an_acceptance_command_builds` (`:882-885`) builds it as class S. `checks/HUB-TLG-832.py:53-61` builds a phase-4 class S variant of a real spec (exit 0 expected for `real`). "Short briefing" is now defined as the builder's output, so hand-briefing is no longer tempting. One LOW remains (SEC832-02). |
| SEC831-03 (orchestrator-owned item classed S) | **CONFIRMED-FIXED** | Contract `:251-252`: "An item the orchestrator owns is never class S: it has no child to be its second party." Template `:17` says the same. No tool polices it. But the builder refuses parent == role ("an agent does not spawn itself", `spawn_brief_builder.py:148-149`), so such a spec could never be briefed anyway. HUB-ARC-832 `:8` and HUB-ARC-834 `:8` both read "never S, the orchestrator owns it". |
| SEC831-04 (missing Work class row still builds, against gate 3) | **CONFIRMED-FIXED (owner acceptance)** | The owner accepted backward compatibility: the "A" gate quote in each A-W3-1 spec's section 0, and `manifest-w3.md:140` DV-W3-1, which records the deviation. HUB-ARC-832 now has `| Work class | M (...)` (attached diff, r2). Every W3 spec (`specs/HUB-*-83*.md`, 10 files) carries a Work class row (Grep). One LOW remains on the wording of the record (SEC832-03). |
| SEC831-05 (class S acceptance check was a label test; the record claimed closure tests) | **CONFIRMED-FIXED** | The builder (`:92-105`) now requires a fenced block after the label whose first non-blank line is non-empty and has no `<...>`. RED tests cover: label without a block (`:852-855`), an empty block (`:857-860`) and a placeholder (`:862-865`). The template's own placeholder (`:80`, `<one command, ...>`) is refused. The manifest success_predicate (`manifest-w3.md:30`) now says that the closure re-run "is the contract's rule (section 11), not a tool's". Two LOW residuals remain: SEC832-04 (the R1 row) and SEC832-05 (the parse is first-line only). |

## 2. Weakening check

- **The parent's version-pin fix in `checks/HUB-ARC-831.py:64-67` is not weaker.** It requires three things: the frontmatter equals the newest log row, that version is at least 1.5.0, and the `| 1.5.0 |` row is present. This is the same sound form as the ARC-826 fix. It closes SEC831-10.
- **The test helper change in `tests/test_subagent_briefing.py:810, 819-821` is not weaker.**
  - `classed()` now inserts a real `py check.py` block by default.
  - The only fixture that changed meaning is the S builds case. It used to pass with the label alone, and it now needs a real command, which makes it stricter. The label-only case became a RED test (`:852`).
  - The high-risk refusal test (`:841-845`) now carries a valid block. Its refusal can therefore only come from the high-risk rule, which is checked first anyway (`:90-91` comes before `:92`).
  - No test was removed: per the attachment, only the old signature line and the replace line differ, and HUB-TLG-832 A2 asserts `old <= new`.
- **Builder `:92-105`: the label lookup keeps the old semantics** (`find` is used where `in` was), and the new block check only adds refusals. M, L and IRREVERSIBLE are untouched.
- **Contract 1.5.1:** the only removal is "sections 0, 1 and 3", replaced by stricter wording. The 1.5.0 Change Log row is intact.

## 3. Findings

| id | Sev | Item | Where | Finding | Proposed fix | To |
|---|---|---|---|---|---|---|
| SEC832-01 | LOW | AGT-832 / ARC-833 (residual of SEC831-01) | Architect `:487`: "**Verify each return** - `context/spawn-contract.md` section 7, then a verdict from cs-agent-security-auditor per artifact". `:93` success_predicate: "Every component has an auditor PASS". `:202-203`: the red line "Never let a specialist audit their own work", enforced by "audits every artifact". `agents/cs-tooling-engineer.md:203-204`, and in the same words `cs-prompt-engineer.md:189`, `cs-project-planner.md:241` and `cs-agent-designer.md:188`: "re-runs the spec's acceptance command and sends the artifact to the auditor". `context/agent-lanes.md:25`: "Adversarial verdicts on every artifact". `workflows/team-development.md:14, 25, 161`. | HUB-ARC-833 S1 requires the class S exception "everywhere the auditor step is stated". AGT-832's scope allowed only the On-return paragraph, so these statements still send every artifact to the auditor. The architect's own success_predicate cannot be met for an S item without an auditor dispatch. The contract now names "the one exception", so the binding rule is clear and every conflict errs toward auditing more. That is why this is LOW. | Add "except class S (D-4)" to architect Workflow 1 step 5, its success_predicate and the `:202` red line. In the next agent pass, add it to the four specialist Team Role paragraphs, `agent-lanes.md:25` (gated) and team-development.md. Or record these as backlog. | cs-agent-designer; orchestrator (agent-lanes, gated) |
| SEC832-02 | LOW | ARC-833 | Contract `:238`: a class S spec has "sections 0 to 3". `standards/spec-lifecycle.md:12`: at **done**, "section 7 (Closure) is filled", and the final verdict reads every section 7 (`:43`, D-CLOSE-1). | The S minimum does not say whether an S spec also gains section 7 at done. Template `:101` says section 7 is filled "at `done` ... not at issue", which reconciles the two only by inference. An S spec written to the contract's letter cannot reach `done` under the lifecycle standard. Section 7 is also the record of where its knowledge lives, and nothing else holds it for an un-audited S item. | Contract S row: "sections 0 to 3 at issue, section 7 at done". | orchestrator |
| SEC832-03 | LOW | ARC-833 (record of SEC831-04) | `manifest-w3.md:140` DV-W3-1 disposition: "specs issued before contract 1.5.0 keep building without a class". Section 0 of the A-W3-1 specs: "accepting backward compatibility for specs without a class". Builder `:78-80`: `if cell is None: return ""`, for any spec. | The record states a narrower exception than the owner accepted and than the tool implements. No issue date is checked, so a post-1.5.0 spec without a class still builds and skips every class check. There is no current harm: all 10 W3 specs carry a class. | Reword DV-W3-1 to "any spec without a Work class row still builds (owner, A-W3-1)", or make the builder refuse a missing row on specs whose spec-lifecycle version is 1.5.0 or later (needs a manifest row). | orchestrator |
| SEC832-04 | LOW | ARC-833 (residual of SEC831-05) | `manifest-w3.md:117` R1 mitigation: "the conformance tests (S never closes without a second-party run; IRREVERSIBLE always gated)". HUB-ARC-833 A4 (`checks/HUB-ARC-833.py:53-57`) reads only section 1. | The success_predicate was corrected, but the risk register still credits tests with proving closure. That claim backs a HIGH risk, and A-W3-1 says no tool proves it. | Reword R1's mitigation to "the builder refuses S without a real acceptance command; the parent's re-run before closure is a contract rule". | orchestrator |
| SEC832-05 | LOW | TLG-832 | Builder `:97-102`: `FENCE_RE.search(accept, label)`, then only `lines[0]` is tested against `PLACEHOLDER_RE`. | Three gaps: (a) a block whose first line is a comment, such as `# acceptance`, followed by `<one command>` builds; (b) the block may be any fence later in section 3, not the one directly after the label; (c) a real command with redirections (`cmd <in.txt >out.txt`) contains `<...>` and is wrongly refused, which fails safe. Gap (a) needs an author to add the comment, and the template placeholder alone is caught, so this is LOW. Disclosed in spirit by HUB-TLG-832 R1. | Skip comment lines (`#`) when choosing the command line and require the fence to follow the label with only blank lines between. Narrow the placeholder pattern to `<` + text + `>` with no shell-redirect context, or test the whole block for any `<...>` token outside quotes. | cs-tooling-engineer |
| SEC832-06 | LOW | TLG-832 (observation, D-3) | `audits/HUB-TLG-832-observation.txt:2`: "builder on specs/HUB-AGT-832.md: exit=0; lines=333; Work class: M". | The required observation on real input never runs the changed code, because the class S branch is skipped for M. The changed branch is exercised only by the S variants HUB-TLG-832.py derives from HUB-AGT-831 (`:53-61`) and by unit fixtures. The first real S spec will be the first real run. | Record in the ledger that the S branch has no real-input observation until the first S journey, next to the AGT-832 "not yet observed" note. | orchestrator |
| SEC832-07 | LOW | AGT-832 closure (D-CLOSE-1) | `specs/HUB-AGT-832.md:89-90`: pointer kinds `agent` and `template`. Template `:102-103` allows test, validator, `context/`, ADR, or `none` with a reason. | Unsupported pointer kinds, the same defect as SEC831-11. It is acknowledged in the S1 cell ("outside the template's pointer list, SEC823-04 backlog") but not fixed, and AGT-832 is a new spec. | S1: `none`, with the reason that the contract section 7 step 5 row is the durable home, or point to `context/spawn-contract.md` section 7 step 5. S2: `test` (`tests/test_subagent_briefing.py` WorkClassTests). | orchestrator |

## 4. Closures (D-CLOSE-1) and the integration

- **HUB-ARC-833:** supported.
  - S1 is a `context/` pointer: contract `:153-155` and `:251-252`, plus the AGENTS.md bullet. The cell discloses that the clause text is not guarded by a test.
  - S2 is a `context/` pointer: contract S row `:238`, plus WorkClassTests (`:807-899`, which exist) and manifest sections 1 and 7a (both exist).
- **HUB-AGT-832:** unsupported pointer kinds (SEC832-07).
- **HUB-TLG-832:** supported. S1 and S2 are `test` pointers, and the named tests exist (`:852-865`, `:882-885`).
- **HUB-ARC-834:** supported. S1 is a `validator` pointer to `agent_compiler.py --check`. The integration shows `check agents/... exit=0` for all six agents. In ARC-834a and ARC-834b, `extra` and `missing` are empty and `git_unchanged` is true. The touched files match the scope rows, plus the parent's own audit and baseline files.
- **Integration** (from the attachment): green. `validate_repo` exit 0, 900 tests OK, `loop_auditor` exit 0 on all six agents, `hitl_gate_validator` PASS on all seven workflow files, linter 0/0, every W1-W3 check exit 0, `owner_quotes` and `owner_words_check` exit 0.

## 5. Audited files (sha256 copied from the parent's attachment, not computed by me)

| Path | sha256 |
|---|---|
| context/spawn-contract.md | 13a139064d11d628bac16f0d748c069a8451a29a77ee22cdef232418cdfa0661 |
| AGENTS.md | cdd3ccd93bde886f37ed70f7259b28d5714f35fd54c03f5a4ad8e13321487590 |
| planning/paradigm-convergence/specs/HUB-ARC-832.md | d1e77e31bed2f08aef5494624d503670cc1af1fba3a242920fce4016832b697e |
| planning/paradigm-convergence/manifest-w3.md | 684bc0397514cb30f42d3e062977bc4b9602d7251ea0e3060b92df3703a7b2d9 |
| planning/paradigm-convergence/checks/HUB-ARC-831.py | b5c07c88faf0bdec483995caac44fa9495ce67825f50bdc26ae8535e2674436f |
| agents/cs-agentic-system-architect.md | dd3de5ca09a15b4d3334c906505c68f3a02f2f132a75a5e59f6f14802888299a |
| templates/work-item-spec.md | 386d470ba380f1a3c26a6d1f26c7feb915af442f82d0f59b653ccfb59d849bc7 |
| skills/subagent-briefing/scripts/spawn_brief_builder.py | c4f7773dc8c59e4848c26edaeb69dfe063523d4cad0ece28166358531ea0018d |
| tests/test_subagent_briefing.py | b13c268abf1d2270f747085c568d4b3eddb514c676f1d438bea4c21cd4c3ff24 |
| planning/paradigm-convergence/checks/HUB-ARC-833.py | 29b2cc1dbb05df27069132cc82277c26ba91ef6b8134763c89a4380a6f3cbfc8 |
| planning/paradigm-convergence/checks/HUB-AGT-832.py | f050892b6fb392adf8c02a2b7d17b01bb52828509303e1132c05a29f6132a224 |
| planning/paradigm-convergence/checks/HUB-TLG-832.py | 1d7b49c8df16e7ff07c4e0f1a341909b384ee57c329f2deb9a8562c965b8fa12 |
| planning/paradigm-convergence/audits/ARC-834a-diff.json | c517d5d3bbbe66d689c9ebac671ec00adebb016d753e1c2ecd4217ee448f65b5 |
| planning/paradigm-convergence/audits/ARC-834b-diff.json | ecdafc19b16f0f88c619a119b475e6d767a0e3eb25073ad3521b76493e3982fa |
| planning/paradigm-convergence/audits/HUB-TLG-832-observation.txt | 57e715479623fcbb0c56e809a9c88efa4bd10cc3d6f917a8038d23d96c28a2cd |
| planning/paradigm-convergence/specs/HUB-ARC-833.md | c83a6eae90853d898f6825fb8caff2c75493f00d82a6dea69a3b67aa3e6484a6 |
| planning/paradigm-convergence/specs/HUB-AGT-832.md | f71b24393213655a9b0bd1afab7a9d95bd06fe8c558feb71e0bb153e0806ff99 |
| planning/paradigm-convergence/specs/HUB-TLG-832.md | 2ad97c9ab81c23d7110c475e3b5b95e9b91bf38436cc5a32bd4d638f6993d381 |
| planning/paradigm-convergence/specs/HUB-ARC-834.md | 2c8e78e9cc2be7c7be8901c78487af843bfe5a4083be37c65f8b6b27ed2f6cb9 |
| planning/paradigm-convergence/audits/HUB-SEC-831-verdict.md | b93aab606d23085be93afaf9d5f13afac35fb5340480004fff602a96dab9b095 |
| planning/paradigm-convergence/audits/W3-integration-b.txt (ruled on from the attached output) | 702d364a48bbb769114ae519c83da97816465af5d93076faabfaf489ccbe334b |
| skills/subagent-briefing/assets/briefing-config.hub.json | NOT PROVIDED |
| standards/spec-lifecycle.md | NOT PROVIDED |
| agents/cs-tooling-engineer.md | NOT PROVIDED |
| agents/cs-prompt-engineer.md | NOT PROVIDED |
| agents/cs-project-planner.md | NOT PROVIDED |
| agents/cs-agent-designer.md | NOT PROVIDED |
| context/agent-lanes.md | NOT PROVIDED |
| workflows/team-development.md | NOT PROVIDED |

## 6. Verdict per item

Rule: FAIL on any CRITICAL or HIGH; PASS_WITH_RISKS on any MEDIUM; otherwise PASS.

| Item | Verdict | Why |
|---|---|---|
| HUB-ARC-833 | PASS | LOW only (SEC832-02, 03, 04) |
| HUB-AGT-832 | PASS | LOW only (SEC832-01, 07) |
| HUB-TLG-832 | PASS | LOW only (SEC832-05, 06) |
| HUB-ARC-834 | PASS | no finding |
| Parent's change to `checks/HUB-ARC-831.py` | PASS | not weaker; closes SEC831-10 |
| Integration | PASS | all green |

The amendment's target is met: no MEDIUM is left on SEC831-01..05.

VERDICT: PASS

## 7. Open questions

1. **SEC832-01.** Should the remaining "audit every artifact" statements be amended now or backlogged? I rated them LOW because they all err toward auditing more. The owner may still want the architect's own success_predicate and red-line wording aligned before the first S journey.
2. **"Short briefing".** The contract now defines it as the builder's output, but the builder emits the same full briefing for every class (the observation shows 333 lines for an M spec). The cost reduction D-2(b) promised for S therefore comes only from skipping the auditor and the manifest file, not from a shorter brief. Is that what the owner intended? The Q-5 measurement at W4 will show it.
3. I ruled on the `baseline-w3b/` differences from the attached diffs, not from the baseline files.

```json
{"envelope_version": "1.0", "work_item": "HUB-SEC-832", "producer": "cs-agent-security-auditor", "recipient": "cs-agentic-system-architect", "phase_reached": 1, "exit_condition_fired": "success_predicate", "files_written": [], "checks_run": [{"command": "Read planning/paradigm-convergence/audits/HUB-SEC-831-verdict.md", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read context/spawn-contract.md (lines 135-269)", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read skills/subagent-briefing/scripts/spawn_brief_builder.py (lines 55-204)", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read templates/work-item-spec.md", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read agents/cs-agentic-system-architect.md (lines 196-270, 478-491) and Grep auditor mentions", "exit_code": 0, "expected_exit_code": 0}, {"command": "Grep AGENTS.md auditor and class S", "exit_code": 0, "expected_exit_code": 0}, {"command": "Grep context/, agents/cs-*.md, workflows/, AGENTS.md, CLAUDE.md, templates/ for the auditor step", "exit_code": 0, "expected_exit_code": 0}, {"command": "Grep briefing-config.hub.json spec_sections", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read tests/test_subagent_briefing.py (lines 805-899) and Grep spec fixture headings", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read planning/paradigm-convergence/manifest-w3.md", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read specs HUB-ARC-833, HUB-AGT-832, HUB-TLG-832, HUB-ARC-834; Grep Work class rows of every W3 spec", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read checks HUB-ARC-833.py, HUB-AGT-832.py, HUB-TLG-832.py, HUB-ARC-831.py (lines 40-79)", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read audits ARC-834a-diff.json, ARC-834b-diff.json, HUB-TLG-832-observation.txt", "exit_code": 0, "expected_exit_code": 0}, {"command": "Grep standards/spec-lifecycle.md Closure; Read agents/cs-tooling-engineer.md (lines 198-207)", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS", "reason": "only Read, Grep and Glob were used and nothing was written; the parent confirms with its before and after snapshots"}, {"row": "A2", "result": "PASS", "reason": "one envelope; producer, work item and phase 1 as briefed; criteria A1-A3; reads listed under checks_run"}, {"row": "A3", "result": "PASS", "reason": "every finding cites a file and line or a quote and names its item; hashes copied from the attachment; other ruled-on files listed NOT PROVIDED"}], "deviations": [], "open_risks": [{"risk": "SEC832-01: architect Workflow 1 step 5, its success_predicate and red line, the four specialist Team Role paragraphs, agent-lanes.md:25 and team-development.md still send every artifact to the auditor, without the class S exception (errs toward auditing more)", "severity": "LOW", "owner": "cs-agentic-system-architect"}, {"risk": "SEC832-02: contract S row (sections 0 to 3) does not say section 7 is added at done, while spec-lifecycle 1.1.0 requires it", "severity": "LOW", "owner": "cs-agentic-system-architect"}, {"risk": "SEC832-03: DV-W3-1 records backward compatibility only for specs issued before 1.5.0; the builder accepts any spec without a class", "severity": "LOW", "owner": "cs-agentic-system-architect"}, {"risk": "SEC832-04: manifest-w3 R1 mitigation still credits conformance tests with proving S closure", "severity": "LOW", "owner": "cs-agentic-system-architect"}, {"risk": "SEC832-05: the S acceptance parse checks only the first block line (a comment line first bypasses it) and any later fence in section 3; redirects are falsely refused", "severity": "LOW", "owner": "cs-tooling-engineer"}, {"risk": "SEC832-06: the HUB-TLG-832 observation ran on a class M spec, so the changed S branch has no real-input observation", "severity": "LOW", "owner": "cs-agentic-system-architect"}, {"risk": "SEC832-07: HUB-AGT-832 closure rows use pointer kinds agent and template, outside the template's list (D-CLOSE-1)", "severity": "LOW", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}
```