# Ecosystem Standard

What every four-pillar ecosystem the hub generates must carry, so that it governs its own work the
way the hub governs itself: the owner's words travel verbatim, the protocol's cost follows the work's
risk, "done" rests on evidence, and the ecosystem knows when it has left the conditions it was designed
for. `skills/agentic-system-architect/scripts/ecosystem_scaffolder.py` emits every file below; the
gates of the last section verify the result.

## 1. Layouts

Two layouts are in use. The packs of this standard live under `context/` in both, so they apply to
either without change.

| Layout | Root | Used by | Documented in |
|---|---|---|---|
| v1 (product plane of the hub) | `ecosystems/<project-name>/` | ecosystems kept in this repository, and new scaffolds | `ecosystems/README.md` |
| harness-native | `agentic/` in the product repository, beside `AGENTS.md` and the compiled agents | the deployed ecosystems (consede-erp, godot-estrato) | `planning/harness-native-standards/` (not yet promoted; see section 7) |

## 2. Required files

| File | Must contain | Template in `skills/agentic-system-architect/assets/` |
|---|---|---|
| `MANIFEST.md` | `status` frontmatter (`draft`, `gated`, `delivered`); section 0 with the owner's request verbatim; the component inventory with one work class and the S# it serves per row; a rationale per design decision; the patterns that judge fitness for purpose; the budget; the rollback; the owner's words of record | `ecosystem-manifest-template.md` |
| `HANDOFF.md` | the handoff in the hub's order: summary, gate status with the owner's words, manifest diff, verification results, ledger, budget, open risks, observation, items awaiting a human order, proposed commit cuts (never executed by an agent) | `ecosystem-handoff-template.md` |
| `context/operating-envelope.md` | the conditions the ecosystem is designed for; the signals that it has left them, each with the observation that detects it; its minimal-risk condition (stop, report, hand to the owner); one place that ties boundaries, `escalation_trigger` and the human gate together | `operating-envelope-template.md` |
| `context/work-classes.md` | the work classes, the resume test, the six high-risk items, the intent chain and the three-layer definition of done, as rules the ecosystem's own orchestrator applies | `work-classes-pack-template.md` |

The other files the scaffolder emits (`README.md`, `context/README.md`, `context/architecture.md`,
`context/boundaries.md`, `context/glossary.md`, one example skill, agent and workflow) are unchanged by
this standard.

## 3. Intent chain

`L1 -> S# -> A# -> dod_rows -> verdict`. L1 is the owner's request, quoted verbatim and never edited.
Each S# quotes the owner's words it derives from. Each A# acceptance row names the S# it proves; each
`dod_rows` entry of a return envelope cites its S#; a verdict cites the sha256 of every file it audited.
A child receives a reference to the spec and its S# rows, never a paraphrase. A changed requirement is a
new dated quote, not an edit of the old one.

## 4. Work classes

The orchestrator proposes a class per item; the owner confirms it at the gate; when unclear, the higher
class applies. Discovery may raise a class; it never lowers one without the owner. The ecosystem's copy is portable: it restates the hub's rule
(`context/spawn-contract.md` section 11) in the ecosystem's own `context/work-classes.md`, with no
reference back into the hub.

| Class | Test | Gate | Audit depth |
|---|---|---|---|
| **S** | Passes the resume test, reversible, one lane, no high-risk item | The owner's explicit reply to an inline manifest, recorded in the words of record | Passive: deterministic checks and a second party's re-run of the acceptance |
| **M** | Fails the resume test, or names one high-risk item | A hard gate on the manifest | The auditor, one lens |
| **L** | Several items, or several high-risk items | A hard gate on the manifest | The auditor, full review |
| **IRREVERSIBLE** | Any irreversible effect | A hard gate before each irreversible action | The auditor, full review, plus a rollback per action |

The six high-risk items: data or irreversible effects; security; contracts others consume; concurrency;
delivery or environment; no test would catch a regression. Every irreversible action is gated per
action whatever the class, and nobody audits their own work. An item the orchestrator owns is never
class S: it has no child to be its second party.

## 5. Definition of done (three layers)

1. **Conformance** - the spec's acceptance command, re-run by the parent.
2. **Independent verdict** - the auditor's verdict, bound to the sha256 of what it audited (not
   required for class S).
3. **Observation** - for class L and IRREVERSIBLE work on an artifact that runs: a captured trace the
   trace analyzer rates HEALTHY, an eval at or above its baseline, or the owner's smoke test recorded
   with the owner's words. The operating envelope names which observation detects leaving it.

## 6. Spec lifecycle

Specs follow `standards/spec-lifecycle.md`: `open -> approved -> done -> closed -> exited`. Section 7
of every spec says where each requirement's durable knowledge lives. An ecosystem may purge an exited
spec only when every closure row points to a durable home or states why none is needed.

## 7. Gates and the next engagement

Every ecosystem passes the hub's gates: each agent scores `loop_auditor.py --min-score 90`, and each
workflow passes `hitl_gate_validator.py` (read its `--json` result: the exit code is 0 even on FAIL).

The harness-native layout is in use but its standard has not been promoted into `standards/` (decision
D-29 of harness-native-standards). Promoting it, and teaching the scaffolder to emit `agentic/`, is the
next engagement for this standard. It is recorded here so it is not lost, and it is never the default
next step: it starts only on the owner's order.

## 8. Upstream Pre-Development Modes

To close the planning and domain-modeling gap before execution ecosystems run code generation,
`skills/agentic-system-architect/scripts/ecosystem_scaffolder.py` supports three portable scaffold
modes selected by `--mode`:

| Mode | Intended Use | Additional Portable Files Emitted |
|---|---|---|
| `standard` *(default)* | Baseline four-pillar execution ecosystem (12 files; unchanged) | None |
| `pre-dev-studio` | Standalone Pre-Dev design studio emitting validated Design Packages (`DP-*`) and bridge handoffs | `context/predev-charter.md`, `agents/solution-designer.md`, `workflows/idea-to-design-package.md`, `design/README.md` |
| `pre-dev-pack` | Embedded Pre-Dev pack attached to an existing delivery ecosystem for per-story functional shaping | `context/predev-charter.md`, `agents/business-analyst-agent.md`, `workflows/pre-us-design-loop.md`, `design/README.md` |

All upstream Pre-Dev modes obey four portability and governance invariants:

1. **Zero hub back-references:** Emitted files restate Pre-Dev rules inside the ecosystem (`context/predev-charter.md`, `design/README.md`) with zero links or imports pointing outside the ecosystem root (`../../`).
2. **Boundary `AGENT-SPEC-BOUNDARY`:** Pre-Dev roles produce Design Packages (`DP-*`), domain models, FSM specs, API/event/UX contracts, and read-only bridge artifacts, never downstream execution work-item specs (`agentic/specs/` or `planning/<engagement>/specs/`).
3. **Traceable `AI-DoR` & spike hygiene:** Non-trivial design artifacts resolve all `BLOCKING` hot spots (`POR_DEFINIR`), separate business PBI drafts from technical tokens (`PBI_TECH_LEAK`), keep throwaway `EXP-SPIKE` code inside OS temp or an explicitly spec-granted git-ignored scratch path, and discard spike code (`code_discarded: true`) before downstream delivery.
4. **Gate compatibility:** Every generated Pre-Dev agent scores `>= 90` (`HARDENED`) on `loop_auditor.py`, and every generated Pre-Dev workflow passes `hitl_gate_validator.py --json` (`"result": "PASS"`, zero CRITICAL/HIGH violations under R1-R6).

## Change Log

| Version | Date | Change | Author |
|---|---|---|---|
| 1.1.0 | 2026-12-07 | Add Section 8 (Upstream Pre-Development Modes: `standard`, `pre-dev-studio`, `pre-dev-pack`, `AGENT-SPEC-BOUNDARY`, portable `AI-DoR` & gate requirements) (`upstream-ai-standard` W3 `HUB-ARC-931`). | cs-agentic-system-architect |
|---|---|---|---|
| 1.0.0 | 2026-11-09 | Initial standard: required files and packs, both layouts, intent chain, work classes, three-layer done, spec lifecycle, the harness-native promotion recorded as the next engagement (paradigm-convergence W4, HUB-ARC-841; blueprint IMP-18, IMP-20; decision D-9 (c)). | ChristianGGJ |
| 1.0.1 | 2026-11-09 | Section 4: discovery never lowers a class without the owner; the class S gate reply is recorded in the words of record; an item the orchestrator owns is never class S (paradigm-convergence W4 amendment A-W4-1, HUB-ARC-843; finding SEC841-08). | ChristianGGJ |
