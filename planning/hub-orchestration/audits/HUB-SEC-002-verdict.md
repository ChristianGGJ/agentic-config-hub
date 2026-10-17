# HUB-SEC-002: audit cycle 2 of W1

**Verdict: FAIL.** One new HIGH finding (A2-01) concerns `context/agent-lanes.md`, which is a W1 file. Most of the cycle-1 fixes check out, but five are only partial.

Two limits on this audit:
- **No cycle-1 report to compare against.** The HUB-SEC-001 report is not saved anywhere. `planning/hub-orchestration/` holds only `manifest.md` and `specs/HUB-SEC-002.md`. I could only check each disposition against the orchestrator's one-line summary in manifest section 8, not against the original finding (see A2-09).
- **Calls used:** 21 of my 30 tool calls. I wrote nothing.

## 1. Cycle-1 dispositions

| Finding | Ruling | Evidence |
|---|---|---|
| A1-01 HIGH | CONFIRMED-FIXED | agent-lanes.md:96-97 says "The orchestrator and the auditor own no skill"; :95 sends every `skills/*/scripts/**` to cs-tooling-engineer; :149 says "The first matching row wins". A gap remains for Python files outside `scripts/` (A2-10). |
| A1-02 HIGH | PARTIAL | spawn-contract.md:107-117 snapshots and compares HEAD, `git branch --list` and `git stash list`, so a child's commit is now caught. But S1 (:80) also forbids tag, push and worktree changes, and nothing compares those (A2-02). Git-ignored paths are invisible too (A2-03). What is left open is MEDIUM. |
| A1-03 HIGH | PARTIAL | boundaries.md is 1.3.0 (:3, :113) and README.md is 1.1.0 (:3, :31-32, :79). But README.md:50-51 still says "No agent, in any phase of any workflow, writes to `context/`", which forbids the W1 writes themselves (A2-04). |
| A1-04 MED | CONFIRMED-FIXED | spawn-contract.md:21 says "`cs-agent-security-auditor` included / No"; :27-29 records D-8; agent-lanes.md:24 agrees. The agent file itself is W2's job. |
| A1-05 MED | CONFIRMED-FIXED | spawn-contract.md:162-167 says read-only children may be briefed by hand and "A writing child (phase 4) is never briefed by hand"; AGENTS.md says the same. |
| A1-06 MED | PARTIAL | D-10 is at manifest.md:38 and :56, and spawn-contract.md:98. But the cap is stated in tool calls and metered in `num_turns`, and manifest.md:64 reports "about 35" calls, which is an estimate (A2-08). |
| A1-07 MED | CONFIRMED-FIXED | spawn-contract.md:126-129 adds the verdict-item rule; `specs/HUB-SEC-002.md` exists. |
| A1-08 MED | CONFIRMED-FIXED | CLAUDE.md, Git Workflow section: "This section is the owner's procedure. Agents run none of it: every git write is the owner's..." |
| A1-09 MED | CONFIRMED-FIXED (W1 part) | spawn-contract.md:154 says "or by tooling the orchestrator runs". The workflow text is on the W4 row (manifest.md:49). |
| A1-10 MED | PARTIAL | agent-lanes.md:36-40, :45-49 and :87 now cover these paths. But `boundaries.md` never allows `.claude/agents|skills/**`, `.agents/**`, `.gemini/**`, `deliverables/**` or `mkdocs.yml`, and the lanes file is supposed to narrow boundaries, not widen them (A2-05). |
| A1-11 LOW | CONFIRMED-FIXED | spawn-contract.md:97 says "within 4 consecutive attempts"; :98 lists the control-plane files. |
| A1-12 LOW | CONFIRMED-FIXED | work-item-spec.md:19 has the single gate wording; :55 has "CRITICAL / HIGH / MEDIUM / LOW". |
| A1-13 LOW | CONFIRMED-FIXED | AGENTS.md cites "(`context/spawn-contract.md` S1)" and "(S2)". |
| A1-14 LOW | CONFIRMED-FIXED (recorded as a deviation) | manifest.md:78, DV-3. |
| A1-15 LOW | CONFIRMED-FIXED (moved to W2/W4) | manifest.md:47 says "auditor without Write/Bash", "team-lead wording"; :49 has the spawn-tool check. |
| A1-16 LOW | PARTIAL | F12 is at boundaries.md:29. The builder refusal is said to belong to W3, but the W3 row (manifest.md:48) has no acceptance check for it (A2-13). |

## 2. New findings

| id | Sev | Where | Finding | Proposed fix | For |
|---|---|---|---|---|---|
| A2-01 | **HIGH** | agent-lanes.md:143-145 | The lanes file says the orchestrator may run `agenthub`. agenthub tells its children to "Work in your worktree, commit all changes" (skills/agenthub/agents/hub-coordinator.md:22). It also creates branches and worktrees and later deletes branch refs (:67-68). Those children get agenthub's own dispatch templates, not a generated briefing. So this sentence opens a way around S1, F12 and the AGENTS.md rule "No git write by any agent". | Delete the permission. State that agenthub is not run inside hub engagements because its children commit and branch, and that running it is an action only the owner takes. | W1 |
| A2-02 | MEDIUM | spawn-contract.md:107, :116-117 | The git check compares HEAD, local branches and stash only. A tag, a `git worktree add --detach`, or a push of commits that already exist (it moves `refs/remotes/*`) all pass unnoticed, although S1 forbids each of them. | Snapshot `git for-each-ref` instead of `git branch --list` (it covers branches, tags and remote refs), plus `git worktree list --porcelain`. Both are plain git, no new machinery. | W1 |
| A2-03 | MEDIUM | spawn-contract.md:108, :118-119; .gitignore:21, :31, :65 | `git status --porcelain=v1 -uall` skips ignored paths. A child could overwrite `.rollback/` (the engagement's only restore point, manifest.md:68) or `ecosystems/_local/*`, and the touched-files check would not see it. | Add `--ignored=matching` to the snapshot and to the touched-files check. | W1 |
| A2-04 | MEDIUM | context/README.md:50-51 | It says "No agent, in any phase of any workflow, writes to `context/`. The pillar is explicitly outside every agent's write scope." That contradicts README.md:62-64, boundaries.md:56-57, agent-lanes.md:83 and AGENTS.md ("change it only on a manifest row"). | Reword rule 2 to "only on a manifest row naming the file, approved at a human gate (F6)". | W1 |
| A2-05 | MEDIUM | boundaries.md:11-12, :34-35, :56-58 vs agent-lanes.md:10-11, :70, :87-88 | Boundaries forbids anything it does not allow. Lanes calls itself a narrowing, yet it grants generated paths and `mkdocs.yml` that boundaries never allows. W4's registration rows land on paths that are forbidden by default. | Add these to boundaries :56-58: "`.claude/agents|skills/**`, `.agents/**`, `.gemini/**`, `deliverables/**`: written only by their compiler". Add `mkdocs.yml` to the `docs/` row. | W1 |
| A2-06 | MEDIUM | manifest.md:49 | W4 says "delegated under generated briefings", but it includes `.claude/settings.json` and the generated directories. agent-lanes.md:84 and :87 reserve those to the orchestrator and to `agent_compiler` run by the orchestrator. | Split the W4 writers: the orchestrator does `settings.json` and the compile run; cs-agent-designer does the workflow; cs-tooling-engineer does `validate_repo.py`. | W1 (manifest) |
| A2-07 | MEDIUM | manifest.md:29 vs agent-lanes.md:36-41, :160 | D-1 says the orchestrator "writes only manifests, specs, ledger and handoff". The lanes file also gives it `documentation/**`, `standards/**`, README, CHANGELOG and the gated files. A conflict with a recorded decision is the manifest's own escalation trigger (:61). | Amend D-1 at the W1 gate, or narrow the lane. | W1 |
| A2-08 | MEDIUM | spawn-contract.md:98; manifest.md:56, :64 | The cap is "30 tool calls" but it is metered by `num_turns`, which counts turns, and one turn can hold several parallel calls. "About 35" contradicts "Metered, never estimated". | Meter both child types by the `tool_use` entries in the transcript, or state the cap for headless children in turns. Replace "about" with a metered figure. | W1 |
| A2-09 | MEDIUM | manifest.md:86-106 | The HUB-SEC-001 report is not saved. The findings survive only as the producer's one-line summaries, so cycle 2, and the human, check the orchestrator's paraphrase of the findings it is judged by. | Save each verdict word for word at `planning/hub-orchestration/audits/HUB-SEC-NNN.md` (inside the orchestrator's lane). | W1 |
| A2-10 | LOW | agent-lanes.md:154-155, :159 | The rule that sends a skill's other files to its content owner (:155) comes before the Python-script rule (:159), and the first match wins. So `skills/agent-designer/agent_evaluator.py`, `agent_planner.py` and `tool_schema_generator.py` go to cs-agent-designer. | Change :154 to "A Python file anywhere under `skills/<skill>/`" so it goes to cs-tooling-engineer. | W1 |
| A2-11 | LOW | manifest.md:37, :46; agent-lanes.md:47; spawn-contract.md:166-167 | In W1 the orchestrator writes `templates/work-item-spec.md`, which is in cs-agent-designer's lane. D-9 names only W2 and W3 as exceptions, and the contract requires the exception to name the item. | Extend D-9 to name the W1 template row. | W1 |
| A2-12 | LOW | CLAUDE.md:258; manifest.md:46-47 | CLAUDE.md says "5 hardened agents"; W2 makes it 6. No W2 row names CLAUDE.md, and W1's CLAUDE.md row is limited to the import and one line. The result is either a stale count or a write to an unlisted file. | Add the CLAUDE.md status line to the W2 rows. | W1 (manifest) |
| A2-13 | LOW | manifest.md:48 | The W3 checks have no criterion for "the builder refuses a parent other than the orchestrator". | Add to W3's checks: "refusal, exit 2". | W3, carried in the W1 manifest |
| A2-14 | LOW | agent-lanes.md:88 | `deliverables/**` names the compiler but no role that runs it, so the path has no writer. Line :87 names one. | Add "run by the orchestrator". | W1 |
| A2-15 | LOW | spawn-contract.md:162-164 | Hand-written briefings must quote each source, but nothing checks that. This dispatch's briefing summarizes S1-S8 and the remit instead of quoting them, and leaves `envelope_version` and `exit_condition_fired` (:138, :143) out of the output contract. This is the failure the Al-Tiket reference warns about ("looks complete"). | Save each hand-written briefing next to its spec so the gate reads exactly what was sent. | W1 |
| A2-16 | LOW | spawn-contract.md:177; agent-lanes.md:170; boundaries.md:113; README.md:79 vs manifest.md:8, :84 and spec :59 | The change logs date the remediation and E1 to 2026-10-16. The audit and the amendment are dated 2026-10-17 (02:11Z). The documents mix local and UTC dates. | State one timezone (UTC) in the manifest. | W1 |
| A2-17 | LOW | spawn-contract.md:111-122 | One check from Al-Tiket was lost: section 5, item 4 of its spawn_contract reference, "Which exit condition fired, and whether the state the child reports matches what the files show". | Add that check to step 1. | W1 |

Other checks found nothing new:
- **Non-ASCII:** only the em dashes in README.md:12, :27, :62 and boundaries.md:27, :66, :70, :71, :77. Those lines were there before this wave; the new files are clean ASCII.
- **Spanish prose:** none found.
- **Skills:** the 40 skills on disk match the lanes table, plus `subagent-briefing`, which W3 adds.
- **Extra machinery:** the remediation adds none. Every fix above is a text edit or a native git flag.

`VERDICT: FAIL`

```json
{
  "envelope_version": "1.0",
  "work_item": "HUB-SEC-002",
  "producer": "cs-agent-security-auditor",
  "recipient": "cs-agentic-system-architect",
  "phase_reached": 1,
  "exit_condition_fired": "success_predicate",
  "files_written": [],
  "checks_run": [
    {"check": "Read every W1 file in spec scope and manifest section 8", "exit_code": 0, "pass_code": 0},
    {"check": "Grep non-ASCII over W1 new and amended files", "exit_code": 0, "pass_code": 0, "result": "pre-existing lines only"},
    {"check": "Glob skills/*/SKILL.md vs agent-lanes section 4", "exit_code": 0, "pass_code": 0, "result": "40 match + subagent-briefing (W3)"},
    {"check": "Grep skills/agenthub for commit/worktree", "exit_code": 0, "pass_code": 0, "result": "children commit in worktrees (A2-01)"},
    {"check": "Fidelity read: al-tiket boundaries section 6 and subagent-briefing/references/spawn_contract.md", "exit_code": 0, "pass_code": 0}
  ],
  "dod_rows": [
    {"row": "context/spawn-contract.md", "status": "FAIL", "reason": "A2-02, A2-03, A2-08, A2-15, A2-17 (MEDIUM/LOW)"},
    {"row": "context/agent-lanes.md", "status": "FAIL", "reason": "A2-01 HIGH; A2-10, A2-14"},
    {"row": "templates/work-item-spec.md", "status": "PASS", "reason": "A1-12 confirmed; no new finding"},
    {"row": "AGENTS.md", "status": "PASS", "reason": "A1-05, A1-13 confirmed; no new finding"},
    {"row": "CLAUDE.md (import, Git Workflow line)", "status": "PASS", "reason": "A1-08 confirmed; DV-3 recorded; count drift A2-12 lands on the manifest"},
    {"row": "context/boundaries.md 1.3.0", "status": "FAIL", "reason": "A2-05 MEDIUM"},
    {"row": "context/README.md 1.1.0", "status": "FAIL", "reason": "A2-04 MEDIUM"},
    {"row": ".gitignore (last 3 lines)", "status": "PASS", "reason": ".rollback/ ignored as E3 states; its blind spot is A2-03 in spawn-contract"},
    {"row": "planning/hub-orchestration/manifest.md", "status": "FAIL", "reason": "A2-06, A2-07, A2-09 (MEDIUM); A2-11, A2-12, A2-13, A2-16"}
  ],
  "deviations": [],
  "open_risks": [
    {"id": "A2-01", "severity": "HIGH", "risk": "agent-lanes sanctions agenthub, whose children commit and branch outside S1/F12", "owner": "cs-agentic-system-architect"},
    {"id": "A2-09", "severity": "MEDIUM", "risk": "Cycle-1 report not persisted; dispositions verifiable only against the producer's summary", "owner": "cs-agentic-system-architect"},
    {"id": "CYCLES", "severity": "MEDIUM", "risk": "This is cycle 2 of 3 (max_iterations); a cycle-3 FAIL hands W1 to the owner", "owner": "human-reviewer"}
  ],
  "awaiting_human_order": []
}
```