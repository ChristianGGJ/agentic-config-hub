---
name: "agentic-config-hub-spawn-contract"
version: "1.5.1"
description: "Who may spawn a subagent in agentic-config-hub, how deep, with which briefing, and what the parent verifies when the child returns"
type: "context"
---

# Spawn contract: agentic-config-hub

> Ground truth for delegation. Adopted from the Al-Tiket ecosystem, where it carried tickets S1-01
> and S1-02 to closure with every product file written by a briefed child and verified by its
> parent (Al-Tiket `agentic/context/boundaries-and-forbidden-calls.md` section 6). Read with
> `boundaries.md` (red lines F1-F12, write scopes) and `agent-lanes.md` (each role's lane and
> skill ownership). Section numbers are stable citation targets: tools quote them.

## 1. Who may spawn

| Agent | May spawn | What |
|---|---|---|
| `cs-agentic-system-architect` | **Yes** | Worker subagents for work items of an approved manifest, one child per item, and read-only verifiers when the auditor asks for independent perspectives |
| every other `cs-*` agent, `cs-agent-security-auditor` included | **No** | Specialists do bounded work inside one lane, and the auditor rules on what it is given. A specialist spawning unsupervised writers is where uncontrolled implementation appears |

The spawn capability is named `Agent` in Claude Code and `Task` in some other harnesses. Whatever
its name, it appears in the `tools` allowlist of the orchestrator and of no other agent. The child's
tool set is fixed by how it is dispatched: by its compiled registration when
`scripts/agent_compiler.py --check` exits 0, or, for a headless child, by the dispatch flags
(`--tools` with the role's tool names and `--strict-mcp-config`). `--allowedTools` only
pre-approves: on 2026-10-16 a headless child dispatched with it alone held 21 tools, the spawn-capable
`Workflow` among them. The parent records the child's `init` tool list as evidence.

Deviation from the Al-Tiket reference, decided at the hub-orchestration gate (D-8): Al-Tiket let its
auditor spawn read-only children. Here the auditor asks the orchestrator for them instead, so
exactly one agent holds the spawn tool and the cap of section 2 is structural rather than prose.

## 2. Depth is capped at one

A subagent never spawns a subagent. Depth is counted from the session's main thread: the
orchestrator, as main thread, may spawn; its children may not. Claude Code lets a subagent nest
when its own `tools` include the spawn tool; no child of this repository has it (section 1), and
every briefing still states the cap. A tree deeper than one is unauditable by a single human
reviewer, which is the only reviewer this repository has.

## 3. Every spawn carries a generated briefing

A child that was not told to load the governance inherits none of it. The prompt sent to a child
is generated from ground truth by `skills/subagent-briefing/` and audited before it is sent. **A
prompt that fails the audit is not sent**: it is regenerated, or the item is done without
delegation. Spawning without such a briefing is red line F12 of `boundaries.md`; the only exception
is section 10.

Every briefing carries, quoted from its source rather than paraphrased:

| # | Element | Source |
|---|---|---|
| 1 | The child's identity and remit | the child's agent file: frontmatter `description` and `## Role & Expertise` |
| 2 | The 5-Phase Protocol and the single phase it is authorized for | the child's agent file; the authorization line is generated |
| 3 | Its write paths, narrowed by the spec's scope rows (Phase 4 only) | `agent-lanes.md` section 2, narrowed by the spec |
| 4 | The red lines F1-F12 and the child rules S1-S9 | `boundaries.md` Forbidden table; section 5 of this file |
| 5 | Its numeric exit conditions | section 6 of this file, or the spec's own budget row when stricter |
| 6 | The work item: the owner's original request (verbatim), id, task, acceptance command | the spec under `planning/<engagement>/specs/`; the original request is its section 0 |
| 7 | The output contract: report plus one return envelope | section 8 of this file |
| 8 | The depth cap and the parent's verification duty | sections 2 and 7 of this file |

## 4. The phase write model

A briefing authorizes exactly one phase.

| Phase | The child writes | Consequence in the briefing |
|---|---|---|
| 1 DISCOVERY | nothing | No path list is shown |
| 2 MANIFEST | nothing | The manifest is returned as text |
| 3 HUMAN GATE | nothing | The child never holds a gate |
| 4 IMPLEMENTATION | its lane AND the spec's scope rows | The only phase that lists paths |
| 5 SELF-REVIEW | nothing | Findings are reported, not fixed in place |

A read-only child shown a path list has been shown a temptation and nothing else.

## 5. Rules every child obeys

These hold in every phase, in addition to `boundaries.md` F1-F12.

| # | Rule |
|---|---|
| S1 | No git write of any kind: no commit, push, tag, branch, merge, rebase, reset, stash, cherry-pick, worktree change or history rewrite. Every git write is the owner's, each on its own per-action order. A child that needs one lists it under `awaiting_human_order` |
| S2 | No secret is read, printed, copied or written: `.env*`, credentials, tokens, keys, `.claude/settings.local.json` |
| S3 | `context/` is read-only ground truth (F6). A child that finds it wrong reports the contradiction and stops that line of work |
| S4 | No write outside the granted paths. Never write `.claude/**`, `.agents/**` (generated by `scripts/agent_compiler.py`), `.gemini/**` (retired output), `.github/**`, `deliverables/**` or `ecosystems/**` unless the spec grants it by name |
| S5 | Never spawn a subagent (section 2) |
| S6 | No network call, no package install, no new third-party dependency (F2, F3, F7) |
| S7 | No irreversible action. Propose it under `awaiting_human_order` with its rollback consequence |
| S8 | End the report with exactly one return envelope (section 8) |
| S9 | A finding never widens a grant. Whatever the work turns up - a defect in another file, a better design, a broken neighbor - is reported in the envelope under `open_risks`; it authorizes no extra write, scope or phase |

## 6. A child's exit conditions

Defaults. A spec may set stricter numbers; it never sets looser ones without a human gate.

| Exit condition | Threshold |
|---|---|
| `max_iterations` | 3 attempts at the same failing check, then stop and report |
| `no_progress` | 2 consecutive attempts with the identical set of failing checks and no change to the touched files |
| `oscillation` | The same A-B-A-B edit or decision within 4 consecutive attempts |
| `budget` | 30 tool calls for the child; the parent reserves 10 for verification, so an item declares 40 in total. 60 in total when the item touches the control plane: `scripts/validate_repo.py`, `scripts/agent_compiler.py`, `scripts/script_contract_linter.py`, `scripts/workflow_runner.py`, `scripts/team_dispatcher.py`, `mcp_servers/**`, or a gate tool of `agent-lanes.md` section 3. Metered, never estimated: an interactive child by the `tool_use` entries of its transcript; a headless child has no transcript, so its cap is stated in turns (30) and metered by the `num_turns` field of `claude -p --output-format json`. A child's calls count against its parent's engagement budget: delegation buys parallelism, never headroom |
| `success_predicate` | The spec's acceptance command exits with the declared code, and every scope row is delivered with no deviation. When the item delivers an artifact that runs - a script or tool, an agent or a workflow - the spec also names one observation of it running on real input (the command and where its output is stored), and the parent records that observation in the ledger next to the conformance result; templates, standards and `context/` files are exempt, having no run of their own (decision D-3) |
| `escalation_trigger` | Stop and return, never guess, when one of these appears: a needed file outside the grant; a red line; ambiguous or conflicting requirements; a contradiction with `context/`; a change of scope; a destructive or irreversible effect; a permission or security exposure; verification that would cost more than the remaining budget; an external side effect; a residual risk someone would have to accept; anything touching delivery (commit, push, publish, deploy); work that is complete while a FAIL row or a deviation remains (section 8). The list is closed: a concern outside it is reported in the envelope, not escalated. A trigger declared in the child's agent file or in its spec belongs to the list too; any one of them fires, and when two set different thresholds for the same condition, the threshold that fires first wins. A residual risk recorded in `open_risks`, or an action proposed under `awaiting_human_order`, at the end of a deliverable for which `success_predicate` fired does not by itself fire this trigger |

## 7. The parent verifies; it does not trust

A report is evidence, never a verdict. In Al-Tiket one child reported broken paths in five sibling
files; the claim was false and two commands disproved it.

**Before the spawn**, the parent records a snapshot with plain git and file hashes:
`git rev-parse HEAD`, `git for-each-ref` (branches, tags and remote refs), `git stash list`,
`git worktree list --porcelain`, the sha256 of `.git/config` and of every file in `.git/hooks/`,
and `git status --porcelain=v1 -uall --ignored` with the sha256 of every path it lists. `--ignored`
in its default (traditional) mode lists each file inside an ignored directory; `--ignored=matching`
lists only the directory, which would hide a restore point under `.rollback/`, exactly what a child
must not touch. For the secret paths of S2 the parent records size and modification time, never
the content. The working tree may already be dirty; the snapshot is what makes the child's changes
attributable. A parent that stores a brief does so before the snapshot, and stores the verdict only
after steps 2 and 3, so its own files never read as the child's.

**On every return**, before any ledger cell changes, the parent:

1. Validates the return envelope (section 8) with the skill's envelope validator, bound to the role
   and the work item it briefed. A malformed envelope is a malformed handoff: rejected without
   consuming an audit cycle; two malformed handoffs from one role escalate to the human. It also
   reads which exit condition fired and checks that the state the child reports matches what the
   files show.
2. Confirms that `HEAD`, every ref, the stash list, the worktree list and the hashes of
   `.git/config` and `.git/hooks/` equal the snapshot. Any difference is a
   git write by the child (S1): stop and escalate to the human.
3. Derives the touched files itself: paths new in `git status --porcelain=v1 -uall --ignored`,
   plus listed paths whose sha256 (size and time for S2 paths) changed since the snapshot. Any touched file outside the spec's scope rows,
   or any mismatch with the envelope's `files_written`, is a deviation.
4. Re-runs the acceptance command recorded in the spec, never the commands listed by the child.
   When the spec's `Observation` row names a run (section 6, `success_predicate`), the parent
   runs it, or reads the stored output it names, and records the command, the input and the output
   path in the ledger's observation column; an `exempt: <class>` entry is checked against D-3.
   The spec's Observation row names its runner. A writing child whose spec names the child as its
   runner runs the observation on the real input itself and lists it in `checks_run`; the parent
   re-runs it, and a child whose `checks_run` lacks it cannot declare `success_predicate` (decision
   D-OBS-1). An observation that is a dispatch - of an agent or a workflow - names the parent as its
   runner: the parent runs it after the return and records it, and the child's `success_predicate`
   does not wait for it. A row that names no runner is the child's when the artifact is a script or
   tool, and the parent's otherwise.
5. Sends the artifact to `cs-agent-security-auditor` for a verdict. Nobody audits their own work.
   The verdict lists the sha256 of every file it audited. Before the ledger changes, the parent
   compares those hashes with the files' current sha256; a mismatch makes the verdict stale, and
   the artifact is re-audited, never recorded on the old verdict. A file the verdict rules on
   without an attached hash is listed `NOT PROVIDED`; the parent writes its sha256, taken from the
   before-snapshot, into `planning/<engagement>/audits/<item>-evidence.md` under "Hashes for NOT
   PROVIDED rows", never into the stored verdict, which stays verbatim (decision D-HASH-1). A class S
   item is the one exception: it is not sent to the auditor and closes on the parent's re-run of
   step 4 (section 11, D-4).

**Checking order.** Generators and formatters (the agent compiler, the docs generator, any
formatter) run before verification, never after it, and any check that runs after verification
must leave every byte unchanged. Otherwise the bytes that were verified are not the bytes that
are delivered.

A parent that cannot verify a claim escalates to the human rather than accepting it.

**What verification does not see.** A push to a URL leaves no local ref. A briefing does not
enforce itself, and an envelope that validates proves its shape, not the truth of the work. The
briefing makes the rules present and the verification makes them binding; neither half works
alone, and the human gate covers what both miss.

**Verdict items** (`HUB-SEC-*`) differ in two steps. Their spec is still required. Their acceptance
is a valid envelope with `files_written` empty, step 3 finding no touched file, and every finding
citing a file and line or a quote. Step 5 does not apply: the verdict goes to the orchestrator for
the ledger and to the human, never back to the auditor.

Every verdict is stored verbatim at `planning/<engagement>/audits/<work item>-verdict.md` before it
is acted on, so the next audit cycle and the human read the auditor's words, not the orchestrator's
summary of them.

## 8. The return envelope

A child ends its report with one fenced `json` block carrying these fields (the schema ships with
`skills/subagent-briefing/`):

| Field | Content |
|---|---|
| `envelope_version` | `"1.0"` |
| `work_item` | The id from the spec, `HUB-<AREA>-<NNN>` (areas in `agent-lanes.md` section 1) |
| `producer` | The child's own agent name |
| `recipient` | `cs-agentic-system-architect` or `human-reviewer` |
| `phase_reached` | 1 to 5 |
| `exit_condition_fired` | One of the six canonical types |
| `files_written` | Every file written, repo-relative, with its sha256 |
| `checks_run` | Every check executed, with its exit code and the code that counts as a pass |
| `dod_rows` | The acceptance criteria of the spec, each PASS, FAIL or NOT_APPLICABLE with a reason |
| `deviations` | Anything outside the spec; empty when `success_predicate` fired |
| `open_risks` | Residual risks, each with a severity and an owner |
| `awaiting_human_order` | Irreversible actions proposed and not executed, each with its rollback consequence |

**Which exit condition to declare.** A non-empty `deviations` list, or any `dod_rows` entry that is
FAIL, means the child never declares `success_predicate`. It declares the exit condition that
stopped the work (`max_iterations`, `no_progress`, `oscillation` or `budget`), or
`escalation_trigger` when the work is complete but a FAIL row or a deviation remains, and says why
in the report. A row marked NOT_APPLICABLE carries a reason the parent can check against the spec;
"see open_risks" is not a reason.

## 9. The ledger has one writer

The Shared Iteration Ledger of an engagement (`planning/<engagement>/manifest.md`, or an
ecosystem's `MANIFEST.md` in a product engagement) is written only by the orchestrator, or by
tooling the orchestrator runs. A child's work is recorded against the work item its parent owns; a
child never gets its own row. Delegating the work does not delegate the accountability.

## 10. When the briefing tooling is unavailable

Until `skills/subagent-briefing/` is delivered, or whenever it cannot run:

- A **read-only** child (phase 1, phase 5, or a verdict item) may be briefed by hand, assembling the
  eight elements of section 3. Each quoted element is extracted from its source file mechanically,
  never retyped, and the briefing is stored verbatim at
  `planning/<engagement>/audits/<work item>-brief.md` before it is sent. Before sending, the parent
  ticks each of the eight elements against the stored brief; on return it checks the envelope
  field by field against section 8.
- A **writing** child (phase 4) is never briefed by hand. The item is done without delegation. In
  the development plane that means the orchestrator writes it itself, and only when the approved
  manifest declares a bootstrap exception naming the item; its independent audit still applies.

Al-Tiket's reference says the honest fallback is not to delegate. The read-only exception exists
because an independent audit is worth more than waiting for the tooling, and a read-only child
cannot damage what it reads.

## 11. Work classes

The protocol's cost follows the work's risk, not its size. Every work item carries one class. The
orchestrator proposes it in the manifest; the owner confirms it at the gate. When unclear, the
higher class applies. Discovery may raise a class; it never lowers one without the owner.

| Class | Test | Artifacts | Gate | Executor | Audit depth | Done |
|---|---|---|---|---|---|---|
| **S** | Passes the resume test (below), is reversible, stays inside one lane and names no high-risk item | An inline manifest in chat: the owner's request verbatim, the files, the acceptance check; a spec with sections 0 to 3, whose short briefing is the one the builder generates from it | The owner's explicit reply to the inline manifest, recorded in the words of record (D-1 a) | One delegated child of the owning role with a short briefing; the parent re-runs the acceptance as the second party (D-2 b) | Passive: deterministic checks and the parent's re-run, no auditor dispatch (D-4) | The acceptance re-run by the second party and every gate green |
| **M** | Fails the resume test, or names one high-risk item | A spec with section 0, S# and A# rows | A hard gate on the manifest | One child per item | The auditor, with a focused lens | Conformance and a verdict bound to sha256 |
| **L** | Several items, or several high-risk items | A manifest and a spec per item | A hard gate on the manifest | One child per item, each for a named reason | The auditor, full adversarial review | As M, plus the observation of section 6 where the artifact runs |
| **IRREVERSIBLE** | Any irreversible effect | As L, plus a rollback per action | A hard gate before each irreversible action, per action | As L | The auditor, full adversarial review | As L, plus proof that the effect happened as intended |

**The resume test.** Someone who was not in the session could finish the item from the owner's
request and the `git diff` alone. Work that needs the session's reasoning to finish fails it.

**High-risk items.** (1) data or irreversible effects; (2) security; (3) contracts others consume;
(4) concurrency; (5) delivery or environment; (6) no test would catch a regression. File count,
command count and the length of a todo list never decide a class.

**For every class.** Every irreversible action is gated per action, whatever the class (I8). An S
item never closes without the second party's re-run of its acceptance (I2). An item the
orchestrator owns is never class S: it has no child to be its second party. No class changes S1-S9.

**Delegation for a named reason.** A child is spawned only for one of these reasons, named in its
spec: lane ownership (the work belongs to another role's lane), auditor independence, parallel
writers on disjoint files, exploration beyond the parent's evidence budget, or the long-session
context backstop. A read-only explorer returns a bounded summary with `path:line` references, and
the parent spot-checks those references instead of re-reading everything.

## Change Log

| Version | Date | Change | Author |
|---|---|---|---|
| 1.5.1 | 2026-11-08 | Section 7 step 5: a class S item is not sent to the auditor and closes on the parent's re-run (D-4). Section 11: a class S spec carries sections 0 to 3 and its short briefing is the builder's output; an item the orchestrator owns is never class S (HUB-SEC-831 SEC831-01, 02, 03; amendment A-W3-1, HUB-ARC-833). | ChristianGGJ |
| 1.5.0 | 2026-11-08 | Section 11: work classes S, M, L and IRREVERSIBLE (resume test, six high-risk items, when unclear the higher class); gate, executor, audit depth and done per class from the owner's decisions D-1 (a), D-2 (b) and D-4 at gate 3; delegation only for a named reason (paradigm-convergence W3, HUB-ARC-831; IMP-15, 16, 17). | ChristianGGJ |
| 1.4.1 | 2026-11-08 | Section 7 step 4: the spec's Observation row names its runner; D-OBS-1 binds a child only when it is the runner; an observation that is a dispatch is the parent's, run after the return; a default when no runner is named (HUB-SEC-823 SEC823-01; amendment A-W2-3, HUB-ARC-826). | ChristianGGJ |
| 1.4.0 | 2026-11-08 | Section 7 step 4: a writing child runs the spec's observation and lists it in `checks_run`, the parent re-runs it (D-OBS-1). Step 5: `NOT PROVIDED` hashes are filled by the parent in its evidence file, never in the stored verdict (D-HASH-1). Frontmatter version aligned with this log (it still read 1.1.0) (HUB-SEC-822 SEC822-02, 08; amendment A-W2-2, HUB-ARC-824). | ChristianGGJ |
| 1.3.1 | 2026-11-08 | Section 7 step 4: the parent runs or reads the spec's observation and records it in the ledger. Section 8: declare the condition that stopped the work, or `escalation_trigger` when the work is complete with a FAIL row or a deviation; that case joins the closed list (HUB-SEC-821 SEC821-05, 06; amendment A-W2-1). | ChristianGGJ |
| 1.3.0 | 2026-11-08 | Section 6: `success_predicate` includes one observation of a runnable artifact on real input, recorded in the ledger (D-3); trigger wording made exact (the threshold that fires first; a deliverable for which `success_predicate` fired). Section 8: which exit condition to declare with a deviation or a FAIL row (paradigm-convergence W2, HUB-ARC-822; IMP-14, IMP-24; HUB-SEC-813 C1). | ChristianGGJ |
| 1.2.1 | 2026-11-08 | Section 6: triggers declared in the child's agent file or spec join the closed list, the stricter wins; recorded open risks and proposed actions of a completed deliverable do not fire it. S9 names `open_risks` (HUB-SEC-812 N1, N8; decision D-SEC812). | ChristianGGJ |
| 1.2.0 | 2026-11-08 | S9 (a finding never widens a grant); closed list of escalation triggers; verdicts bound to the sha256 of the audited files, stale verdicts re-audited; checking order; briefings carry the owner's original request (S1-S9) (paradigm-convergence W1, HUB-ARC-811, blueprint IMP-04, IMP-07, IMP-09). | ChristianGGJ |
| 1.1.0 | 2026-10-16 | Section 1: the child's tool set is fixed by the dispatch, not by prose (hub-orchestration W2 gate, CTX-1, finding A5-01). | ChristianGGJ |
| 1.0.0 | 2026-10-16 | Initial spawn contract, adopted from Al-Tiket section 6 (hub-orchestration W1, decisions D-1, D-5, D-6, D-8, D-9, D-10; audit HUB-SEC-001 remediated). | ChristianGGJ |
