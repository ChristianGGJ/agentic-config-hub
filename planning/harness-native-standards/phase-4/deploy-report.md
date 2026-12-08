# Pilot and Deployment Report: the Al-Tiket Agentic System

## 0. Metadata

- Plan: harness-native-standards, Phase 4: pilot step 6 (t-2-4-5) and P-DEPLOY stage two. Writer: the
  planner main thread. Written on 2026-10-12.
- Manifests: `pilot-manifest.md` (D-46) and `deploy-manifest.md` (D-47). Product repository `<ROOT>` =
  `C:/Users/Chris/Documents/!_IA_Proyects/Git/al-tiket`. Detail for the product's readers:
  `<ROOT>/agentic/HANDOFF.md` section 12.

## 1. Pilot (stage one, at the root of the hub copy)

| item | result | evidence |
|---|---|---|
| Configurations run | the split only; Claude Code alone and Antigravity alone not run | one plan file, `pilot/S1-01-plan-split.md`; two Claude Code session transcripts, both on that file |
| Gated task | the agy session wrote the first plan; in Claude Code, three produce-audit cycles (FAIL 9 HIGH, FAIL 1 HIGH, PASS), the owner's gate (APPROVED 2026-10-11, rulings D-0 to D-11), two folds, a fold verification (CONFIRMED, 0 CRITICAL, 0 HIGH) and a final pass | the plan file's sections from "Phase 3 gate decision" to "Final fold log" |
| Agents found by name | tech lead 5 runs, security auditor 4, architect 1 | the subagent types in the transcripts (CLI 2.1.296) |
| Permission denials | none | two session and eleven subagent transcripts |
| Ecosystem integrity | none of the 196 earlier files changed; new files only in the paths of the manifest | the hash list of the step 1 backup; `--check` clean |
| Effects outside the pilot's files | the session appended two paragraphs to the hub's auto memory and rewrote its index line (a session rooted in a hub folder uses the hub's memory directory); it loaded the hub's `CLAUDE.md`; subagents wrote scratch files under the user's temp folder | the session's Bash calls at 05:25Z and 06:00Z on 2026-10-12; the memory directory listing |
| Not verifiable by the planner | whether the policy loaded; the agy session | no `/permissions` in the transcripts; R4.a |

## 2. Deployment (stage two, in the product repository)

| step | result |
|---|---|
| 1 | `<ROOT>` at 763c3c8 on `master`, in step with `origin/master`, clean; none of the target paths existed |
| 2 | `agentic/`: 188 ecosystem files, the nine canonical sources as `agents/`, the two hub tools as `tools/`; every copy hashes equal to its source |
| 3 | 501 path rebases in the canonical sources; no relative or hub path left; every `agentic/` path resolves, except `agentic/specs/`, which the tech lead creates |
| 4 | compile exit 0 (run again after the last path fix), `--check` clean, the 27 expected warnings; parity passes with `--allow-skip` over nine agents; nine agents and 13 skills on each harness |
| 5 | `.claude/settings.json` installed; the U11 `diff` is empty; `.gitattributes` pins it to LF |
| 6 | `AGENTS.md` (47 lines, ASCII) and `CLAUDE.md`, which imports it |
| 7 | the six rows and section 12 written in the live copy; this report; D-47 and the log |

`git status` in `<ROOT>` shows only the six new untracked paths (`agentic/` 200 files, `.claude/` 139,
`.agents/` 138, `.gitattributes`, `AGENTS.md`, `CLAUDE.md`). No tracked file changed; nothing was
committed; the hub's ecosystem was not written.

## 3. The six priority rows

All six stay deferred, and each now cites `HANDOFF.md` section 12: P-DEPLOY is decided and installed,
documented and not yet observed. What keeps each deferred: TC-SEC-01, the first observation of the
policy loading and the smoke test, plus the Bash route; TC-SEC-06, the uncovered spellings, the
per-action BRS and the cryptographic authorization; TC-TOP-05, the brief's use is an instruction;
TC-SM-02, the runtime clauses of SPEC-03 3.2 and 3.3; TC-SM-03, no interception of a Level-2 command
inside an ungated step (P-HOOK); TC-SM-08, the diff is built by the model.

Phase 4 exit (pilot manifest section 1): each row cites its evidence, and P-DEPLOY is closed with its
remaining part named (the first product-rooted sessions and the smoke test). Met.

## 4. Next steps (the owner)

1. One session per harness at `<ROOT>`: Claude Code `/agents` and `/permissions`; agy, the agents by
   name. Then the smoke test of `agentic/harness/README.md` section 7.
2. Optional: the agy deny rule `write_file(context)` becomes `write_file(agentic/context)`.
3. A tech lead fold of the S1-01 plan before its Phase 4: branch `master` and the existing remote, OI-1
   answered by `.gitignore`, HO-2 and HO-3 done, the plan's new path.
4. Commits (HO-6) and whether `agentic/` is tracked; if it is, add `agentic/harness/settings.json text
   eol=lf` to `.gitattributes`.
5. The Phase 5 manifest (t-3-1-1) and its gate, when the owner asks.

## 5. Budget

Phase 4: 109 of 150 planner calls and 5 of 8 dispatches at the records; the deployment used 14 of its 45.
