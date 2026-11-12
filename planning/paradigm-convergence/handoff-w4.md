# Handoff: paradigm-convergence W4 - ecosystem standard (hub plane)

Producer: `cs-agentic-system-architect`. Recipient: the owner. Date: 2026-11-09. Manifest: `manifest-w4.md`
(sections 3, 7b-7e; ledger section 8). Words of record: `manifest.md` section 0a.

## 1. Summary

Every ecosystem the hub generates now carries what W1-W3 gave the hub itself:

- `standards/ecosystem-standard.md` 1.0.1 names the required files and packs, both layouts (D-9 (c)), the intent chain, the work classes with their guards, the three-layer done and the spec lifecycle.
- Four new skill assets: `ecosystem-manifest-template.md`, `ecosystem-handoff-template.md`, `operating-envelope-template.md` and `work-classes-pack-template.md`. The resume test and the class guards are restated as `context/spawn-contract.md` section 11 states them, and the minimal-risk condition has no discretionary escape.
- `ecosystem_scaffolder.py` emits 12 files (it added `MANIFEST.md`, `HANDOFF.md`, `context/operating-envelope.md` and `context/work-classes.md`).
  - Its output points to both packs.
  - It never tells an agent to write git.
  - It keeps an existing `MANIFEST.md` or `HANDOFF.md` even with `--force`.
  - 14 tests guard it.
- `workflows/design-ecosystem.md` and `commands/scaffold-ecosystem.md` describe that output. The workflow's prose and JSON rollback contain no git write, and the command reads the validator's `result` key.
- The engagement's return gate (`checks/verify_return.py`) was narrowed three times. It now exempts exact names only, requires the snapshot hash, isolates bytecode and takes the phase.

W4 took four audit cycles:

| Verdict | Result |
|---|---|
| HUB-SEC-841 | FAIL |
| HUB-SEC-842 | PASS_WITH_RISKS |
| HUB-SEC-843 | PASS_WITH_RISKS |
| HUB-SEC-844 | PASS_WITH_RISKS |

The wave closed by the owner's decision on three accepted MEDIUM risks (section 7).

## 2. Gate status (owner's words; record: `manifest.md` section 0a)

| Gate | Words |
|---|---|
| W4 order | "Vamos a continuar con la mejora del hub y los estandares de ecosistemas," |
| Pre-gate decisions (D-9 (c), D-6 (a), Q-5 (a), budget) | "ok procede con las recomendaciones" |
| G4 (`manifest-w4.md`) | "si procede" |
| DV-W4-1, DV-W4-2 | "a en las 2" |
| Final gate 1 (SEC-841 FAIL): amendment A-W4-1 | "A" |
| Final gate 2 (SEC-842): amendment A-W4-2 | "b" |
| Final gate 3 (SEC-843): amendment A-W4-3, budget to 9 dispatches | "B" |
| Final gate 4 (SEC-844): close W4, accept SEC844-01..03 as a known limit | "A" |

## 3. Manifest diff (approved vs delivered)

Every item of section 3 and of amendments A-W4-1..3 was delivered in the order the manifest set. Deviations, all disclosed:

- DV-W4-1 and DV-W4-2 were approved by the owner.
- HUB-ARC-841 r2: the RED for A4 was shown after the fact against the baseline (SEC841-09).
- The parent changed its own checks after audits named their gaps: HUB-AGT-841 A1, HUB-AGT-842 A2, HUB-TLG-841 A2, HUB-ARC-843 A3 and HUB-ARC-845 A1. Each check was copied to `baseline-w4b/`, `-w4c/` or `-w4d/` before its edit, and every change made it stricter (confirmed by HUB-SEC-842, 843 and 844).
- The SEC-842 attachment was rebuilt once before the spawn, because writing the ledger row had made its manifest hash stale.

Not delivered by decision:

- SEC841-12: the 8 embedded files are LF on Windows (they were CRLF before). This is disclosed here, not changed.
- The LOW backlog (section 7).

Nothing was written under `ecosystems/` (B1-B2).

## 4. Verification results

Integration (`audits/W4-integration-a.txt`):

| Check | Result |
|---|---|
| `validate_repo.py` | exit 0 |
| `unittest` | 914 tests OK |
| Agents (loop_auditor) | 6 at 100 |
| Workflows (`hitl_gate_validator --json`) | 7 PASS |
| `agent_compiler --check` | 0 for all 6 agents |
| W2, W3 and W4 checks and `owner_quotes.py` | every one exits 0 |

After the integration run, only engagement tooling changed (`checks/verify_return.py`, `checks/HUB-ARC-845.py`, the new `checks/HUB-ARC-846.py`). `HUB-ARC-843.py`, `HUB-ARC-845.py` and `HUB-ARC-846.py` exit 0.

Observation (D-3): the parent ran the scaffolder into a scratch directory (`audits/HUB-TLG-842-observation.txt`). The generated agent scored 100/100 HARDENED, the generated workflow's JSON result was PASS, and `--force` kept a filled `MANIFEST.md`.

Verdicts, all stored verbatim:

| Verdict | Result | File |
|---|---|---|
| HUB-SEC-841 | FAIL | `audits/HUB-SEC-841-verdict.md` |
| HUB-SEC-842 | PASS_WITH_RISKS | `audits/HUB-SEC-842-verdict.md` |
| HUB-SEC-843 | PASS_WITH_RISKS | `audits/HUB-SEC-843-verdict.md` |
| HUB-SEC-844 | PASS_WITH_RISKS | `audits/HUB-SEC-844-verdict.md` |

Every verdict was hash-bound and found not stale, and every `NOT PROVIDED` row is filled in its evidence file.

## 5. Shared Iteration Ledger

The ledger is `manifest-w4.md` section 8, with 16 rows:

- The producers each closed on their cycle: ARC-841 0/3, AGT-841 1/3, TLG-841 1/3, AGT-842 1/3, AGT-843 2/3, TLG-842 2/3, ARC-843 0/3, ARC-845 0/3 and ARC-846 0/3.
- The two recompiles, ARC-842 and ARC-844, show `extra` and `missing` empty.
- There are four verdict rows.

## 6. Budget

| Resource | Used | Cap |
|---|---|---|
| Dispatches | 9 | 9 (8 approved, plus 1 the owner added with "B") |
| Tool calls (main thread and child turns, metered from the session transcripts) | 443 metered when this handoff was written (main thread 275, children 168); about 450 with the closing calls | 590 (550 approved, plus about 40 added with "B"); the 440 warning was given at gate 4 |

## 7. Open risks (verbatim in the stored verdicts)

| id | Severity | Risk | Owner |
|---|---|---|---|
| SEC844-01 | MEDIUM (accepted, gate 4) | The snapshot hash is checked before its use, not at it. Code the child can reach (the envelope validator and `briefing_lib`) runs in between | owner; redesign item |
| SEC844-02 | MEDIUM (accepted) | `-I` ignores `PYTHONPYCACHEPREFIX`, so in-tree bytecode is still read in isolated runs | owner; redesign item |
| SEC844-03 | MEDIUM (accepted) | The pinned tools are 2 of the files the gate executes. The hand check is recorded from SEC-844 on | owner; redesign item |
| SEC844-04..07 | LOW | Verdict-item defaults; a forgeable evidence file on a crash; the RED of ARC-846 proved A1 only; stale row labels | backlog |
| SEC842-02..08 | LOW | ARC-843 A2 detection term; `--force` replaces filled packs silently and `--json` omits kept files; the index calls the envelope "permissions"; generated validator lines lack `--json`; the template lacks "no class relaxes boundaries" and the named-reason rule; an envelope example row has no stop; the generated `boundaries.md` does not forbid agent git writes | backlog (04, 05, 08 need embedded-file rows) |
| SEC841-12 | LOW | The 8 embedded files are LF on Windows | disclosed |
| Backlog (SEC-843 open question 3) | LOW | `snap.py` compares neither the git index nor `.git/info/*` | backlog |
| R4 | MEDIUM | The pilot's repository (consede-erp) has many uncommitted changes | orchestrator, at G4b |

**Lessons (homes of the ARC-843, 845 and 846 closures):**

1. A check proves meaning, not presence: SEC841-01 and 02 passed checks that tested for a phrase.
2. A return gate exempts exact names only, pins its inputs at the moment of use, and runs its tools from a copy outside the child's reach. Three narrowing rounds each found the next layer, because the gate lived in the tree the child writes. This is a candidate rule for `skills/subagent-briefing/` and the subject of the redesign item.

## 8. Items awaiting a human order

| Action | Rollback consequence |
|---|---|
| The commits of section 9, each on its own order | `git revert` of that commit |
| The deletion of `.gemini/compiled_subagents.json`, which predates this session and is not from W4 | restore from `HEAD` |

## 9. Proposed atomic commits (NOT executed - await a per-action human order)

Ordered by the owner on 2026-11-12: "ejecuta los comits" (`manifest.md` section 0a). The six commits below were run as listed; no push.

The cuts are by work unit. `validate_repo.py` and the full suite are verified green on the whole set only.

Excluded as not from this engagement:

- `.gemini/compiled_subagents.json`, `evals/README.md`, `evals/prompts/`
- `documentation/delivery/architect-orchestrator-findings.md`
- `planning/consede-erp-1318/**`
- every other `planning/<engagement>/` folder

The proposed commits:

1. `docs(standards): ecosystem standard 1.0.1 - required files, packs, classes and done for every ecosystem`
   - `standards/ecosystem-standard.md`, `standards/CLAUDE.md` (HUB-ARC-841, HUB-ARC-843)
2. `feat(skills): ecosystem manifest, handoff, operating-envelope and work-classes templates`
   - the four new assets and `agent-spec-template.md` under `skills/agentic-system-architect/assets/`, plus `SKILL.md` (HUB-AGT-841, HUB-AGT-843)
3. `feat(skills): the scaffolder emits the 12-file ecosystem and keeps the owner's record under --force`
   - `skills/agentic-system-architect/scripts/ecosystem_scaffolder.py`, `tests/test_ecosystem_scaffolder.py` (HUB-TLG-841, HUB-TLG-842)
4. `docs(workflows): the design workflow and the scaffold command describe the real output; no agent git write`
   - `workflows/design-ecosystem.md`, `commands/scaffold-ecosystem.md` (HUB-AGT-842, HUB-AGT-843)
5. `chore(registration): recompile the agentic-system-architect skill`
   - its copies under `.claude/skills/` and `.agents/skills/`, plus `planning/hub-orchestration/compile-report.json` (ARC-842, ARC-844)
6. `docs(planning): record paradigm-convergence W4`
   - `planning/paradigm-convergence/**`

## 10. Next (not the default)

- **The pilot (G4b, D-6 (a)):** the next consede-erp engagement, with its own product-plane manifest. It covers:
  - the `ecosystems/README.md` rules (Q-W4-1 (a));
  - the retrofit of the packs;
  - the first class-S journeys;
  - the Q-5 comparison with `friction_bench.py`.
- **The return-gate redesign:** the gate runs from a copy outside the tree, with inputs pinned at use and the diff first (SEC844-01..03). It is its own item with its own manifest and gate, ideally before the pilot dispatches a writing child.
- **The harness-native standard promotion (D-29):** recorded in the standard; it starts only on the owner's order.
