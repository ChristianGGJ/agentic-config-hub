# Handoff (H5) - paradigm-convergence W3: proportional governance

**Writer:** cs-agentic-system-architect. **Date:** 2026-11-08. **State:** W3 CLOSED at its final gate (second presentation, after amendment A-W3-1), owner:
"A y realiza los comits". The commits of section 9 were made on that order.

## 1. Summary

- **Work classes** (`context/spawn-contract.md` 1.5.1 section 11, HUB-ARC-831 and HUB-ARC-833):
  - The classes are S, M, L and IRREVERSIBLE. They are decided by the resume test and the six high-risk items; when unclear, the higher class applies.
  - The class sets the gate, executor, audit depth and "done" for each item, following your decisions D-1 (a), D-2 (b) and D-4.
  - Class S works as follows:
    - an inline manifest is gated by your explicit reply;
    - one delegated child does the work;
    - the parent re-runs the acceptance as the second party;
    - there is no auditor dispatch;
    - the spec has sections 0 to 3.
  - An item the orchestrator owns is never class S.
  - Every irreversible action stays gated per action, whatever its class.
  - A child is spawned only for a named reason.
  - `AGENTS.md` carries the same class S exception.
- **Roles** (HUB-AGT-831 and HUB-AGT-832):
  - the architect proposes a class per item and names a delegation reason;
  - the auditor's depth follows the class;
  - the template carries a Work class row and a Delegation reason row;
  - `workflows/design-ecosystem.md` gives every component a class.
- **Enforcement** (HUB-TLG-831 and HUB-TLG-832):
  - The builder refuses an invalid class, and it refuses an invalid delegation reason.
  - It refuses class S when the spec has gated files, a high-risk item, or no real acceptance command.
  - It refuses IRREVERSIBLE without a gated row or a rollback.
  - Conformance tests prove that a class never lowers the gate on an irreversible step.
  - The stale-rule guard now checks clause text.
  - The friction bench reports `work_classes` per engagement.

## 2. Gate status (owner's words; record: `manifest.md` section 0a)

| Gate | Owner's words | Decision |
|---|---|---|
| W3 order | "Ok haz los comits y comienza W3" | 8 W2 commits; start W3 |
| Gate 3 | "Ok procede con las recomendaciones" | D-1 (a), D-2 (b), D-4 yes, Q-4 yes, Q-5 yes, Q-6 8 dispatches / 650 calls |
| W3 final, first presentation | "A" | amendment A-W3-1 for SEC831-01..05; backward compatibility for specs without a class |
| W3 final, second presentation | "A y realiza los comits" | W3 closed; LOW to the backlog; the 7 commits of section 9 ordered |

## 3. Manifest diff (approved vs delivered)

Delivered: every row of `manifest-w3.md` section 3 plus amendment A-W3-1 (section 7b).

Deviations recorded in section 7a:

- **DV-W3-1:** my spec for HUB-TLG-831 kept specs without a class buildable, against the approved row. You accepted it under A-W3-1.
- **DV-W3-2:** after the 1.5.0 bump, I changed two of my own version-pinned checks.

Also disclosed:

- Before AGT-831, I made three earlier template checks ignore the two new header rows. Before-copies are in `baseline-w3/checks/`.
- I fixed the exact pin in `checks/HUB-ARC-831.py` (before-copy in `baseline-w3b/`).
- I corrected section 0 of the HUB-ARC-832 spec right after its step a ran.

No file was touched outside a scope row.

## 4. Verification results

| Check | Result | Evidence |
|---|---|---|
| `validate_repo.py` | exit 0 | `audits/W3-integration-b.txt` |
| `python -m unittest discover -s tests` | 900 tests OK | same |
| `loop_auditor.py --min-score 90`, 6 agents | exit 0 each | same |
| `hitl_gate_validator.py`, 7 workflow files | PASS each | same |
| `agent_compiler.py --check`, 6 agents | exit 0 each | same |
| script contract `--strict`, 32 files | 0 errors, 0 warnings | same |
| acceptance re-runs W2 and W3, 15 items + `owner_quotes` + `owner_words_check` | exit 0 each | same |
| HUB-SEC-831 | PASS_WITH_RISKS (5 MEDIUM) -> remediated under A-W3-1 | `audits/HUB-SEC-831-verdict.md` |
| HUB-SEC-832 (final) | **PASS**: SEC831-02..05 CONFIRMED-FIXED, SEC831-01 PARTIAL (LOW residual); no CRITICAL, HIGH or MEDIUM; 21 hashes match, 8 `NOT PROVIDED` filled | `audits/HUB-SEC-832-verdict.md`, `audits/HUB-SEC-832-evidence.md` |

## 5. Shared Iteration Ledger

`manifest-w3.md` section 8 (the only copy).

## 6. Budget

| Meter | Used | Cap |
|---|---|---|
| Dispatches | 6 | 8 (gate 3) |
| Tool calls, main thread since the W3 order | 105 at the HUB-SEC-832 return | - |
| Tool calls, children (per evidence file) | 127 | - |
| Total | about 240 with this handoff | 650, warn at 520 |

## 7. Open risks (verbatim in the stored verdicts)

| id | Sev | Risk | Owner |
|---|---|---|---|
| SEC832-01 | LOW | the architect's Workflow 1, success_predicate and red line, four specialist Team Role paragraphs, `context/agent-lanes.md` and `workflows/team-development.md` still send every artifact to the auditor; this errs toward auditing more, and the contract names the one exception | cs-agent-designer; orchestrator |
| SEC832-02 | LOW | the contract's S row does not say that section 7 is added at done | orchestrator |
| SEC832-03, 04 | LOW | DV-W3-1 states a narrower exception than the builder implements; the R1 mitigation in `manifest-w3.md` still credits tests with proving closure | orchestrator |
| SEC832-05 | LOW | the S acceptance check reads only the first line of the block: a leading comment bypasses it, and redirects are falsely refused | cs-tooling-engineer |
| SEC832-06 | LOW | the class S branch has no real-input observation until the first S journey | orchestrator |
| SEC832-07, SEC831-11 | LOW | closure pointer kinds `agent` and `template` are outside the template's list (SEC823-04 class) | orchestrator; cs-agent-designer |
| SEC831-06..10, 12, 13 | LOW | high-risk detection by phrase only; ambiguous class precedence; invariant ids outside `context/`; bench docstring; test name overstated | as in the SEC-831 verdict |
| Q-5 | - | the "lower overhead on S journeys" comparison is recorded at the W4 handoff, after the first S journeys | orchestrator |
| Open question | - | "short briefing" is the builder's normal output (about 333 lines), so S saves the manifest file and the auditor, not the briefing length | owner, at W4 |
| W2 backlog | LOW | `handoff-w2.md` section 7 (SEC822-05..10, SEC823-03..09, SEC824-01..05, ENV004, the unfenced-envelope pattern) | as listed there |

## 8. Items awaiting a human order

- Every commit of section 9, each on its own order. Rollback: `git revert` of that commit.
- The push of `main` (W1 commits 0517a35..375fb72, W2 commits 9c08e97..89ea9da, and any W3 commit).

## 9. Proposed atomic commits (NOT executed - await a per-action human order)

The cuts are by work unit. `validate_repo.py` and the full suite are verified green on the whole set only.

Excluded as not from this engagement:

- `.gemini/compiled_subagents.json`, `evals/README.md`, `evals/prompts/`, `prompts/`
- `documentation/delivery/architect-orchestrator-findings.md`
- `scripts/engine_preflight.py`, `scripts/harness_parity_check.py`
- `tests/fixtures/**`, `tests/test_contract_check.py`, `tests/test_engine_preflight.py`, `tests/test_harness_parity_check.py`
- every other `planning/<engagement>/` folder

1. `docs(context): spawn contract 1.5.1 - work classes, class S without the auditor` - `context/spawn-contract.md`, `AGENTS.md` (HUB-ARC-831, HUB-ARC-833)
2. `feat(agents): classify work items, audit by class, carry the class in the template and the design workflow` - `agents/cs-agentic-system-architect.md`, `agents/cs-agent-security-auditor.md` and their copies under `.claude/agents/` and `.agents/agents/`, `templates/work-item-spec.md`, `workflows/design-ecosystem.md` (HUB-AGT-831, HUB-AGT-832)
3. `feat(skills): the briefing builder enforces the work class, the delegation reason and a real S acceptance command` - `skills/subagent-briefing/scripts/spawn_brief_builder.py`, its copies under `.claude/skills/` and `.agents/skills/`, `tests/test_subagent_briefing.py` (HUB-TLG-831, HUB-TLG-832)
4. `test: a work class never lowers a gate; guard the W2 and W3 clause text` - `tests/test_gate_conformance.py`, `tests/test_stale_rules.py` (HUB-TLG-831)
5. `feat(scripts): the friction bench counts work classes per engagement` - `scripts/friction_bench.py`, `tests/test_friction_bench.py` (HUB-TLG-831)
6. `chore(registration): refresh the hub compile report` - `planning/hub-orchestration/compile-report.json` (ARC-832, ARC-834)
7. `docs(planning): record paradigm-convergence W3` - `planning/paradigm-convergence/**`

## 10. Next (not the default)

W4 needs its own manifest and gate (G4 and G4b). It covers:

- the ecosystem standard (IMP-18 to IMP-20);
- the pilot, with D-6 choosing which ecosystem;
- the first class-S journeys and the S-overhead comparison (Q-5).

The LOW backlog is never the default next step.
