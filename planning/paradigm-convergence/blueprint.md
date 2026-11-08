# Blueprint - paradigm-convergence

**Status:** DRAFT for the owner's review. Phase 2 input: nothing in this document is approved and
nothing in it is implemented. **Writer:** cs-agentic-system-architect (main thread). **Date:**
2026-11-08. **Plane:** hub development (waves W1-W3 and the hub half of W4); the ecosystem pilot of
W4 is a separate product-plane manifest (boundaries B1-B2).

---

## 1. Purpose

Decide how the hub, and the four-pillar ecosystems it generates, should evolve after a review of
Spec-Driven Development (SDD), its published critics and proposed successors, the paradigms that
share the acronym "ODD", and Organic Driven Development as implemented by Gentle-AI. The output is
a target model, a catalog of improvements traced to the paradigm each comes from and the weakness
each fixes, a wave plan with machine-checkable acceptance, and the decisions only the owner can make.

## 2. Verdict

**No paradigm switch.** The hub keeps its spec-anchored skeleton (manifest, work-item specs,
acceptance commands, contracts) and its hard human gate. It changes in four directions:

1. **Proportional** - ceremony scales with risk and resumability, not with habit (from Organic
   Driven Development and the SDD critics).
2. **Intent-faithful** - the owner's words travel verbatim, by reference, from request to verdict
   (from Gentle-AI's paraphrase-loss finding).
3. **Evidence-based** - "done" requires evidence bound to the exact artifact, not a validated shape
   (from Outcome Engineering and the hub's own recorded failures).
4. **Observation-aware** - for anything that runs, "done" includes an observation of it running
   (from Observability-Driven and Eval-Driven Development).

Working name for the resulting model: **Governed Proportional Development (GPD)** (decision D-7).

Why not adopt Organic Driven Development as-is: it is a single-vendor term about four months old,
its quantitative evidence is self-reported with n=1 per arm, it compares itself against Gentle-AI's
own eight-phase SDD rather than SDD in general, and it has no mandatory human gate on the plan
before implementation - the control whose absence produced the hub's P0 in Fase 3.

## 3. Evidence base

Four read-only discovery children, dispatched 2026-11-08, wrote nothing (tracked-file state was
identical before and after every return). Hub-side claims were spot-checked on disk by the parent.

| Item | Scope | Calls | Quality notes |
|---|---|---|---|
| DISCOVERY-SDD-B | SDD state of the art (Spec Kit, Kiro, Tessl, BMAD, OpenSpec), critics, post-SDD proposals, map of the hub | 44 | 6 hub claims verified on disk; BMAD, Tessl 2026 status and Thoughtworks April 2026 blips rest on secondary sources |
| DISCOVERY-ODD-A | Every meaning of "ODD" (Outcome, Observability, Grimm protocol, Operational Design Domain) | 47 | Briefed before the owner clarified the meaning; kept as context for observation and envelope ideas |
| DISCOVERY-ODD-A2 | Organic Driven Development | 33 | Single origin (Gentle-AI); release years inferred; no independent source |
| DISCOVERY-GENTLE-C | Gentle-AI mechanisms, license, mapping to the hub | 45 | 5 hub claims verified on disk; quotes passed through a summarizing fetch tool (~120-char cap), so none is byte-verified |

**Rule for this blueprint:** no external quote may be copied into `context/` or any shipped
artifact until it is re-fetched and verified byte for byte. The raw reports live only in the
session transcript; archiving them is decision D-8.

## 4. Diagnosis: where the hub stands

### 4.1 What is SDD today

The hub is spec-first and spec-anchored per engagement, not spec-as-source (Boeckeler's three
levels). It resembles OpenSpec's change folder more than Tessl.

- 5-Phase Protocol: the approved manifest is a contract; any deviation returns to Phase 2
  (`skills/agentic-system-architect/references/hitl_defensive_architectures.md`).
- Work-item spec with scope, content, acceptance table and an acceptance command
  (`templates/work-item-spec.md`).
- `MANIFEST.md` per ecosystem: no implementation without it (`ecosystems/README.md`, rule 2).
- Contracts H1-H7 verified by `scripts/contract_verifier.py` and `scripts/acceptance_checks.py`.
- An explicit SDD skill: `skills/spec-driven-workflow/` ("NO CODE WITHOUT AN APPROVED SPEC").

### 4.2 What decides "done"

A conformance chain: the parent re-runs the spec's acceptance command (`context/spawn-contract.md`,
`success_predicate`), validator scores (loop_auditor >= 90, hitl_gate_validator PASS, script
linter), the cs-agent-security-auditor verdict, and the human gate. Observed behavior does not take
part: `react_trace_analyzer.py`, the ledger, `workflow_monitor.py` and `evals/` exist as tools but
feed no `success_predicate`.

### 4.3 Failure themes

The hub's recorded weaknesses are internal instances of the external critiques of SDD ("false sense
of control", "specs that rot", "markdown review burden").

| Theme | Recorded instances | Where recorded |
|---|---|---|
| **T1 Text over behavior** | loop_auditor scores vocabulary (bare keywords score 100); contracts validated for shape, not criterion (an H2 scoring 80 committed against a 90 requirement); prose criteria nobody ran (10 of 14 failing in green components); a schema `const true` while escaping was broken; "an envelope that validates proves its shape, not the truth of the work"; unverified contract types passed by default (fixed) | `documentation/delivery/fase-4-HANDOFF.md`; `scripts/contract_verifier.py`; `scripts/acceptance_checks.py`; `context/spawn-contract.md` |
| **T2 Intent loss by paraphrase** | The ledger reformulated criteria more weakly and was audited against the reformulation (DEV-7); the spec is the orchestrator's paraphrase of the owner, and SB15 then preserves that paraphrase verbatim into every briefing | `documentation/delivery/fase-4-HANDOFF.md`; `skills/subagent-briefing/SKILL.md` (SB15) |
| **T3 Uniform ceremony** | Full protocol for every change regardless of size; nobody measures the protocol's own overhead; budgets declared in units nobody meters, so their exit conditions cannot fire | `documentation/delivery/architect-orchestrator-findings.md` |
| **T4 Observation outside "done"** | Traces, evals and monitor never feed the success predicate; no skill eval round exists on disk; the harness-native observation phase closed without its probes (D-40); deployed-ecosystem smoke tests are informal owner actions not recorded as evidence | `evals/README.md`; `planning/harness-native-standards/plan-proposal.md` |
| **T5 No spec lifecycle** | Specs accumulate under `planning/` with no rule for where their durable knowledge goes at closure | `templates/work-item-spec.md` (no closure section) |
| **T6 Gates that cannot pass or are not run** | Unsatisfiable criteria (6/6 FAIL); the runner ignored its own approval gates (fixed); an irreversible step declared no outputs, so "it ran" read as "it integrated" | `documentation/delivery/fase-3-auditoria-premisas.md`; `documentation/delivery/fase-4-HANDOFF.md` |

## 5. Paradigms reviewed and what each contributes

| Paradigm | Source | Take | Leave |
|---|---|---|---|
| GitHub Spec Kit | github/spec-kit `spec-driven.md` | Constitution as a numbered rule set; test-first (tests seen failing before code); no open `[NEEDS CLARIFICATION]` at approval | A branch per spec; one workflow for every size |
| AWS Kiro | kiro.dev/docs/specs | EARS-shaped criteria ("WHEN ... THE SYSTEM SHALL ...") as an optional form for A# rows; requirement-to-task traceability | Turning a bug into 4 stories and 16 criteria |
| Tessl (spec-as-source) | tessl.io | Nothing now | Regenerating code from specs: the same spec produced different code on each run |
| OpenSpec | Thoughtworks Radar (Assess, Apr 2026) | Delta specs per change, merged into a living spec at archive: the model for spec exit (IMP-13) | `openspec validate` checks format only |
| BMAD-METHOD | secondary sources | Self-contained story file (the hub's spec already is) | Role chain for every change |
| Ephemeral specs (Eisele, O'Reilly Radar, 2026-08-17) | oreillyradar.substack.com | At ship, durable knowledge moves into executable artifacts; high-risk changes need evidence not written by the proposer | Nothing |
| Eval-Driven Development / EDDOps | arXiv 2411.13768 and vendor posts | Evals as the spec where output is non-deterministic (prompts, agents); evaluation as a continuous governing function | A score as the definition of done (Goodhart) |
| Observability-Driven Development (Majors) | InfoQ 2019; threadreader 2024-08-12 | "Done" means verified in operation; production traces become eval cases | Vendor-sized tooling |
| Operational Design Domain (SAE J3016, ISO 34503) | ccam.eu; DLR | An explicit operating envelope, signals of leaving it, and a minimal-risk condition (stop, restrict, hand to a human) | Treating it as evidence for agents: only preprints apply it to LLM agents |
| ODD protocol (Grimm et al. 2020) | jasss.org/23/2/7 | A rationale per design element; "patterns" as fitness-for-purpose criteria; for ecosystem documentation | Using it as a development process |
| Outcome Engineering - spx | outcome.engineering; github.com/outcomeeng/spx | Hash-binding of spec and test: a node is stale before any test runs when either changes | The tool itself (1 star); it self-describes as SDD |
| Outcome Engineering - o16g (Ondrejka) | o16g.com/manifesto | "Risk stops the line"; "Audit the outcomes" | A manifesto with no artifacts |
| **Organic Driven Development (Gentle-AI)** | github.com/Gentleman-Programming/gentle-ai (MIT) | Proportionality; the resume test and six high-risk items; verbatim intent with S# by reference; delegation only for a named reason; evidence budget; "findings do not silently expand authorization"; lossless blocking prompts; read-back; testing cardinality; native checking order; required/forbidden clause tests; offline friction benchmark | Engram as a dependency; YOLO/Auto modes; RDD burn; no plan gate; numeric thresholds changed without measurement |

## 6. Invariants (non-negotiable)

Every improvement below is checked against these. An improvement that weakens one is rejected or
redesigned; it is never adopted "with care".

| ID | Invariant | Anchor |
|---|---|---|
| I1 | A hard human gate precedes implementation of medium, large and irreversible work | `AGENTS.md`; 5-Phase Protocol |
| I2 | Nobody audits their own work | `context/spawn-contract.md` section 7 |
| I3 | No agent performs a git write; each one waits for a per-action owner order | spawn-contract S1 |
| I4 | Gates are deterministic, offline and stdlib-only | `CLAUDE.md` C1-C8 |
| I5 | `context/` changes only on a manifest row approved at a gate | `AGENTS.md` |
| I6 | Copy-and-run: no third-party runtime dependency in a skill or ecosystem | `CLAUDE.md` |
| I7 | Repository text is English and ASCII | `CLAUDE.md` C4, C7, C8 |
| I8 | Every irreversible action is gated, whatever its work class | `context/boundaries.md` |

## 7. Target model: Governed Proportional Development

### 7.1 Work classes

The orchestrator proposes a class; the owner confirms it at the gate. When unclear, the higher
class applies. Classification is reassessed after discovery resolves an unknown.

| Class | Test | Artifacts | Gate | Delegation | Audit depth | Done |
|---|---|---|---|---|---|---|
| **S** | Resumable from the original request plus `git diff`; no high-risk item; reversible; inside one lane | Inline manifest (a few lines in chat) with L1 verbatim and the acceptance check | Owner's explicit reply (D-1) | Per D-2 | Passive: deterministic checks (D-4) | Acceptance check re-run by a second party + checks green |
| **M** | Fails the resume test, or names one high-risk item | Spec with L1, S#, A# | Hard gate (I1) | One child per item | Auditor, focused lens | Conformance + verdict bound to sha256 |
| **L** | Several items or several high-risk items | Manifest + specs | Hard gate | Per item, named reason | Full adversarial audit | Conformance + verdict + observation row where the artifact runs |
| **IRREVERSIBLE** | Any irreversible effect | As L, plus rollback | Hard gate before the action, per action | As L | Full adversarial audit | As L, plus proof the effect happened (H7 rule) |

High-risk items (adapted from Gentle-AI's task-size canon): (1) data or irreversible effects;
(2) security; (3) contracts others consume; (4) concurrency; (5) delivery or environment; (6) no
test would catch a regression. File count, command count and todo-list length never decide class.

### 7.2 Intent chain

`L1 (owner's request, verbatim, immutable) -> S# (each requirement quoting the owner) -> A#
(each acceptance row naming the S# it proves) -> dod_rows (each citing its S#) -> verdict (citing
the sha256 of every file it audited)`.

Rules: a child receives a reference to the spec and its S# rows, never a paraphrase; a changed
requirement rewrites only the affected S# and reopens only its items; a failure the owner reports
is reproduced before anyone declares it fixed.

### 7.3 Definition of done (three layers)

1. **Conformance** - the spec's acceptance command, re-run by the parent.
2. **Independent verdict** - the auditor's verdict, bound to the sha256 of what it audited and
   compared by the parent before the ledger is updated.
3. **Observation** (class L and IRREVERSIBLE, for artifacts that run: deployed agents, workflows,
   prompts, ecosystems) - one of: a captured trace that `react_trace_analyzer.py` rates HEALTHY; an
   eval suite at or above its baseline; or the owner's smoke test recorded with the owner's words.
   Which artifacts require it is decision D-3.

### 7.4 Spec lifecycle

`open -> approved -> closed -> exited`. At closure every spec states where its durable knowledge
went (a test, a validator rule, a `context/` row, an ADR) or "none". Exited specs are archived or
purged per decision D-5. The living truth is the executable artifacts and `context/`, not the spec.

### 7.5 Audit depth

Passive (deterministic checks only), focused (auditor with one lens), full (adversarial, all
lenses). The producer never audits itself at any depth (I2). Depth follows class, not size.

### 7.6 Operating envelope for ecosystems

Each generated ecosystem gets a `context/operating-envelope.md`: the conditions it is designed for,
the signals that it has left them, and its minimal-risk condition (stop, report, hand to the
owner). It consolidates boundaries, `escalation_trigger` and the human gate into one readable pack,
and names which observation (7.3) detects leaving the envelope - the gap ISO 34503 leaves open.

### 7.7 Delegation policy

A child is spawned only for a named reason: lane ownership, auditor independence, parallel writers
on disjoint files, exploration beyond the parent's evidence budget, or the long-session context
backstop. Read-only explorers return a bounded summary with `path:line` references, and the parent
spot-checks rather than re-reads.

### 7.8 Measurement

An offline friction benchmark over recorded engagements counts owner prompts, commands to
completion, block classes, dispatches and re-audit rounds, with no composite score. Thresholds for
7.1 and 7.5 are set from the hub's own baseline, never imported.

## 8. Improvement catalog

Owner per `context/agent-lanes.md` section 5; files under `context/` are written by the
orchestrator on a named manifest row. An item spanning two owners is split and sequenced.

| ID | Improvement | Source | Fixes | Target files | Owner | Wave | Decision |
|---|---|---|---|---|---|---|---|
| IMP-01 | `## 0. Original request` (L1 verbatim) and an S# table in the work-item spec | Gentle-AI #1713 | T2 | `templates/work-item-spec.md` | cs-agent-designer | W1 | - |
| IMP-02 | Every A# names its S#; `dod_rows` cite S# | Gentle-AI; Kiro traceability | T1, T2 | `templates/work-item-spec.md`; `context/spawn-contract.md` s8 | designer; orchestrator | W1 | - |
| IMP-03 | Briefings carry L1 and S# by reference; a new auditor check fires when L1 is absent or altered | Gentle-AI PR #1718 | T2 | `skills/subagent-briefing/scripts/**`, `SKILL.md` | cs-tooling-engineer | W1 (after IMP-01) | - |
| IMP-04 | S9 "findings never expand authorization" and a closed list of escalation triggers | Gentle-AI trigger rules | T6 | `context/spawn-contract.md` s5-s6 | orchestrator | W1 | - |
| IMP-05 | Lossless gate relay: options are never summarized, reordered, merged or omitted | Gentle-AI | T2 | `agents/cs-agentic-system-architect.md` | cs-agent-designer | W1 | - |
| IMP-06 | Read-back of every orchestrator write to ledger and specs | Gentle-AI persistence contract | T1 | `agents/cs-agentic-system-architect.md` | cs-agent-designer | W1 | - |
| IMP-07 | Verdict cites sha256 of audited files; parent compares before the ledger update | Gentle-AI RDD subject hash | T1 | `agents/cs-agent-security-auditor.md`; `context/spawn-contract.md` s7 | designer; orchestrator | W1 | - |
| IMP-08 | Testing cardinality: one RED test per requested rule, one regression per touched option, no other cases | Gentle-AI; Spec Kit test-first | T1 | `templates/work-item-spec.md`; `skills/spec-driven-workflow/SKILL.md` | cs-agent-designer | W1 | - |
| IMP-09 | Native checking order: generate and format before verifying; later checks must be byte-neutral | Gentle-AI | T1 | `context/spawn-contract.md` s7 | orchestrator | W1 | - |
| IMP-10 | Required-clause / forbidden-stale-rule test over hub and ecosystem agents, declared "proves text, not compliance" | Gentle-AI drift tests | T1 | `tests/test_stale_rules.py` | cs-tooling-engineer | W1 | - |
| IMP-11 | Proposed commit cuts (work units) listed in `awaiting_human_order`; the owner commits | Gentle-AI work-unit commits | T3 | `agents/cs-agentic-system-architect.md` (Output Contract) | cs-agent-designer | W1 | - |
| IMP-12 | Offline friction benchmark of the protocol, with a baseline from recorded engagements | Gentle-AI `bench/` | T3 | a script under `scripts/` + corpus under `evals/` | cs-tooling-engineer | W2 | - |
| IMP-13 | Spec closure section: destination of durable knowledge; archive/purge rule | Eisele; OpenSpec archive | T5 | `templates/work-item-spec.md`; a standard under `standards/` | designer; orchestrator | W2 | D-5 |
| IMP-14 | Observation row in the success predicate (pilot on the hub's own runnable artifacts) | Observability-/Eval-Driven Dev | T4 | `context/spawn-contract.md`; H5 handoff contract | orchestrator | W2 | D-3 |
| IMP-15 | Work classes S/M/L/IRREVERSIBLE with the resume test and high-risk items | Organic Driven Development | T3 | `context/spawn-contract.md`; architect agent; `workflows/design-ecosystem.md` | orchestrator; designer | W3 | D-1, D-2 |
| IMP-16 | Audit depth tiers | Gentle-AI verifier tiers | T3 | `agents/cs-agent-security-auditor.md`; spawn-contract s7 | designer; orchestrator | W3 | D-4 |
| IMP-17 | Delegation only for a named reason; evidence budget for read-only children; context backstop | Gentle-AI | T3 | architect agent; `skills/subagent-briefing/` | designer; tooling | W3 | D-2 |
| IMP-18 | Operating-envelope pack in every generated ecosystem | Operational Design Domain | T4, T6 | new asset in `skills/agentic-system-architect/assets/`; `ecosystem_scaffolder.py`; `ecosystems/README.md` | designer; tooling; orchestrator | W4 | - |
| IMP-19 | Rationale per design decision and "patterns" as fitness criteria in ecosystem `MANIFEST.md` | Grimm ODD protocol | T5 | `skills/agentic-system-architect/assets/agent-spec-template.md`; manifest template | cs-agent-designer | W4 | - |
| IMP-20 | Propagate IMP-01..17 into the ecosystem standard and scaffolder output | all | T1-T6 | `ecosystems/README.md`; scaffolder assets | orchestrator; designer; tooling | W4 | - |
| IMP-21 | Hash-bound spec/test lock with stale detection before tests run | spx | T1, T5 | `scripts/acceptance_checks.py` | cs-tooling-engineer | BACKLOG | - |
| IMP-22 | Traces to eval datasets for ecosystem prompts and agents | EDDOps | T4 | `skills/agentic-evals-benchmarking/` | cs-agent-designer | BACKLOG | - |

## 9. Rejected

| Item | Reason |
|---|---|
| Engram (MCP memory over SQLite) as a dependency | Breaks I6; only its rules are kept (read-back, preserve conflicts until the owner decides) |
| gentle-shell YOLO and Auto modes | Standing permission for commit, push and PR violates I3 and the no-bypass rule |
| RDD terminal burn of receipts | Destroys evidence the hub keeps verbatim; its useful parts are IMP-05, IMP-07 and IMP-16 |
| Request authorization as the only gate | Violates I1; the P0 of Fase 3 shows the cost |
| Gentle-AI numeric thresholds (3 calls, ~10k tokens, ~150k, ~400 lines) | n=1 evidence and repeated unmeasured changes; the hub sets its own from IMP-12 |
| Spec-as-source regeneration (Tessl) | Non-deterministic output from the same spec |
| ODD protocol as a development process | It is a description standard; its authors warn against rigid waterfall use |

## 10. Wave plan

Plan exit condition: blocking scope is W1-W4; IMP-21 and IMP-22 are backlog and are never offered
as the default next step. The plan closes at the W4 handoff.

| Wave | Items | Gate before | Acceptance (machine-checkable) |
|---|---|---|---|
| **W1 Intent fidelity and gate hygiene** | IMP-01..11 | G1: owner approves the W1 manifest | `python scripts/validate_repo.py` exit 0; `loop_auditor.py --min-score 90` on every changed agent; `python -m unittest discover -s tests` exit 0; the new briefing check fails on a fixture without L1 and passes on one with it; IMP-10 test passes on the tree and fails on a fixture carrying a stale rule; auditor PASS (or accepted PASS_WITH_RISKS) per artifact, verdict bound to sha256 |
| **W2 Measurement** | IMP-12, 13, 14 | G2: owner approves the W2 manifest | Benchmark runs offline with `--help` and `--json`, exit 0; baseline recorded for at least 3 past engagements; fixtures prove every metric can move in both directions; script linter `--strict` clean |
| **W3 Proportional governance** | IMP-15, 16, 17 | G3: owner decides D-1, D-2, D-4 with W2 data | `hitl_gate_validator.py` PASS on every changed workflow; conformance tests prove an IRREVERSIBLE step is always gated and an S item never closes without a second-party acceptance run; benchmark shows lower overhead on S journeys and no fewer gates on IRREVERSIBLE journeys |
| **W4 Ecosystem standard** | IMP-18, 19, 20 (hub); pilot (product plane, separate manifest) | G4: owner approves the hub manifest; G4b: owner chooses the pilot (D-6) and approves its manifest | Scaffolder emits the new packs and its tests pass; `ecosystems/README.md` rules updated; pilot ecosystem passes loop_auditor >= 90 and hitl_gate_validator PASS; `validate_repo.py` exit 0 |

Sequencing constraints: IMP-01 before IMP-03 (one subject, two producers diverge otherwise);
IMP-02 and IMP-07 split into designer and orchestrator items, designer first; W3 does not start
without W2's baseline.

## 11. Budget (proposed, for the owner to set at G1)

Metered from the session transcript plus each dispatch's `num_turns`; warning at 80%; the team
halts on exhaustion.

| Wave | Dispatches | Tool calls (main thread + child turns) |
|---|---|---|
| W1 | 16 (11 producer, 5 audit batches) | 900 |
| W2 | 6 | 450 |
| W3 | 10 | 650 |
| W4 hub | 8 | 550 |

Discovery already spent: 4 dispatches, 169 child tool calls, about 15 main-thread calls.

## 12. Risks

| ID | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Organic Driven Development evidence is single-source and n=1 | HIGH | Adopt mechanisms, not thresholds; decide W3 from the hub's own baseline | orchestrator |
| R2 | Class S weakens I1 or I2 if adopted naively | HIGH | Owner decisions D-1, D-2, D-4 at G3; IRREVERSIBLE always gated (I8); conformance test in W3 | owner |
| R3 | Observation metrics invite Goodhart behavior | MEDIUM | Observation is a third layer, never a replacement for conformance and verdict | orchestrator |
| R4 | External quotes are not byte-verified | MEDIUM | Re-fetch before any quote enters a shipped artifact (section 3 rule) | orchestrator |
| R5 | MIT notice and trademarks of Gentle-AI | LOW | Rewrite in the hub's voice; cite the source in Change Logs; never imply endorsement | designer |
| R6 | Counted invariants (README counts, skill counts) break on edits | MEDIUM | Each W item re-runs `validate_repo.py` and the docs generator check | tooling |
| R7 | Parallel producers of one subject diverge (spec template vs briefing builder) | MEDIUM | Sequencing constraints in section 10 | orchestrator |
| R8 | Rule churn without measurement (Gentle-AI's own failure mode) | MEDIUM | Thresholds change only with a benchmark delta recorded in the ledger | orchestrator |

## 13. Decisions for the owner

| ID | Decision | Options | Needed at |
|---|---|---|---|
| D-1 | Gate for class S | (a) explicit reply to an inline manifest in chat; (b) a manifest file as today | G3 |
| D-2 | Who executes class S work | (a) the owner runs the owning specialist as the main thread, no spawn; (b) the orchestrator still delegates; (c) the orchestrator works inline (requires a lane change in `context/agent-lanes.md`) | G3 |
| D-3 | Which artifacts require an observation row | agents, workflows, prompts, deployed ecosystems - any subset | G2 |
| D-4 | Passive audit tier by deterministic checks only | yes / no (auditor always) | G3 |
| D-5 | Exited specs | archive in place / git-ignore and purge (as consede-erp does, unverified on disk) / keep | G2 |
| D-6 | Pilot ecosystem for W4 | e.g. the next consede-erp engagement, godot-game-team, or a new one | G4b |
| D-7 | Name of the model | "Governed Proportional Development" or another | G1 |
| D-8 | Archive the four raw discovery reports under `planning/paradigm-convergence/audits/` | yes / no | G1 |

## 14. Sources

| Source | Date | Supports |
|---|---|---|
| martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html (Boeckeler) | 2025-10-15 | SDD levels and critiques |
| github.com/github/spec-kit `spec-driven.md` | fetched 2026-11-08 | Spec Kit artifacts and Article III |
| kiro.dev/docs/specs | 2026-10-15 | Kiro workflow, EARS |
| marmelab.com/blog/2025/11/12/spec-driven-development-waterfall-strikes-back.html (Zaninotto) | 2025-11-12 | Waterfall and volume critique |
| thoughtworks.com/radar (SDD, Spec Kit, OpenSpec) | Nov 2025, Apr 2026 | Assess ring; instruction bloat and context rot (search-summary only) |
| oreillyradar.substack.com/p/when-ai-writes-the-code-specifications (Eisele) | 2026-08-17 | Ephemeral specs, exit strategy |
| arxiv.org/abs/2411.13768 (EDDOps) | 2024-11-21 / 2025-11-17 | Evaluation as a continuous governing function |
| infoq.com/articles/observability-driven-development | 2019-01-31 | Observability-Driven Development origin |
| jasss.org/23/2/7.html (Grimm et al.) | 2020-03-31 | ODD protocol |
| ccam.eu (ISO 34503) | ~2023 | Operational Design Domain scope and exclusions |
| outcome.engineering; github.com/outcomeeng/spx | fetched 2026-11-08 | Hash-bound spec/test lock |
| o16g.com/manifesto (Ondrejka) | living document | Outcome Engineering principles |
| github.com/Gentleman-Programming/gentle-ai (README, LICENSE, docs/usage.md, docs/intended-usage.md, docs/trigger-rules.md, docs/review-integration.md, odd/tasks/task-size-canon.md, internal/assets tests, bench/) | fetched 2026-11-08 (main) | Organic Driven Development mechanisms; MIT license |
| github.com/Gentleman-Programming/gentle-shell issues #1713, #1494 | 2026-10-03; 2026-09-27 (open) | Paraphrase loss; delegation overhead |

## 15. Change Log

| Version | Date | Change | Author |
|---|---|---|---|
| 0.1.0 | 2026-11-08 | Initial draft from discovery items SDD-B, ODD-A, ODD-A2 and GENTLE-C | cs-agentic-system-architect |
