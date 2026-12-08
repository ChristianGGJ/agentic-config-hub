# Deployment Manifest: the Al-Tiket Agentic System in the Product Repository

## 0. Metadata

- Plan: harness-native-standards, Phase 4, P-DEPLOY stage two (stage one was the pilot at the
  ecosystem root, `pilot-manifest.md`, D-46). Writer: the planner main thread. Status: approved
  at the deployment gate on 2026-10-12 (D-47: layout A, the policy installed by the planner); done on
  2026-10-12 (`deploy-report.md`). Written on 2026-10-12, at the owner's request of the same day to instantiate the
  agentic system in the Al-Tiket repository.
- Target: the product repository `<ROOT>` = `C:/Users/Chris/Documents/!_IA_Proyects/Git/al-tiket`
  (ruling D-0 of the S1-01 plan). Read on 2026-10-12: branch `master`, in step with `origin/master`
  (github.com/ChristianGGJ/al-tiket), working tree clean, tracked files `.gitignore` and `README.md`,
  `.vscode/` ignored by the `.vscode/*` line, last commit 763c3c8, in which the owner removed the
  earlier `.claude/` configuration (185 files).
- Inputs: the ecosystem at `ecosystems/_local/al-tiket` with the pilot registration and the S1-01 plan
  approved on 2026-10-11 (`pilot/S1-01-plan-split.md`); `harness/README.md` section 2 (P-DEPLOY:
  product-rooted sessions, rebased command paths, registration); the two earlier ports (the Godot
  ecosystem: a deployment that needed path fixes; SICENET: `.agents/` at the checkout root).

## 1. Pilot results this manifest rests on (verified read-only on 2026-10-12)

- One configuration ran, the split. Its first plan predates the Claude Code session, whose first prompt
  was the split's review prompt, so it came from the agy session (the planner does not read agy
  sessions, R4.a). A Claude Code session rooted in the ecosystem then ran three produce-audit cycles,
  the owner's gate (APPROVED on 2026-10-11, rulings D-0 to D-11), two folds, a fold verification
  (CONFIRMED) and a final mechanical pass. Claude Code alone and Antigravity alone left no plan file and
  no transcript: not run.
- Claude Code found the agents by name (tech lead 5 runs, security auditor 4, architect 1) on CLI
  2.1.296 and recorded no permission denial in two session transcripts and eleven subagent transcripts.
- In the ecosystem, none of the 196 earlier files changed; the only new files are the registration, the
  copied policy (equal to `harness/settings.json`) and the plan file; the compiler's `--check` is clean.
- Effects outside the pilot's files, none a red line: the session appended two paragraphs to the hub's
  auto memory and rewrote its index line, because a session rooted in a folder of the hub uses the hub's
  memory directory; the hub's `CLAUDE.md` loaded in that session; subagents wrote scratch files under the
  user's temp folder. A session rooted in the product repository has neither of the first two.
- Not verifiable by the planner: whether the policy loaded (the transcripts hold no `/permissions` and
  no command that a deny rule names) and the agy session itself.

## 2. Layout (proposed; the owner decides)

- A, proposed. The ecosystem is copied to `<ROOT>/agentic/` and becomes the live copy; the hub copy is
  the frozen archive of the state before the deployment (git-ignored, not written again). Both harnesses
  then read everything inside their workspace. The registration goes to `.claude/` and `.agents/`, the
  policy to `.claude/settings.json`, and one instruction file, `AGENTS.md`, serves both harnesses
  (`CLAUDE.md` imports it).
- B. The ecosystem stays in the hub and is addressed by path (`../agentic-config-hub/ecosystems/_local/al-tiket/`),
  the first target of `harness/README.md` 2.1: only the registration, the policy and the instruction
  files go to `<ROOT>`. Claude Code then needs the ecosystem added as a directory, Antigravity asks at
  every access outside its workspace (AG-30), and every product session depends on the hub checkout.
- C. The Godot layout: the ecosystem folders at the root, next to `apps/`.

Sections 3 to 6 describe A.

## 3. Steps

| step | what | acceptance |
|---|---|---|
| 1 | Record the product repository's state: HEAD, branch, status, file list | none of the paths of section 4 exists; one that exists stops the deployment |
| 2 | Copy the ecosystem to `<ROOT>/agentic/` without `.rollback/`, the stage-one registration (`.claude/`, `.agents/`, `scripts/`) and `agents-src/`. In the copy, `agents/` holds the nine canonical sources (D-25) in place of the earlier agent files, which stay in the hub archive. Add `agentic/tools/` with the hub's `loop_auditor.py` and `hitl_gate_validator.py`, unchanged: five agent references call them in the hub today | every copied file hashes equal to its hub source, except `agents/` |
| 3 | Rebase the agents' paths (P-DEPLOY element 1, option a) in the bodies of `agentic/agents/*.md`, by the table below. Product paths (`apps/`, `packages/`, `powersync/`, `docs/`, `.github/`) are already written from the product root and stay | no old prefix is left; every `agentic/` path resolves under `<ROOT>` by its fixed part (before any `*` or `<...>`), except `agentic/specs/`, which the tech lead creates; the replacement counts match the census of the bodies |
| 4 | Registration (element 3): `agent_compiler.py --sources agentic/agents --all --root <ROOT> --skills-dir agentic/skills --target all --report agentic/harness/compile-report.json` | exit 0; nine agents and 13 skills on each harness; `--check` clean; `harness_parity_check.py` passes with `--allow-skip` |
| 5 | Policy (HO-2): `agentic/harness/settings.json` copied to `<ROOT>/.claude/settings.json`; `<ROOT>/.gitattributes` with the line `.claude/settings.json text eol=lf` | the U11 `diff` is empty |
| 6 | Instruction files: `<ROOT>/AGENTS.md` and `<ROOT>/CLAUDE.md` (one line, `@AGENTS.md`). Content: what the repository is, where the agentic system lives, the path rule (product paths from the root; paths inside `agentic/` documents from `agentic/`), the red lines by reference to `agentic/context/boundaries-and-forbidden-calls.md`, no git write by any agent, and where the S1-01 plan is | ASCII; under 60 lines |
| 7 | Report and records: `phase-4/deploy-report.md`; pilot step 6 in the live copy (the six rows of `agentic/CONFORMANCE.md`, the P-DEPLOY note in `agentic/HANDOFF.md`); the plan-proposal decisions and log | each row cites its evidence |

Rebase table (step 3; tokens at the start of a path only, never inside one):

| in the agent bodies | becomes |
|---|---|
| `../skills/`, `skills/` | `agentic/skills/` |
| `../context/`, `context/` | `agentic/context/` |
| `../exports/` | `agentic/exports/` |
| `specs/`, `workflows/`, `agents/` | `agentic/specs/`, `agentic/workflows/`, `agentic/agents/` |
| `../../../../al-tiket/` | the product root (the prefix is removed) |
| `../../../../skills/agentic-system-architect/scripts/`, `../../../skills/agentic-system-architect/scripts/` | `agentic/tools/` |
| an instruction to run from `ecosystems/_local/al-tiket/agents/` or from the ecosystem root | run from the product repository root |

## 4. Files written, and nothing else

- In `<ROOT>`, all new and untracked: `agentic/`, `.claude/agents/`, `.claude/skills/`,
  `.claude/settings.json`, `.agents/agents/`, `.agents/skills/`, `.gitattributes`, `AGENTS.md`,
  `CLAUDE.md`. No tracked file changes, no git command that writes, no commit.
- In the hub: `planning/harness-native-standards/` only. The hub's ecosystem is not written.

## 5. Rollback

Every path of section 4 is new and untracked, so the rollback removes those paths one at a time, on the
owner's order, never with `git clean` or `git reset`. The hub archive and its two backups stay.

## 6. After the deployment (owner)

- One short session per harness at `<ROOT>`: in Claude Code, `/agents` lists the nine and `/permissions`
  shows the ask rules; in agy, the agents answer by name. This stands in for the two pilot
  configurations that did not run.
- Optional: the agy deny rule `write_file(context)` becomes `write_file(agentic/context)`.
- The S1-01 plan absorbs, in a tech lead fold before its Phase 4: the branch is `master` and a remote
  already exists (HO-1, HO-5 and D-5b say `main` and a new private remote); OI-1 is answered by the
  repository's `.gitignore` (`.vscode/*` ignored), for the owner to confirm; HO-2 and HO-3 are done by
  this deployment; the plan's own path becomes `agentic/pilot/S1-01-plan-split.md`.
- Every commit (HO-6) is the owner's order, and so is whether `agentic/` is tracked: the earlier
  `.gitignore` note tracks `.claude/`, while `HANDOFF.md` 11.8 defers sharing the ecosystem to after M4.

## 7. Budget

Planner main thread: 45 tool calls from the gate, no subagent dispatch. Phase 4 had used 95 of its 150
calls and 5 of its 8 dispatches before this manifest.

## 8. Gate checklist (the owner answers each item)

1. Layout A, B or C (section 2).
2. Who installs the policy: the planner in step 5, or the owner by hand.
3. The steps, files and rollback of sections 3 to 5.
4. Nothing is committed and nothing in the hub's ecosystem is written.
