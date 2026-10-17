# The spawn contract, element by element, and what checks it

The spawn contract (in this repository `context/spawn-contract.md`) says who may delegate, how deep,
with which briefing, and what the parent verifies. This reference maps each obligation to the tool
check that enforces it, and states plainly where no tool reaches.

## Before the spawn

| Obligation | Checked by | Limit |
|---|---|---|
| Only the roles of the spawn table spawn | builder refusal; the harness, when the child's tool set lacks the spawn tool | A prompt cannot remove a tool; only the dispatch can (below) |
| One phase per briefing | builder (spec row must match `--phase`); auditor SB3, SB12 | - |
| Paths inside the lane and the spec | builder refusal (owner line only, out-of-scope lines refused, gated rows required); auditor SB11 | Prose lane bullets grant nothing: refused, never guessed |
| Red lines and child rules present and verbatim, git rule never omitted | builder refusal; auditor SB5, SB6, SB15 | Presence and fidelity, not obedience |
| Exit conditions with numbers | auditor SB7 | Nothing meters a child's calls but the parent |
| The briefing is generated, not hand-written | auditor SB1-SB15 on every prompt | A hand-assembled briefing for a read-only child is allowed only when the builder cannot run |

## The dispatch fixes the child's tools

A briefing tells the child what it may do; the dispatch decides what it can do. Two routes:

- **Registered subagent.** The harness loads the compiled agent definition; its `tools` list is the
  child's tool set. Valid only when the compiled copy matches its source (a drift check that exits 0).
- **Headless child** (`claude -p`). `--allowedTools` only pre-approves tools; it does not remove the
  others. Measured on 2026-10-16: a child dispatched with `--allowedTools "Read Grep Glob"` held 21
  tools, among them a workflow tool able to orchestrate subagents, a worktree tool and a remote
  trigger. With `--tools "Read,Grep,Glob" --strict-mcp-config` it held exactly three. Read the
  `init` event of `--output-format stream-json --verbose` and record the list as evidence.

## On return

| Obligation | Checked by | Limit |
|---|---|---|
| One well-formed envelope | validator extraction (exit 2) and ENV001 | - |
| Identity and phase are the briefed ones | validator ENV006 with `--expect-producer`, `--expect-work-item` and `--expect-phase` | Without the flags they are the child's word |
| A success claim has evidence | ENV002-ENV004, ENV009 | Evidence of the report, not of the work |
| Written files exist and match | ENV007 with `--root` | A file written and not listed is invisible: the parent's git snapshot finds it |
| No protected path, no secret | ENV005, ENV010 | Pattern-based; a novel secret format passes |
| No git write | the parent's snapshot (HEAD, refs, stash, worktrees, `.git/config`, hooks) | A push to a URL leaves no local ref |
| The acceptance criterion holds | the parent re-runs the spec's command | No tool here runs it |

## The rule behind the limits

The briefing makes the rules present; the dispatch limits the tools; the parent's verification
makes the rules binding. None of the three works alone, and the human gate covers what all three
miss.
