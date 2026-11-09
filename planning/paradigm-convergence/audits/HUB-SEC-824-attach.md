# HUB-SEC-824 attachment - tool output the parent ran (2026-11-09T03:32Z)

## sha256 of every path on the spec's Reviewed line

```
2bda6a48d2efa09100cbf593ce2f735dd5a054de2a479320e9ebc05db995c805  context/spawn-contract.md
882c280c4f157e0595cff6b95242d0915789c3913e2f141222009c5bc21257bd  templates/work-item-spec.md
f4baecea06c03e0271f357b0ac4caa6b2563b46c93742bec373cd153eca7abab  agents/cs-tooling-engineer.md
c7a947efbd6b09d544df68ae1e1c3bb431254189434549c7f0f60bcf5604c584  planning/paradigm-convergence/checks/HUB-AGT-823.py
233611646a745bd48798f08a82d722af277c9d722149b05e6448e210f4c14f94  planning/paradigm-convergence/checks/HUB-ARC-826.py
d95ea4a124350a4b6bbd7b90e6e412d333fda6e1dcc135f26f44f73bd003a5c6  planning/paradigm-convergence/checks/HUB-AGT-824.py
b83605aff18cb07d58b5ba50ae7d026d3a49a4c7d8ee70442f2570c7240e13c0  planning/paradigm-convergence/audits/HUB-AGT-824-report.md
d008a828492db2ced0e842a1cfd77dae501a726bc605c45987955e6e23e34b05  planning/paradigm-convergence/audits/ARC-827-diff.json
a6d3b60a4f6b17de45f41bcf0cdcf89f5001b045b6a37eeeaa681eebf6647593  planning/paradigm-convergence/specs/HUB-ARC-826.md
89e0dd493bb250c4d572459f1d50c1c03a47ae822ea56046b15989a877a4c696  planning/paradigm-convergence/specs/HUB-AGT-824.md
8636c21d66af9c37318841dfee2e91936cd43816e4b263830648cf642f916815  planning/paradigm-convergence/specs/HUB-ARC-827.md
ff7de8e21aa1be2b9c880e3e7df7829f8988151354f19104e1b72be0968706c5  planning/paradigm-convergence/manifest-w2.md
a4377c4c689a6b5a3ef1e571bcad07b4a914426d1d1e1e7ef38d07f739dbaa47  planning/paradigm-convergence/audits/HUB-SEC-823-verdict.md
```

## Diffs against baseline-w2c

### context/spawn-contract.md

```diff
@@ -2,3 +2,3 @@
 name: "agentic-config-hub-spawn-contract"
-version: "1.4.0"
+version: "1.4.1"
 description: "Who may spawn a subagent in agentic-config-hub, how deep, with which briefing, and what the parent verifies when the child returns"
@@ -139,5 +139,9 @@ after steps 2 and 3, so its own files never read as the child's.
    path in the ledger's observation column; an `exempt: <class>` entry is checked against D-3.
-   A writing child whose spec names an observation runs it on the real input itself and lists it in
-   `checks_run`; the parent re-runs it, and a child whose `checks_run` lacks it cannot declare
-   `success_predicate` (decision D-OBS-1).
+   The spec's Observation row names its runner. A writing child whose spec names the child as its
+   runner runs the observation on the real input itself and lists it in `checks_run`; the parent
+   re-runs it, and a child whose `checks_run` lacks it cannot declare `success_predicate` (decision
+   D-OBS-1). An observation that is a dispatch - of an agent or a workflow - names the parent as its
+   runner: the parent runs it after the return and records it, and the child's `success_predicate`
+   does not wait for it. A row that names no runner is the child's when the artifact is a script or
+   tool, and the parent's otherwise.
 5. Sends the artifact to `cs-agent-security-auditor` for a verdict. Nobody audits their own work.
@@ -227,2 +231,3 @@ cannot damage what it reads.
 |---|---|---|---|
+| 1.4.1 | 2026-11-08 | Section 7 step 4: the spec's Observation row names its runner; D-OBS-1 binds a child only when it is the runner; an observation that is a dispatch is the parent's, run after the return; a default when no runner is named (HUB-SEC-823 SEC823-01; amendment A-W2-3, HUB-ARC-826). | ChristianGGJ |
 | 1.4.0 | 2026-11-08 | Section 7 step 4: a writing child runs the spec's observation and lists it in `checks_run`, the parent re-runs it (D-OBS-1). Step 5: `NOT PROVIDED` hashes are filled by the parent in its evidence file, never in the stored verdict (D-HASH-1). Frontmatter version aligned with this log (it still read 1.1.0) (HUB-SEC-822 SEC822-02, 08; amendment A-W2-2, HUB-ARC-824). | ChristianGGJ |
```

### templates/work-item-spec.md

```diff
@@ -72,3 +72,3 @@ guard, a contract check) says `guard`.
 |---|---|
-| Observation | `<command, input and the path where its output is stored: one run of the delivered artifact on real input>`, or `exempt: <class>` (template, standard or `context/`, per decision D-3) |
+| Observation | runner `child` (the writing child runs it on real input and lists it in `checks_run`) or `parent (dispatch)` (an agent or a workflow, observed by a dispatch after the return), next to `<command, input and the path where its output is stored>`; or `exempt: <class>` (template, standard or `context/`, per decision D-3) |
 
```

### agents/cs-tooling-engineer.md

```diff
@@ -76,3 +76,3 @@ Each work item runs one bounded loop, in the order of the 5-Phase Protocol:
 | `budget` | As a child: the work item's declared budget, by default 30 tool calls, 50 for a control-plane item (`context/spawn-contract.md` section 6), metered from the transcript, never estimated. Standalone: declared before the loop starts, default 40 tool calls; exceeding it aborts the loop and reports |
-| `success_predicate` | The spec's acceptance command exits with the declared code, the linter `--strict` and the `unittest` suite are green, and the written files equal the scope rows; a delivered script or tool is also observed running on real input (`observation`, `real input`), as `context/spawn-contract.md` section 6 requires; when the spec names an observation, the child runs it on the real input itself and lists it in `checks_run`, and without that entry it does not declare `success_predicate` (D-OBS-1) |
+| `success_predicate` | The spec's acceptance command exits with the declared code, the linter `--strict` and the `unittest` suite are green, and the written files equal the scope rows; a delivered script or tool is also observed running on real input (`observation`, `real input`), as `context/spawn-contract.md` section 6 requires; when the spec assigns the observation to the child, the child runs it on the real input itself and lists it in `checks_run`, and without that entry it does not declare `success_predicate` (D-OBS-1); an observation the spec assigns to the parent (dispatch) does not wait on the child |
 | `escalation_trigger` | A needed third-party dependency, a network call, a change to a gate tool not named in the manifest, a test that can only pass by weakening an assertion, or a contradiction with `context/` -> stop and return to the orchestrator, which escalates to the human (repository owner); never guess |
```

## The parent's change to checks/HUB-AGT-823.py (the file is not under git; before = the hash attached to HUB-SEC-823: 022f627c...)

Changed: ident() accepts the runner tokens child and parent (dispatch); A4 drops only the section 3 Observation row (both sides) before comparing template sections 0-6 with baseline-w2b. Read the file.

## Parent verification and re-runs

```
# HUB-AGT-824 - parent evidence

- prompt sent identical to the audited brief: True
- child tool calls (transcript tool_use entries): 8
- envelope validator exit: 2
- git unchanged: True (snap exit 0)
- touched files: agents/cs-tooling-engineer.md, planning/paradigm-convergence/audits/HUB-AGT-824-report.md, planning/paradigm-convergence/audits/HUB-AGT-824-snap-before.json, templates/work-item-spec.md
- touched outside scope: none
- acceptance `py -I planning/paradigm-convergence/checks/HUB-AGT-824.py --child` exit: 1
after the HUB-AGT-823 check fix and ARC-827:
HUB-AGT-824 full: A1-A5 PASS (validate_repo exit 0)
HUB-AGT-823 full: A1-A8 PASS
HUB-ARC-826: A1-A4 PASS
ARC-827: 3 pending, extra none, missing none, git unchanged
decision D-ESC-3 (owner: "A"): HUB-AGT-824 accepted as parent-verified despite the unfenced envelope
```
