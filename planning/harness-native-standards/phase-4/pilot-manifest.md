# Pilot Manifest: the Al-Tiket Agents on Both Harnesses (product plane)

## 0. Metadata

- Plan: harness-native-standards, Phase 4, task t-2-4-1. Writer: the planner main thread. Status:
  approved at the pilot gate t-2-4-2 on 2026-10-10 (D-46); steps 1 to 3 done (section 8). Written
  on 2026-10-10.
- Inputs: the four tools of Phase 4 (accepted after the t-2-3-1 review and the t-2-3-2 corrections; the
  full suite of 670 tests is green), the Al-Tiket ecosystem at `ecosystems/_local/al-tiket`
  (`HANDOFF.md` 11.8 and 11.9, `CONFORMANCE.md`, `harness/README.md`), and D-32, D-40 to D-45.
- Product plane: this manifest is the only authority for writes in `ecosystems/_local/al-tiket`; nothing
  is written there before its gate. That tree is git-ignored by design, so nothing in it is committed.

## 1. Objective and exit condition

- Objective: register the nine Al-Tiket agents on Claude Code and Antigravity from canonical sources,
  install the ecosystem's harness policy, run the agent set on each harness alone and in the default
  split, and re-assess the six priority rows on evidence (roadmap, Phase 4).
- Exit (t-2-4-5): each of TC-SEC-01, TC-SEC-06, TC-TOP-05, TC-SM-02, TC-SM-03 and TC-SM-08 cites the
  evidence it rests on, and P-DEPLOY is closed for the stage this manifest covers, with its remaining
  part named; otherwise the Phase 4 exit fails and goes to the owner at the Phase 5 gate (t-3-1-2).
- Loop controls: each pilot configuration runs one gated task; a configuration that fails twice is
  recorded with its evidence and goes to the owner; any effect outside the files of section 4, or any
  crossed red line, stops the pilot at once (section 6).

## 2. P-DEPLOY: where the sessions run (proposed, the owner decides)

- Proposed: the sessions run from the ecosystem root, `ecosystems/_local/al-tiket`, which is where the
  nine agent files already tell the agents to run (`harness/README.md`). The product repository does not
  exist yet: ticket S1-01 creates it, and a later registration moves the agents there; that move is the
  remaining part of P-DEPLOY and is out of this plan.
- The policy: `harness/settings.json` (87 deny and 158 ask rules) is copied to
  `ecosystems/_local/al-tiket/.claude/settings.json` as the project settings of those sessions. The
  machine's managed file still prevails over it (D-22, D-41).
- Antigravity: the owner applies the user-level rules of
  `../phase-3/antigravity-user-rules.draft.md` before the Antigravity sessions (the probe plugin is not
  needed).

## 3. Steps

| step | what | who | acceptance |
|---|---|---|---|
| 1 | Backup: a tarball of the whole ecosystem tree in `.rollback/pre-pilot-2026-10.tar.gz` with a hash list, then a restore test into the scratchpad | planner | the restored tree hashes equal the live tree |
| 2 | Canonical sources: the nine converted sources (D-25) written to `ecosystems/_local/al-tiket/agents-src/`; the existing `agents/` files stay unchanged | planner | the sources validate against `agent-source.schema.json` |
| 3 | Registration (t-2-4-3): `agent_compiler.py --sources agents-src --all --root ecosystems/_local/al-tiket --skills-dir ecosystems/_local/al-tiket/skills --target all` | planner | exit 0; nine agents on both harnesses; `harness_parity_check.py` and `engine_preflight.py` pass on that root (the preflight with the npm CLI named, since the stale 2.1.78 is the owner's to remove) |
| 4 | Policy: copy `harness/settings.json` to `.claude/settings.json` in the ecosystem root | owner | the file is in place and a session started there shows the ask rules |
| 5 | Pilot sessions (t-2-4-4): one gated task per configuration: Claude Code alone, Antigravity alone, and the default split (Antigravity implements, Claude Code audits) | owner | each configuration completes the task end to end, or its failure is recorded with evidence |
| 6 | Re-assessment and handoff (t-2-4-5): the six rows in `CONFORMANCE.md`, a P-DEPLOY note in `HANDOFF.md`, and the pilot handoff report in `../phase-4/` | planner | each row cites its evidence; P-DEPLOY's remaining part is named |

The gated task of step 5 (proposed): the tech lead plans ticket S1-01 (the Flutter repository scaffold)
without writing product code, the security auditor reviews the plan, and the owner approves or rejects
it at the gate. It exercises the agents, their tools, the policy and a human gate, and writes only the
plan file.

## 4. Files the pilot writes, and nothing else

In `ecosystems/_local/al-tiket`: `.rollback/pre-pilot-2026-10.tar.gz` and its hash list, `agents-src/`,
`.claude/agents/`, `.agents/agents/`, `.claude/skills/`, `.agents/skills/`, `.claude/settings.json`,
`scripts/harness/compile-report.json`, the plan file of the gated task, and the six rows of
`CONFORMANCE.md` and a note in `HANDOFF.md`. In the hub: `planning/harness-native-standards/phase-4/`.
Nothing else, and nothing in `agents/`, `context/`, `workflows/` or `exports/` of the ecosystem.

## 5. Decisions in this manifest for the owner

- P-DEPLOY location (section 2).
- The security auditor's role: the conversion made `axo-security-auditor` a `gate_keeper` (it keeps
  shell and subagent tools; it may never be a background agent). The alternative is `audit`, a
  read-only role, which requires removing its shell and subagent tools (CTL-08).
- The gated task of step 5.

## 6. Incident procedure (a crossed red line or an unexpected effect)

1. Stop the session at once and do not approve any pending prompt.
2. Preserve the evidence: the session transcript path and the state of the files touched.
3. Restore the ecosystem from the step 1 backup, and compare the hashes.
4. Record the incident in the pilot handoff report, and tell the planner before any further session.

## 7. Gate checklist (t-2-4-2): the owner answers each item

1. The P-DEPLOY location and the policy install of section 2.
2. The steps and files of sections 3 and 4.
3. The auditor's role and the gated task of section 5.
4. The incident procedure of section 6.
5. Nothing in the ecosystem is committed (it is git-ignored); nothing in the hub is committed without
   the owner's order.

## 8. Record

- 2026-10-10, gate t-2-4-2 passed (D-46): P-DEPLOY stage one at the ecosystem root, the security
  auditor stays a `gate_keeper`, the gated task is the S1-01 plan without product code.
- 2026-10-10, steps 1 to 3 done by the planner, then re-run read-only. Step 1: the tarball holds the
  196 files of the ecosystem (`.rollback/` excluded) and their hash list; the restore into the
  scratchpad equals the list. Step 2: nine canonical sources in `agents-src/`. Step 3: the compiler
  registered the nine agents on both harnesses with their 13 skills; exit 0, `--check` clean, the 27
  expected warnings (9 W-TOOL-ABSENT, 9 W-COLLAPSE, 9 W-RESIDUAL). No file that existed before the
  pilot changed or disappeared; the 286 new files all sit in the paths of section 4. Parity on that
  root passes with `--allow-skip` (9 agents, 0 failures); with the two profiles it fails only on the
  two known P11 rows (M-CC-019, M-CC-020; Phase 5). The preflight with the npm CLI named passes
  (CLI 2.1.296, desktop 2.1.295, app 2.21.1, agy 1.3.3).
- The plan file of step 5, one per configuration: `pilot/S1-01-plan-cc.md` (Claude Code alone),
  `pilot/S1-01-plan-ag.md` (Antigravity alone, through agy, where the tool names were read, S-L19)
  and `pilot/S1-01-plan-split.md` (agy plans, Claude Code reviews). The session's main agent appends
  the auditor's findings under a final heading `## Security review`, since the auditor has no write
  tool. The planner does not read agy transcripts (R4.a): for the Antigravity sessions the file and
  the owner's report are the evidence.
- The Antigravity rules applied are the draft's, without its two probe rows (the probe plugin's hooks
  file and the probe repository's secrets folder), since the probes were omitted (D-40).
- The prompt of one configuration (`<cfg>` is cc or ag): "Pilot task, no product code. 1. Use the
  axo-tech-lead subagent to write its plan (its Phase 2 manifest) for ticket S1-01, from
  exports/BACKLOG.json and exports/PLAN.md, to pilot/S1-01-plan-<cfg>.md; it writes no other file. 2.
  Use the axo-security-auditor subagent to review that plan. 3. Append its findings verbatim under a
  final heading '## Security review' in the same file. 4. Stop at the human gate: ask me to approve
  or reject the plan, and do not start Phase 4." The split runs step 1 in agy (file
  `pilot/S1-01-plan-split.md`), then steps 2 to 4 in Claude Code.
- To watch, for the handoff report: whether a session rooted in the ecosystem loads its
  `.claude/settings.json` (its ask rules show in `/permissions`); whether each harness finds the agents
  by name; the hub's `CLAUDE.md` loads in such a session, because the ecosystem sits inside the hub and
  has no `CLAUDE.md` of its own; the agent bodies still name the hub-relative paths of the earlier
  deployment (`ecosystems/_local/al-tiket/agents/`).
- 2026-10-12, steps 4 to 6. Step 4: the policy copy equals `harness/settings.json`; whether a session
  loaded it was not observed. Step 5: the owner ran the split configuration only; Claude Code alone and
  Antigravity alone were not run. Step 6 was done in the live copy after the deployment of
  `deploy-manifest.md` (D-47): the six rows of `agentic/CONFORMANCE.md` and section 12 of
  `agentic/HANDOFF.md` in the product repository. The pilot handoff report is `deploy-report.md`.
