# Phase 3 Audit: Premise and Implementation Review of Phase 2

**Role:** Universal Agentic System Architect (`agents/cs-agentic-system-architect.md`)
**Scope:** Hub-development plane. The Phase 2 delivery (27 artifacts) and the three
specification documents it was built from.
**Audit date:** 2026-09-18
**Status:** DISCOVERY complete. Findings below are evidence-backed and reproducible.
**Out of scope:** `ecosystems/` (product plane). Planes are never mixed in one engagement.

---

## 1. Executive Summary

Phase 2 closed with a self-issued verdict of `H4 PASS, score 100/100, 0 open defects`.
This audit does not dispute the engineering effort, which is substantial and in several
respects verifiably correct. It disputes the certification.

The finding that orders all others: **the repository's central safety guarantee is
validated on paper and discarded at runtime.** Across the 6 executable workflows,
**11 steps declare `requires_approval: true`**, guarding **8 steps marked
`irreversible: true`**. `hitl_gate_validator.py` validates them and returns PASS.
`scripts/workflow_runner.py`, the engine that executes those workflows, never reads
the field.

This is not an implementation slip. It is inherited from the specification: across 1,376
lines of Phase 2 specification, `HUMAN GATE` appears once and the canonical 5-Phase
Protocol appears zero times. The master state machine (central spec, section 5) routes a
PASS verdict directly to `Commit Atomico ACID` with no human in the path. Phase 2
replaced the human gate with an automated auditor.

Every other significant finding in this report is a symptom of that one substitution.

---

## 2. Method

Read-only verification against disk. No files were modified during discovery. Every
finding below states the command that produces it.

Claims about the Anthropic API were checked against the bundled authoritative reference
(the `claude-api` skill), not from model memory. Claims about Google Gemini and
Antigravity could not be checked against any authority available in this repository;
they are reported as unverifiable, not as wrong.

---

## 3. What Holds Up

These were tested and passed. They are not re-litigated in later waves.

| Check | Result |
|---|---|
| SHA-256 of the 25 artifacts carrying a declared hash | 25/25 match. The chain of custody is real. |
| `python -m unittest discover -s tests` | 3/3 PASS in 0.53s |
| `loop_auditor.py` on 5 source agents + 5 compiled agents | 10/10 score 100, grade HARDENED |
| `validate_repo.py` on all workflows | PASS, 0 violations |
| Third-party imports in Phase 2 Python | Zero. Standard library only, as claimed. |
| Outbound network or LLM calls in Phase 2 Python | Zero. |
| Python 3.8 syntax compatibility (PEP 585 / PEP 604 scan) | Clean |
| Source-to-compiled agent fidelity | Uniform +15 line delta, no source content lost |
| Claude model catalog (IDs, context windows, pricing) | Correct, including `claude-mythos-5-1` |

The model catalog deserves specific credit: `claude-opus-5` (1M, $5/$25, fast $10/$50),
`claude-sonnet-5` (1M, $2/$10), `claude-haiku-4-5` (200K, $1/$5) and `claude-fable-5-1`
(1M, $10/$50) all verify against the authoritative reference.

---

## 4. Premise Findings

### P1 - The architecture has no human gate (P0)

The repository's Key Principle 5 is "Gates before execution - human approval happens
before irreversible work, never after". Phase 2 does not implement it and does not
specify it.

```
grep -icE "human.gate|human_gate" documentation/delivery/fase-2-*.md
  orquestacion-logica-central : 1
  especificaciones-claude     : 0
  especificaciones-gemini     : 0

grep -icE "5-phase|DISCOVERY" documentation/delivery/fase-2-orquestacion-logica-central.md
  0

grep -icE "gate|approv|pause|hitl|input|confirm|interrupt" scripts/workflow_runner.py
  0
```

The runner parses `depends_on`, `steps`, `agent`, `score`, `verdict`. It does not parse
`requires_approval`. Meanwhile the 6 executable workflows declare 11 active gates
(`team-development.md` alone carries 2: `manifest-gate` and `integrate`, the latter
guarding an `irreversible: true` step whose rollback is "git revert the integration
commit"), and `hitl_gate_validator.py` enforces their presence (5 internal references).

The ledger schema confirms this at the structural level. `execution_ledger.state` is
constrained to `PENDING, DISPATCHED, RUNNING, STAGED, AUDITING, SUCCEEDED, FAILED,
ESCALATED`. There is no state meaning "waiting for a human". `ESCALATED` exists, so the
path to a human on **failure** is modelled; the path to a human for **approval** is not
representable at all.

**Consequence:** any workflow certified PASS by the HITL validator will execute
unattended straight through its own approval gates. The guarantee is decorative.

**The gate is not ignored - it is inverted.** Wave 1 discovery established something
stronger than omission. The runner compiles gate steps into autonomous agent dispatches:

```bash
python scripts/workflow_runner.py --workflow workflows/team-development.md \
  --completed discovery,component-inventory --harness claude-code
```

emits a script that creates a worktree for `manifest-gate` and runs
`claude --agent cs-agent-designer -p "..."`, where the prompt body is the gate's own
text: "HUMAN GATE: hard stop. The human-reviewer approves, edits, or rejects the H1
Component Inventory...". The step whose purpose is to stop for a person is dispatched to
an agent - and to a **producer** agent, which is thereby asked to approve the manifest
governing its own work. The Red Line is not merely violated in process; it is compiled
into the dispatch path.

**Ruling (2026-09-18, project owner):** this is a defect. The runner must stop.
**Wave 1 delivered** the governance specification and conformance suite that close it:
`documentation/delivery/fase-3-wave-1-gate-governance.md` and
`tests/test_gate_conformance.py`.

### P2 - Deprecated thinking configuration presented as canonical (P0)

Claude spec section 4.1 prescribes `thinking: {"type": "enabled", "budget_tokens": N}`.

Authoritative reference: `budget_tokens` is **removed and returns HTTP 400** on Fable
5/5.1, Opus 5, Opus 4.8/4.7 and Sonnet 5. The current configuration is
`thinking: {"type": "adaptive"}`, with depth controlled by `output_config.effort`
(`low` through `max`). Effort does not appear anywhere in the Phase 2 specifications.

### P3 - The prescribed fix is now the bug (P0)

Section 4.1 mandates, as step 2 of its production-grade solution pattern:
"Fijar temperature 1.0 (la API de Anthropic prohibe cualquier otro valor cuando thinking
esta activo)."

Authoritative reference: `temperature`, `top_p` and `top_k` are **removed and return
HTTP 400** on every current model (Fable 5/5.1, Opus 5, Opus 4.8/4.7, Sonnet 5). Sending
`temperature: 1.0` is now itself a request error. The mandatory remediation the spec
prescribes would break every call it governs.

The surrounding diagnosis (constrained decoding vs. thinking-first-token) describes
Claude 3.7 behaviour. The conclusion it reaches - use `tool_choice: auto` - remains
correct on current models, but for a different reason and with different scope: forced
tool use returns 400 on Fable 5.1 and Mythos 5.1 as a model property, not as a thinking
interaction.

### P4 - The zero-dependency guarantee is contradicted by the spec's own config (P1)

The handoff headline is "Garantia Cero Dependencias: no se requiere ninguna instalacion
de paquetes externos via pip o npm". The Claude spec canonical
`claude_desktop_config.json` (section 7.4) requires both:

- `npx -y @modelcontextprotocol/server-filesystem` (npm)
- `py -m mcp_server_sqlite` (pip)

The second is also redundant: this repository already ships `sqlite_ledger_server.py`,
a stdlib read-only WAL server that covers the same need.

### P5 - Fabricated metrics presented as measurement (P1)

Claude spec section 6.1 is titled "Analisis Empirico" and reports topological dependency
resolution accuracy of 99.8%, mean latency of 3.8s-5.2s, and thinking-budget sweet spots.
Gemini spec section 3.1 reports sequential-bias susceptibility per model ("<2%", "~75%",
">80%").

No experiment, dataset, harness or eval exists in this repository that could produce any
of these numbers. `evals/` was not used. In a repository whose first principle is
"Algorithm over AI - deterministic analysis beats LLM calls", shipping invented figures
as measurement contradicts the house standard directly.

These numbers must be removed, relabelled as untested hypotheses with that word attached,
or actually measured.

### P6 - Unverifiable root-cause mechanism carried into production code (P1)

Claude spec section 5.1 states that Claude Code creates worktrees using `os.symlink`,
triggering `[WinError 1314]` on Windows NTFS, and builds the `shutil.copytree` mitigation
on that diagnosis.

`os.symlink` is a Python API. Claude Code is not a Python application. The stated
mechanism cannot be confirmed from anything available here, and `team_dispatcher.py`
carries the defense in production on the strength of it.

The mitigation may well be correct and harmless. The diagnosis is unsourced. Wave 3 must
either cite evidence or restate it as a defensive measure of unknown necessity.

### P7 - Stale and scrambled prompt-caching figures (P1)

Claude spec section 7.5 claims Project Knowledge uses ephemeral cache breakpoints with a
5-minute TTL, reducing latency by 90% and saving 75% on input token cost.

The current default prompt-cache TTL is 1 hour; 5 minutes applies in usage overage. The
percentages are transposed: roughly 90% is the **cost** reduction on cached input tokens
(e.g. Opus 5 cache read $0.50 vs input $5.00), not a latency figure, and 75% corresponds
to nothing measured.

### P8 - Lane B premises are structurally unauditable (P2)

The Gemini and Antigravity specification asserts model names, context windows, pricing,
`thought_signature` lifecycle rules and `Workspace: "branch"` semantics, with no source
citation and no date. None can be checked against any authority in this repository.

This is an asymmetry, not an accusation: Lane A was auditable and turned out to be partly
stale, which is precisely why Lane B needs the same footing. Every external claim needs a
cited source and a retrieval date so it can be re-verified later.

### P9 - Portability violations and internal contradiction (P2)

- The canonical MCP config hardcodes `C:\Users\Chris\...` absolute paths, in a repository
  whose core premise is copy-and-run portability.
- Section 5.3 specifies `claude -p ... --output-format json`; the section 7.4 diagram
  specifies `claude -p ... --bare`. The same document prescribes two different headless
  invocations.

---

## 5. Implementation Findings

These are real, but they are downstream of section 4. Ordered by severity.

| # | Sev | Finding | Evidence |
|---|---|---|---|
| F1 | P0 | `validate_repo.py` compiles the Phase 2 tools but **validates nothing about them**. Its only Python check is `py_compile` - a syntax parse. None of the four script rules CLAUDE.md mandates (stdlib-only, `--help`, `--json`, ASCII-safe stdout, no network) is checked anywhere in the repository, for any script. `mcp_servers/` and `tests/` are outside its surface entirely. Its PASS is a false green: it reports success on files it only parsed. *(Corrected 2026-09-18 during Wave 4 discovery: this finding originally read "covers 0% of the Phase 2 surface", inferred from a name-grep. The validator globs `scripts/*.py`, so it does reach the 5 new tools - 97 files compile in total. The defect is the absence of contract validation, not the absence of the files.)* | `validate_repo.py --json` lists 5 Phase 2 tools compiled, `mcp_servers`/`tests` absent; no contract check exists |
| F2 | P0 | Non-ASCII in stdout under cp1252 - this machine's piped stdout encoding - splits into two outcomes. Characters **outside** cp1252 raise `UnicodeEncodeError` and kill the process: `workflow_monitor.py:397` emitted U+26A1, breaking CI, redirection and subprocess capture. Characters **inside** cp1252 (accented Latin, U+2022) encode without error but render as mojibake, corrupting tool output and any log built from it. *(Refined 2026-09-18 during Wave 5 discovery: this finding originally described all non-ASCII as crashing. Only the outside-cp1252 subset does. The remediation is unchanged - both outcomes are defects in tool output - but the severity claim was too broad.)* | Reproduced both: U+26A1 raises, U+00E1 and U+2022 encode to mojibake |
| F3 | P1 | All 5 new tools lack the mandatory `--json` flag required by CLAUDE.md script rule 3. | 5/5 missing |
| F4 | P1 | The compiler silently drops the required `domain:` frontmatter field. | 0 occurrences across 5 compiled agents |
| F5 | P1 | The injected `<system_policy>` forbids visible prose outside typed JSON or tool calls, making a Phase 3 HUMAN GATE dialogue impossible. `loop_auditor.py` scores it 100 regardless - the rubric cannot see assets. | `.claude/agents/cs-prompt-engineer.md:9-17` |
| F6 | P1 | `deliverable_compiler.py:310` emits HTML importing Mermaid from a CDN. The compiler is stdlib; its output is not offline. | Line 310 |
| F7 | P2 | `.workflow_state.db` and its `-wal` / `-shm` sidecars are not gitignored. `paper_portfolio.json` is trading-ecosystem runtime state leaking into the hub root (product plane writing into the development plane). | `git check-ignore` |
| F8 | P2 | CLAUDE.md omits `mcp_servers/`, `tests/` and `deliverables/` from its navigation map, and still claims "No build system or test frameworks" while `tests/` exists. | nav map vs directory listing |
| F9 | P2 | Repository standard is English and ASCII; the whole Phase 2 delivery is Spanish with non-ASCII, including injected agent policy. Ruling 2026-09-18: **English + ASCII everywhere, no exception.** | 345 non-ASCII characters in `.gemini/` alone |
| F10 | P2 | `workflow_monitor.py --web` binds a local HTTP server; the script standard says "no network calls" without distinguishing a bind from an outbound call. Needs an explicit clause. | `workflow_monitor.py:372` |
| F11 | P3 | The compiler hardcodes a pinned model ID, staling every compiled agent when the model family moves. | `agent_compiler.py` |

---

## 6. Root Cause

One substitution produced the pattern:

```
Phase 2 replaced the HUMAN GATE with an automated auditor
   |
   +-- P1  the runner never implements the gates the validator certifies
   +-- F1  the gate that would have caught this covers none of the new surface
   +-- F5  agents are forbidden the prose a human gate dialogue requires
   +-- the H4 PASS 100/100 verdict is signed by the system that produced the work
```

The repository already names this failure mode. `agents/cs-agentic-system-architect.md`
lists as a Red Line: "Never let a specialist audit their own work." Phase 2 did.

---

## 7. Remediation Waves

Premises first, implementations last. Each wave ends at a human gate with
machine-checkable evidence. No wave starts before the previous one is green.

| Wave | Plane | Objective | Closes |
|---|---|---|---|
| 1 | Premise | Restore governance. Specify where the HUMAN GATE lives in the BSP model; reconcile the section 5 FSM with the 5-Phase Protocol; design gate pause and resume over the WAL ledger. | P1 |
| 2 | Premise | De-stale the API specification. Correct thinking, temperature and tool_choice to the current contract; correct cache TTL and figures; require a cited source and date for every external claim. | P2 P3 P7 |
| 3 | Premise | Resolve internal contradictions. Zero-dependency claim vs. npm/pip config; hardcoded paths; the `--bare` conflict; remove or relabel the fabricated metrics. | P4 P5 P6 P9 |
| 4 | Impl. | Make the code auditable. Extend `validate_repo.py` to the Phase 2 surface and add `script_contract_linter.py` (ASCII stdout, `--json`, stdlib, py3.8 compile). | F1 F2 F3 |
| 5 | Impl. | Align runtime with the corrected premise. Implement gates in `workflow_runner.py`; compiler contract integrity; offline deliverables. | F4 F5 F6 F11 |
| 6 | Impl. | Hygiene and documentary truth. `.gitignore` and ledger ruling; `paper_portfolio.json`; CLAUDE.md; English and ASCII normalization. | F7 F8 F10 F9 |

### Audit exit conditions

`max_iterations` 3 remediation cycles per wave, then escalate. `no_progress` a wave
closing zero findings halts the audit. `budget` declared per wave before it opens.
`success_predicate` the wave gate is green with attached evidence. `oscillation` a finding
bouncing twice between waves goes to the human. `escalation_trigger` any finding requiring
an architecture change rather than a code change.

### Wave 1 design direction

The gate mechanism must survive process death, because the runner already persists to a
WAL ledger and supports `--resume`. The natural design is therefore not a blocking
`input()` prompt but a ledger state:

- The runner reads `requires_approval` on each step.
- On reaching a gated step it writes a pending-approval row to `execution_ledger` and
  exits cleanly, rather than blocking a headless process forever.
- A human approves out of band; `--resume` picks up from the approved gate.
- `workflow_monitor.py` surfaces pending gates, which is what a dashboard is for.

This keeps headless operation intact while making the gate real, and it reuses the
transactional machinery Phase 2 already built. It is a direction, not a decision: Wave 1
opens with its own manifest and human gate.

---

## 8. Reproducing This Audit

```bash
python -m unittest discover -s tests -v
python scripts/validate_repo.py
python skills/agentic-system-architect/scripts/loop_auditor.py agents/cs-agentic-system-architect.md --json
grep -icE "gate|approv|pause|hitl|confirm" scripts/workflow_runner.py
grep -c "requires_approval" workflows/team-development.md
```

---

**Audit status:** DISCOVERY complete, MANIFEST presented, awaiting wave-by-wave approval.
**Nothing in this repository was modified by this audit beyond the creation of this file.**
