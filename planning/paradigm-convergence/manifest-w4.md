# Manifest: paradigm-convergence W4 - ecosystem standard (hub plane)

## 0. Metadata

| Field | Value |
|---|---|
| Engagement | `paradigm-convergence`, wave W4, hub half (B1-B2: nothing under `ecosystems/`; the pilot is a separate product-plane manifest at gate G4b) |
| Orchestrator | `cs-agentic-system-architect` (sole writer of this manifest and its ledger) |
| Origin | `blueprint.md` sections 7.6, 8 (IMP-18, IMP-19, IMP-20), 10 (W4 row); `handoff-w3.md` sections 7 and 10; `handoff-w2.md` section 7; `context/spawn-contract.md` section 11 |
| Owner's order | 2026-11-09: "Vamos a continuar con la mejora del hub y los estandares de ecosistemas," (words of record: `manifest.md` section 0a) |
| Pre-gate decisions | 2026-11-09, owner: "ok procede con las recomendaciones" - D-9 (c), D-6 (a), Q-5 (a), budget 8 dispatches / 550 calls, warn at 440 (section 5) |
| Gate G4 | APPROVED 2026-11-09, owner: "si procede" (this file as written; Q-W4-1 default (a)) |
| State | CLOSED 2026-11-09 (section 7e, owner: "A"); Phase 5 handoff `handoff-w4.md`. Implemented against section 3 and amendments A-W4-1, A-W4-2, A-W4-3 (sections 7b-7d) |

## 1. Objective and exit condition

Make every ecosystem the hub generates carry what W1-W3 gave the hub itself: the owner's request
verbatim, work classes, the three-layer definition of done, and an explicit operating envelope with a
minimal-risk condition. The packs are layout-neutral (D-9 (c)): they live under `context/`, which
both the v1 layout (`ecosystems/<name>/context/`) and the harness-native layout
(`<repo>/agentic/context/`) have. The invariants of `blueprint.md` section 6 are unchanged.

`success_predicate`:

- every item PASS, or PASS_WITH_RISKS accepted by the owner;
- `validate_repo.py` exit 0; the full `unittest` suite green;
- `ecosystem_scaffolder.py` emits `MANIFEST.md`, `HANDOFF.md`, `context/operating-envelope.md` and
  `context/work-classes.md` in addition to its 8 current files, and a new test file proves it;
- observation (D-3, contract section 6) on real input: the scaffolder run into a scratch directory,
  and its generated agent scoring `loop_auditor.py --min-score 90` and its generated workflow PASS
  on `hitl_gate_validator.py --json` (the JSON result is read; the exit code is 0 even on FAIL);
- `standards/ecosystem-standard.md` exists and names the packs every ecosystem must carry;
- `hitl_gate_validator.py` PASS on every changed workflow;
- the diff against this manifest is empty.

The blueprint's W4 acceptance rows "`ecosystems/README.md` rules updated" and "pilot ecosystem passes
loop_auditor >= 90 and hitl_gate_validator PASS" belong to the pilot manifest (G4b), because
`ecosystems/**` is written only inside a product engagement (`context/agent-lanes.md` section 3). See
Q-W4-1.

## 2. Discovery facts (Phase 1, read-only, 2026-11-09)

- **Two layouts, one documented.** `ecosystems/README.md` and the scaffolder describe the v1 layout.
  The deployed ecosystems (consede-erp, godot-estrato) use the harness-native layout (`agentic/`,
  `AGENTS.md`, compiled agents, spawn contract). Decision D-29 of harness-native-standards placed
  that standard at `standards/harness-native-standard/`; the folder does not exist (its Phase 5 is
  not done).
- **Scaffolder output.** `skills/agentic-system-architect/scripts/ecosystem_scaffolder.py` (426
  lines) emits 8 files from embedded string constants (`FILE_TEMPLATES`): `README.md`,
  `context/README.md`, `context/architecture.md`, `context/boundaries.md`, `context/glossary.md`,
  one example skill, agent and workflow. No `MANIFEST.md`, no `HANDOFF.md`, no envelope, no classes.
- **No scaffolder test.** No file under `tests/` or `scripts/` references the scaffolder.
- **No ecosystem manifest template.** `skills/agentic-system-architect/assets/` holds
  `agent-spec-template.md`, `atomic-skill-template.md`, `context-pack-template.md`,
  `workflow-template.md`, `sample_react_trace.json`. IMP-19 names a manifest template that does not
  exist.
- **Live ecosystems lack W1-W3.** In the 5 `_local` ecosystems checked (consede-erp, godot-estrato,
  al-tiket, sice-itsur, sicenet-web): 0 carry work classes or a resume test, 0 an operating envelope;
  4 of 5 carry a spawn or briefing contract pack.
- **Callers of the scaffolder.** `commands/scaffold-ecosystem.md` (lines 33, 43) and
  `workflows/design-ecosystem.md` (line 92, the SCAFFOLD step).

## 3. Work items (proposed)

Each spec names its work class and delegation reason (contract section 11) and its observation
runner (contract 1.4.1). The wave is class L (several items); no item is class S (each touches a
contract others consume, high-risk item 3, and orchestrator items are never S).

| Item | Owner | Class / reason | Files | Implements | Acceptance (machine-checkable) |
|---|---|---|---|---|---|
| HUB-ARC-841 | orchestrator | M / - (own lane) | new `standards/ecosystem-standard.md`: the required packs and files of every ecosystem (MANIFEST, HANDOFF, operating envelope, work classes), the intent chain L1 -> S# -> A#, the three-layer done, the spec lifecycle, both layouts named, the harness-native promotion recorded as the next engagement | IMP-20 (normative half), D-9 (c) | `checks/HUB-ARC-841.py` exit 0 (RED first) |
| HUB-AGT-841 | cs-agent-designer | M / lane ownership | in `skills/agentic-system-architect/assets/`: new `operating-envelope-template.md` (design conditions; exit signals, each with the observation that detects it; minimal-risk condition: stop, report, hand to the owner; one pack consolidating boundaries, `escalation_trigger` and the gate); new `ecosystem-manifest-template.md` (status frontmatter; section 0 original request verbatim; component inventory with work class and S# per row; a rationale per design decision; patterns as fitness-for-purpose criteria; budget; rollback; words of record); new `ecosystem-handoff-template.md` (H5 order, observation row, proposed commit cuts); new `work-classes-pack-template.md` (portable section 11, resume test, six high-risk items, three-layer done); `agent-spec-template.md` (rationale field, lossless gate relay, read-back); `SKILL.md` (asset list) | IMP-18, IMP-19, IMP-20 | `checks/HUB-AGT-841.py` exit 0; every new asset ASCII; `__NAME__` the only placeholder token the scaffolder replaces |
| HUB-ARC-842 | orchestrator | M / - | recompile after AGT-841 (a) and TLG-841 (b); spec issued before step a | - | `agent_compiler.py --check` exit 0; `extra` empty; git unchanged outside scope |
| HUB-TLG-841 | cs-tooling-engineer | M / lane ownership | `skills/agentic-system-architect/scripts/ecosystem_scaffolder.py`: renders the four new files from its own skill's `assets/` (one source, no duplicated text; reading its own skill is not a cross-skill dependency), keeps the 8 current files, `--pillars`, `--dry-run`, `--force` and `--json` unchanged in meaning; new `tests/test_ecosystem_scaffolder.py`: dry-run lists the 12 files, a real run writes them, no `../../` in any output, the generated agent scores >= 90 and the generated workflow PASSES (JSON read), the asset text reaches the output byte for byte apart from `__NAME__` | IMP-18, IMP-20 | `checks/HUB-TLG-841.py` exit 0 (RED first); linter `--strict` clean; full suite green |
| HUB-AGT-842 | cs-agent-designer | M / lane ownership | `workflows/design-ecosystem.md` (SCAFFOLD step names the new files; MANIFEST step uses the manifest template and a class per component; SELF-REVIEW checks the envelope); `commands/scaffold-ecosystem.md` (the 12-file tree) | IMP-20 | `checks/HUB-AGT-842.py` exit 0; `hitl_gate_validator.py --json` PASS on the workflow |
| HUB-SEC-841 | cs-agent-security-auditor | - / auditor independence | verdict on ARC-841, AGT-841, TLG-841, AGT-842, ARC-842, every section 7 and the integration; bound to sha256 | - | PASS, or PASS_WITH_RISKS accepted by the owner |

**Order (writers sequential, one subject per producer):**

1. ARC-841 (the standard first, so the briefings quote it).
2. AGT-841 (the assets the scaffolder will render).
3. ARC-842a.
4. TLG-841 (renders what AGT-841 wrote; never two producers of one text).
5. ARC-842b.
6. AGT-842 (describes the real output).
7. Section 7 of every W4 spec; integration; observation.
8. SEC-841.
9. Handoff; then the pilot manifest (G4b).

## 4. Out of W4 hub

- The pilot (G4b, product plane, own manifest): the consede-erp retrofit of the packs, the
  `ecosystems/README.md` rules (Q-W4-1), the first class-S journeys and the Q-5 comparison.
- The harness-native standard promotion (D-29 of harness-native-standards): the next engagement,
  recorded in `standards/ecosystem-standard.md`, never the default.
- The LOW backlog of `handoff-w2.md` section 7 and `handoff-w3.md` section 7.
- IMP-21 and IMP-22.

## 5. Decisions

**Taken before this gate (owner: "ok procede con las recomendaciones")**

- **D-9 (c).** Layout-neutral packs under `context/`; the harness-native promotion is recorded as the next engagement.
- **D-6 (a).** The pilot is the next consede-erp engagement.
- **Q-5 (a).** The class-S journeys come from the pilot; the S-overhead comparison is recorded at the pilot's handoff with `friction_bench.py`.
- **Budget.** 8 dispatches (4 producers, 1 audit, 3 remediation reserve) and 550 tool calls (main thread and child turns), warn at 440.

**Open at this gate**

- **Q-W4-1. Where the `ecosystems/README.md` rules change happens.**
  - (a) In the pilot manifest (G4b), as a named row, because `ecosystems/**` is product-plane only. The hub keeps the normative text in `standards/ecosystem-standard.md`, and the README rules point to it.
  - (b) In this hub manifest, as a lane exception you approve here.
  - **Default (a).** It needs no exception to the lanes.

## 6. Rollback

Before the first write, every tracked scope file is copied with its sha256 to
`planning/paradigm-convergence/baseline-w4/`; each check is copied there before it is ever edited.
New files are deleted. The registration is recompiled from the restored sources. No commit by any
agent; the handoff proposes commit cuts.

## 7. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | New ecosystems still use the v1 layout while deployed ones use harness-native | MEDIUM | D-9 (c): the packs fit both; the standard names the gap and the next engagement | orchestrator |
| R2 | Asset text and scaffolder output diverge (two producers of one subject) | MEDIUM | the scaffolder renders the assets; a test compares them byte for byte; AGT-841 before TLG-841 | cs-tooling-engineer |
| R3 | Counted invariants break (skill asset counts, generated docs) | MEDIUM | each item re-runs `validate_repo.py` and the docs check | cs-tooling-engineer |
| R4 | The pilot's repository has many uncommitted changes | MEDIUM | G4b manifest snapshots the ERP tree first; its commits are the owner's | orchestrator |
| R5 | Another round of re-audit amendments | MEDIUM | the 3-dispatch reserve; LOW findings to the backlog by default | orchestrator |

## 7b. Amendment A-W4-1 (APPROVED 2026-11-09 at the W4 final gate, owner: "A")

Remediation of HUB-SEC-841 (verbatim verdict: `audits/HUB-SEC-841-verdict.md`): both HIGH, all MEDIUM and the low-cost LOW findings. Writers sequential, one subject per producer: ARC-843, AGT-843, ARC-844a, TLG-842, ARC-844b, SEC-842. AGT-843 is cycle 2 of HUB-AGT-841 and HUB-AGT-842; TLG-842 is cycle 2 of HUB-TLG-841.

| Step | Owner | Findings | Change | Acceptance |
|---|---|---|---|---|
| HUB-ARC-843 | orchestrator | SEC841-08, 09; the check gaps of SEC841-01 and 02; open question 1 | `standards/ecosystem-standard.md` 1.0.1: section 4 adds "never lowers a class without the owner", "an item the orchestrator owns is never class S", "recorded in the words of record"; `checks/HUB-ARC-841.py` docstring A1..A4; `checks/HUB-AGT-841.py` A1 requires the contract's resume test ("not in the session", the diff, "session's reasoning"); `checks/HUB-AGT-842.py` A2 forbids every git write verb in the whole workflow file; `checks/HUB-TLG-841.py` A2 reads the latest frozen asset hashes; `checks/verify_return.py` flags a touched path under `checks/`, `specs/` or `baseline*/` (only `audits/` and the manifests stay the parent's). Every check copied to `baseline-w4b/` before its edit | `checks/HUB-ARC-843.py` exit 0 (RED first) |
| HUB-AGT-843 | cs-agent-designer | SEC841-01, 02, 03, 04, 11, 13 | `work-classes-pack-template.md`: the contract's resume test verbatim in substance; the five missing section 11 clauses; `operating-envelope-template.md`: no discretionary escape from the minimal-risk condition; `ecosystem-handoff-template.md`: `PASS_WITH_RISKS`; `workflows/design-ecosystem.md` JSON rollback of `author-components`: no git write; `commands/scaffold-ecosystem.md`: validator with `--json`, read `result` | `checks/HUB-AGT-843.py` exit 0 (RED first); widened `HUB-AGT-841.py` and `HUB-AGT-842.py` exit 0 |
| HUB-ARC-844 | orchestrator | - | recompile after AGT-843 (a) and TLG-842 (b); spec issued before step a; asset hashes re-frozen after a | `extra` empty, `--check` 0, git unchanged |
| HUB-TLG-842 | cs-tooling-engineer | SEC841-05, 06, 07, 10 | `ecosystem_scaffolder.py`: never overwrites an existing `MANIFEST.md` or `HANDOFF.md`, even with `--force`; the generated `context/README.md`, example agent and example workflow point to `context/work-classes.md` and `context/operating-envelope.md`; the example workflow rollback has no agent git write; the 8 embedded files are in scope for those changes only; `tests/test_ecosystem_scaffolder.py`: existing target without `--force` exits 1, `--force` keeps a filled MANIFEST and HANDOFF, no `../`, `spawn-contract`, `ecosystems/` or `agentic/` in any output | `checks/HUB-TLG-842.py` exit 0 (RED first); `HUB-TLG-841.py` exit 0 |
| HUB-SEC-842 | cs-agent-security-auditor | re-audit | disposition of SEC841-01..11 and 13; ruling on the widened checks | no CRITICAL, HIGH or MEDIUM left on SEC841-01..07 |

SEC841-12 (LF instead of CRLF for the 8 embedded files on Windows) is disclosed in the W4 handoff, not changed. Budget: 3 more dispatches (7 of 8); the call cap stays 550, warn at 440.

## 7c. Amendment A-W4-2 (APPROVED 2026-11-09 at the W4 final gate, second presentation, owner: "b")

Remediation of SEC842-01 of HUB-SEC-842 (verbatim verdict: `audits/HUB-SEC-842-verdict.md`). LOW SEC842-02..08 go to the backlog.

| Step | Owner | Findings | Change | Acceptance |
|---|---|---|---|---|
| HUB-ARC-845 | orchestrator | SEC842-01 | `checks/verify_return.py`: `outside_scope(touched, scope, item)` exempts only `audits/<ITEM>-*` (the files of the item under verification); every other `audits/` path, `manifest*.md` and `handoff*.md` is flagged; `checks/HUB-ARC-843.py` A3 follows the new signature; both copied to `baseline-w4c/` before the edit | `checks/HUB-ARC-845.py` exit 0 (RED first) |
| HUB-SEC-843 | cs-agent-security-auditor | re-audit | disposition of SEC842-01 | no CRITICAL, HIGH or MEDIUM left |

Budget: 1 more dispatch (8 of 8, no reserve left); the call cap stays 550, warn at 440. If HUB-SEC-843 does not PASS, the next step is the owner's at the gate, never a ninth dispatch.

## 7d. Amendment A-W4-3 (APPROVED 2026-11-09 at the W4 final gate, third presentation, owner: "B")

Remediation of SEC843-01, 02 and 03 of HUB-SEC-843 (verbatim verdict: `audits/HUB-SEC-843-verdict.md`).

| Step | Owner | Findings | Change | Acceptance |
|---|---|---|---|---|
| HUB-ARC-846 | orchestrator | SEC843-01, 02, 03 | `checks/verify_return.py`: a required `--snapshot-sha256` (the parent records the hash in its own context when it takes the snapshot; a mismatch exits 1 before anything else); the exemption becomes exact names: the snapshot given, `audits/<ITEM>-report<suffix>.md` and `audits/<ITEM>-evidence<suffix>.md` (the two files the script writes); every other path is flagged, including `audits/<ITEM>-red.txt`; `__pycache__` is exempt only as a path segment with a `.pyc` suffix, and every command the script runs gets `PYTHONPYCACHEPREFIX` set to a new empty temporary directory; `--phase` (default 4) is passed to the envelope validator; `checks/HUB-ARC-843.py` and `checks/HUB-ARC-845.py` follow the new signature; the three files copied to `baseline-w4d/` before the edit | `checks/HUB-ARC-846.py` exit 0 (RED first) |
| HUB-SEC-844 | cs-agent-security-auditor | re-audit | disposition of SEC843-01, 02, 03 | no CRITICAL, HIGH or MEDIUM left |

Budget: raised by the owner to 9 dispatches (1 more) and about 40 more calls (cap 590, warn at 440 already near). If HUB-SEC-844 does not PASS, the decision returns to the owner.

## 7e. W4 closure decision (2026-11-09, W4 final gate, fourth presentation, owner: "A")

W4 closes on HUB-SEC-844 PASS_WITH_RISKS. SEC844-01, 02 and 03 (MEDIUM) are accepted as a known limit of the threat model: the return gate lives in the tree a writing child can write, so no in-tree script stops a child that acts against S1-S9 with a shell; the contract, the parent's re-run, the auditor and the owner's gate are the controls that hold. The redesign (the gate run from a copy outside the tree, its inputs pinned at the moment of use, the diff before any other code) is a separate item with its own manifest and gate, never a default. LOW findings SEC842-02..08, SEC843-03 residue and SEC844-04..07 go to the backlog of `handoff-w4.md` section 7. State: Phase 5 SELF-REVIEW and HANDOFF.

## 7a. Deviations

| id | Deviation | Disposition |
|---|---|---|
| DV-W4-1 | `standards/CLAUDE.md` lists the standards and counts them ("6 standards"); HUB-ARC-841 adds a seventh, and that file is in no scope row. Not edited | owner: "a en las 2" (2026-11-09) - `standards/CLAUDE.md` added to HUB-ARC-841's scope (spec r2) |
| DV-W4-2 | Found while specifying HUB-AGT-842: the "Rollback Plan" of `workflows/design-ecosystem.md` tells the executor to run `git reset --hard HEAD` and `git clean -fd`, agent git writes that contradict S1 (`context/spawn-contract.md` section 5) | owner: "a en las 2" (2026-11-09) - fixed inside HUB-AGT-842: the rollback deletes only the files the approved manifest lists, and any git reset or clean is an action awaiting the owner's order |

## 8. Ledger

| Item | State | Cycles | Evidence | Observation (D-3) |
|---|---|---|---|---|
| HUB-ARC-841 | done: `standards/ecosystem-standard.md` 1.0.0 written (87 lines); RED proven (`audits/HUB-ARC-841-red.txt`); acceptance PASS 3/3; section 7 filled. r2 (DV-W4-1): `standards/CLAUDE.md` list and count; acceptance PASS 4/4; A4's RED was not run before the edit (disclosed), shown after the fact against the baseline copy (`audits/HUB-ARC-841-r2-red.txt`); check copied to `baseline-w4/checks/` before its edit | 0/3 | `checks/HUB-ARC-841.py` | exempt: standard |
| HUB-AGT-841 | returned clean (prompt identical, envelope PASS, git unchanged, nothing outside scope, 6 written-file hashes match the envelope, 13 child calls); ARC-842a recompile; full acceptance PASS 4/4; asset hashes frozen (`audits/HUB-AGT-841-asset-hashes.json`); section 7 filled. Parent remark for HUB-SEC-841: the template's resume test ("read only its spec and its acceptance command") differs from contract section 11 ("the owner's request and the `git diff` alone"); A1 checked the phrase, not its meaning | 1/3 | `audits/HUB-AGT-841-evidence.md`, `audits/HUB-AGT-841-acceptance-full.txt` | runner parent: the scaffolder run of TLG-841 |
| HUB-ARC-842 | done: a: 13 pending, b: 3 pending; extra none, missing none, git unchanged in both | - | `audits/ARC-842a-diff.json`, `audits/ARC-842b-diff.json` | exempt: generated registration |
| HUB-TLG-841 | returned clean (prompt identical, envelope PASS, git unchanged, nothing outside scope, 2 written-file hashes match, 11 child calls); 7 new tests; the child's MEDIUM risk (registration drift test red) cleared by ARC-842b; full acceptance PASS 4/4 (validate_repo exit 0, full suite green); section 7 filled | 1/3 | `audits/HUB-TLG-841-evidence.md`, `audits/HUB-TLG-841-acceptance-full.txt` | D-OBS-1 held: the child's `checks_run` lists the three observation commands; parent re-run at `audits/HUB-TLG-841-observation.txt` (12 files; generated agent 100/100 HARDENED; generated workflow JSON result PASS) |
| HUB-AGT-842 | returned clean (prompt identical, envelope PASS, git unchanged, nothing outside scope, 2 written-file hashes match, 12 child calls); spec r1 rephrased before the brief was sent (SB13 refuses a brief quoting the two git commands; pre-edit copy `audits/HUB-AGT-842-spec-pre-sb13.md`); full acceptance PASS 4/4; parent read the new Rollback Plan: no git write left; section 7 filled | 1/3 | `audits/HUB-AGT-842-evidence.md`, `audits/HUB-AGT-842-acceptance-full.txt` | runner parent: `hitl_gate_validator.py --json` on the real file, result PASS (A3); a run of the workflow itself is the pilot's (G4b) |
| HUB-SEC-841 | returned, parent-verified (prompt identical, phase-1 envelope PASS, git unchanged, no touched file, 34 child calls; 26 audited-file hashes match: not stale; 2 `NOT PROVIDED` rows filled in the evidence file; the parent re-read the cited lines of SEC841-01, 02, 04 and 07 and confirms them): **VERDICT FAIL** - ARC-841 PASS, AGT-841 FAIL (SEC841-01 HIGH), ARC-842 PASS, TLG-841 PASS_WITH_RISKS, AGT-842 FAIL (SEC841-02 HIGH), integration PASS_WITH_RISKS; MEDIUM SEC841-03..07, LOW 08..13. Disposition: owner, at the W4 final gate | 1 | `audits/HUB-SEC-841-verdict.md`, `audits/HUB-SEC-841-evidence.md` | exempt: verdict |
| HUB-ARC-843 | done: standard 1.0.1 (section 4: never lowered without the owner, S reply in the words of record, orchestrator never S); checks widened to meaning (841 A1 resume test, 842 A2 every git write verb in the whole file), 841 docstring, TLG-841 reads the latest asset freeze, `verify_return.outside_scope` flags `checks/`, `specs/`, `baseline*/`; copies in `baseline-w4b/` before every edit; RED proven (`audits/HUB-ARC-843-red.txt`); acceptance PASS 4/4; widened 841 and 842 now exit 1 on the current tree (the RED of HUB-AGT-843); section 7 filled | 0/3 | `checks/HUB-ARC-843.py`, `audits/HUB-ARC-843-acceptance.txt` | exempt: standard and parent checks |
| HUB-AGT-843 | returned clean (cycle 2 of AGT-841 and AGT-842; prompt identical, envelope PASS, git unchanged, nothing outside scope with the narrowed exemption, 5 written-file hashes match, 18 child calls); RED proven (`audits/HUB-AGT-843-red.txt`, 6 of 7 rows FAIL); parent read the diff against `baseline-w4b/`: resume test as the contract, five class guards, no "clearly safe" escape, `PASS_WITH_RISKS`, JSON rollback without a git write, validator `--json` and `result`; ARC-844a recompile; asset hashes re-frozen (`audits/HUB-AGT-843-asset-hashes.json`, 3 changed); full acceptance PASS 7/7 with widened 841, 842, ARC-843 and TLG-841 `--child` all exit 0; section 7 filled | 2/3 | `audits/HUB-AGT-843-evidence.md`, `audits/HUB-AGT-843-acceptance-full.txt` | runner parent (dispatch): `hitl_gate_validator.py --json` result PASS on the real workflow (A5); templates rendered in HUB-TLG-842's scaffolder run |
| HUB-TLG-842 | returned clean (cycle 2 of TLG-841; prompt identical, envelope PASS, git unchanged, nothing outside scope, 2 written-file hashes match, 15 child calls); RED proven (`audits/HUB-TLG-842-red.txt`, 4 of 6 rows FAIL); 7 new tests (14 in total), none removed; parent read the scaffolder diff: `KEEP_FILES` only under `--force`, pack pointers in the 3 generated files, `implement` rollback without a git write; ARC-844b recompile; full acceptance PASS 6/6 (integration `audits/W4-integration-a.txt`); section 7 filled | 2/3 | `audits/HUB-TLG-842-evidence.md`, `audits/W4-integration-a.txt` | D-OBS-1 held: the child's `checks_run` lists the three observation commands; parent re-run at `audits/HUB-TLG-842-observation.txt` (generated agent 100/100 HARDENED; workflow JSON result PASS; `--force` kept a filled MANIFEST.md) |
| HUB-ARC-844 | done: spec issued before step a; a: 7 pending, b: 3 pending; extra none, missing none, git unchanged in both; `--check` 0 for all 6 agents | - | `audits/ARC-844a-diff.json`, `audits/ARC-844b-diff.json` | exempt: generated registration |
| HUB-SEC-842 | returned, parent-verified (prompt identical, phase-1 envelope PASS, git unchanged, no touched file, 32 child calls; 30 attached hashes match: not stale; 4 `NOT PROVIDED` rows filled in the evidence file; the attachment was rebuilt once before the spawn because the ledger row made its `manifest-w4.md` hash stale): **VERDICT PASS_WITH_RISKS** - SEC841-01..11 and 13 CONFIRMED-FIXED, open question 1 PARTIAL; ARC-843 PASS_WITH_RISKS (SEC842-01 MEDIUM: `verify_return.outside_scope` still exempts all of `audits/` and the manifests), AGT-843, TLG-842, ARC-844 and integration PASS; LOW SEC842-02..08. Disposition: owner, at the W4 final gate: "b" (amendment A-W4-2, section 7c) | 1 | `audits/HUB-SEC-842-verdict.md`, `audits/HUB-SEC-842-evidence.md` | exempt: verdict |
| HUB-ARC-845 | done: `verify_return.outside_scope(touched, scope, item)` exempts only `audits/<ITEM>-*`; `main` passes the item; `HUB-ARC-843.py` A3 follows the new signature (manifests and other items' audits now flagged); copies in `baseline-w4c/` before the edit; RED proven (`audits/HUB-ARC-845-red.txt`); acceptance PASS 2/2; section 7 filled | 0/3 | `checks/HUB-ARC-845.py`, `audits/HUB-ARC-845-acceptance.txt` | runner parent: the HUB-SEC-843 return is the first verified with the narrowed gate |
| HUB-SEC-843 | returned, parent-verified (prompt identical, phase-1 envelope PASS, git unchanged, no touched file, 15 child calls; 9 attached hashes match: not stale; 3 `NOT PROVIDED` rows filled in the evidence file): **VERDICT PASS_WITH_RISKS** - SEC842-01 CONFIRMED-FIXED, no weakening; MEDIUM SEC843-01 (the item's own before-snapshot and other `audits/<ITEM>-*` files are exempt and a writing child can rewrite them) and SEC843-02 (the `__pycache__` exemption lets planted bytecode run in the parent's re-run); LOW SEC843-03. The bar of section 7c (no MEDIUM left) is not met; dispatch budget exhausted (8 of 8). Disposition: owner, at the W4 final gate: "B" (amendment A-W4-3, section 7d) | 1 | `audits/HUB-SEC-843-verdict.md`, `audits/HUB-SEC-843-evidence.md` | exempt: verdict |
| HUB-ARC-846 | done: `verify_return.py` requires `--snapshot-sha256` and refuses first on a mismatch; exact-name exemption (the snapshot, `<ITEM>-report<suffix>.md`, `<ITEM>-evidence<suffix>.md`, `.pyc` only inside a `__pycache__` segment); `run()` sets an empty `PYTHONPYCACHEPREFIX` outside the tree; `--phase` reaches the validator; `HUB-ARC-845.py` follows the signature (`HUB-ARC-843.py` unchanged); copies in `baseline-w4d/` before the edit; RED proven (`audits/HUB-ARC-846-red.txt`); acceptance PASS 5/5; section 7 filled | 0/3 | `checks/HUB-ARC-846.py`, `audits/HUB-ARC-846-acceptance.txt` | runner parent: the HUB-SEC-844 return verified with `--snapshot-sha256` and `--phase 1` |
| HUB-SEC-844 | returned, parent-verified with the new gate (`py -I -B`, `--snapshot-sha256` matched, `--phase 1`; prompt identical, envelope PASS, git unchanged, no touched file, 18 child calls; pinned snapshot, `snap.py` and `verify_return.py` hashes equal at return; 12 attached hashes match: not stale; 2 `NOT PROVIDED` rows filled): **VERDICT PASS_WITH_RISKS** - SEC843-01, 02, 03 PARTIAL, no weakening; MEDIUM SEC844-01 (snapshot checked before, not at, its use: child-reachable validator code runs in between), SEC844-02 (`-I` ignores `PYTHONPYCACHEPREFIX`), SEC844-03 (the hand check pins two of the files the gate executes); LOW SEC844-04..07. The bar of section 7d is not met; dispatch budget exhausted (9 of 9). Disposition: owner, at the W4 final gate | 1 | `audits/HUB-SEC-844-verdict.md`, `audits/HUB-SEC-844-evidence.md` | exempt: verdict |
