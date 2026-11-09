# HUB-SEC-831 attachment - tool output the parent ran (2026-11-09T04:30Z)

Test modules, the builder, the bench and the checks are not inlined: read them from disk. Before-copies of every file are in planning/paradigm-convergence/baseline-w3/ (checks under baseline-w3/checks/).

## sha256 of every path on the spec's Reviewed line

```
fc2ba53fbd2a35f7b295e49dbf1506279cfb87cecd8a1c3e33420be010ffa90e  context/spawn-contract.md
5213d44895cc3a71c1c79f4845b38cdf6faf5a6b24aca76178f43703e7fa0b97  agents/cs-agentic-system-architect.md
dd749c6f183459ce225267a09276e894b8a90b3eacfd0399a268d069e21f63f3  agents/cs-agent-security-auditor.md
c5d0a4b054376da0af9bc17a9d6acab61346868c470f3601c10d9f5943a01f5c  templates/work-item-spec.md
4cf1fccffc87d07ef30c873c54ba3e613db73eb43febb307d897db6c9eb66a99  workflows/design-ecosystem.md
8348ce3cd26de10a8c72124eb97823b35feb384522c0a7830f605ca41b116d7e  skills/subagent-briefing/scripts/spawn_brief_builder.py
c6ad22f16fb0e7627a511271b2eb5f0c04fba296512d32689772924813ee6118  tests/test_subagent_briefing.py
fd0c374efef7fc9cf4c01d9e6e346186174429d85d96bdfa971109953873b64d  tests/test_gate_conformance.py
2f87a7e17e8a890a5b0fdcedc28009b4d0d1000297f42b8c081b422dae734ff6  tests/test_stale_rules.py
9ab4dda24f041e1c6d3e1a30dee71178b038c151c6dbb9373bf2ad31cc7762aa  scripts/friction_bench.py
0dd05bbf90f1d35a5d61ae7625074daa4763a665efc174a163ba51957378723d  tests/test_friction_bench.py
ae8ea44c6b46fc2e3cac24fe6b8f8841d2a003b96ef9e97bfe9cb70b1d459895  planning/paradigm-convergence/checks/HUB-AGT-821.py
73f017d26320819eee2c0a4e0c1b8ca05cffc057e79ddf246ac88ae88e33c73b  planning/paradigm-convergence/checks/HUB-AGT-823.py
734333a7aded5488acb5f143d9252a2949ee0b825f70d148280ebd3930bb72d2  planning/paradigm-convergence/checks/HUB-AGT-824.py
2673f584935523bdde3c32e27e9ef89d6af25cefcda6a3241708b096c6d0258a  planning/paradigm-convergence/checks/HUB-ARC-824.py
1f27f5ba58d46c7e70138f85d486f3d2bc33522c887817f492a9eb5e65c23d57  planning/paradigm-convergence/checks/HUB-ARC-826.py
5599ccc844f61fb60f71a2d3578ab23a75414f0131f0c92a6e434b641d37611c  planning/paradigm-convergence/checks/HUB-ARC-831.py
67fd6b7387d267f85ee7b18b7fff7a37cd9a3f983493369fdbed102121af29a0  planning/paradigm-convergence/checks/HUB-AGT-831.py
9b057001eac33eefc64c81314b9aeeb9abfa0a8646196ad5b8a44cb95b8b1e19  planning/paradigm-convergence/checks/HUB-TLG-831.py
1c0ea7b73a974c944344c91a4ddea324777a67fa40834eeba7d74f8f881b23e9  planning/paradigm-convergence/audits/ARC-832a-diff.json
b2557041f0fb064d3fb719cde013fc34109cacfd8c2fe90a8bfdde4e1ec37119  planning/paradigm-convergence/audits/ARC-832b-diff.json
96c7a89dccf3d38c2b58696a3b54c97620cddf63e5fd08508066b95b6044d6a3  planning/paradigm-convergence/audits/HUB-TLG-831-observation.txt
bbba33f51c0428aded5c727092b4415c082378d5b18b33c081aa94370c6c00ff  planning/paradigm-convergence/audits/HUB-TLG-831-report.md
f929320ec261e6017c121d80d34de2b02a7c05c18130e1a610412eed0130d989  planning/paradigm-convergence/specs/HUB-ARC-831.md
e9e5417833b21ebc4f3b4445a606b82a624dfa06b553ccd1edf0c0646b8cccc9  planning/paradigm-convergence/specs/HUB-AGT-831.md
0dc84718dfaf2c4840eb163d08092f59fd3ec851f9e62a46bcf945af549e3e65  planning/paradigm-convergence/specs/HUB-TLG-831.md
bd23ea1afb5b5bb1c22f6e7d15ce195232f76b8016b887a14db4cd64ae6365d8  planning/paradigm-convergence/specs/HUB-ARC-832.md
24a1db0cf032e6d514f5f85b393c35284a8c5097731d8091d577c6e94cb51d1c  planning/paradigm-convergence/manifest-w3.md
a21d8511bcf1c9a520d5d1e8a35cdeebf1dfae5e0cb60be8db55bbee632b07f0  planning/paradigm-convergence/audits/W3-integration.txt
```

## Diffs against baseline-w3

### context/spawn-contract.md

```diff
@@ -2,3 +2,3 @@
 name: "agentic-config-hub-spawn-contract"
-version: "1.4.1"
+version: "1.5.0"
 description: "Who may spawn a subagent in agentic-config-hub, how deep, with which briefing, and what the parent verifies when the child returns"
@@ -227,2 +227,31 @@ cannot damage what it reads.
 
+## 11. Work classes
+
+The protocol's cost follows the work's risk, not its size. Every work item carries one class. The
+orchestrator proposes it in the manifest; the owner confirms it at the gate. When unclear, the
+higher class applies. Discovery may raise a class; it never lowers one without the owner.
+
+| Class | Test | Artifacts | Gate | Executor | Audit depth | Done |
+|---|---|---|---|---|---|---|
+| **S** | Passes the resume test (below), is reversible, stays inside one lane and names no high-risk item | An inline manifest in chat: the owner's request verbatim, the files, the acceptance check; a spec with sections 0, 1 and 3 | The owner's explicit reply to the inline manifest, recorded in the words of record (D-1 a) | One delegated child of the owning role with a short briefing; the parent re-runs the acceptance as the second party (D-2 b) | Passive: deterministic checks and the parent's re-run, no auditor dispatch (D-4) | The acceptance re-run by the second party and every gate green |
+| **M** | Fails the resume test, or names one high-risk item | A spec with section 0, S# and A# rows | A hard gate on the manifest | One child per item | The auditor, with a focused lens | Conformance and a verdict bound to sha256 |
+| **L** | Several items, or several high-risk items | A manifest and a spec per item | A hard gate on the manifest | One child per item, each for a named reason | The auditor, full adversarial review | As M, plus the observation of section 6 where the artifact runs |
+| **IRREVERSIBLE** | Any irreversible effect | As L, plus a rollback per action | A hard gate before each irreversible action, per action | As L | The auditor, full adversarial review | As L, plus proof that the effect happened as intended |
+
+**The resume test.** Someone who was not in the session could finish the item from the owner's
+request and the `git diff` alone. Work that needs the session's reasoning to finish fails it.
+
+**High-risk items.** (1) data or irreversible effects; (2) security; (3) contracts others consume;
+(4) concurrency; (5) delivery or environment; (6) no test would catch a regression. File count,
+command count and the length of a todo list never decide a class.
+
+**For every class.** Every irreversible action is gated per action, whatever the class (I8). An S
+item never closes without the second party's re-run of its acceptance (I2). No class changes S1-S9.
+
+**Delegation for a named reason.** A child is spawned only for one of these reasons, named in its
+spec: lane ownership (the work belongs to another role's lane), auditor independence, parallel
+writers on disjoint files, exploration beyond the parent's evidence budget, or the long-session
+context backstop. A read-only explorer returns a bounded summary with `path:line` references, and
+the parent spot-checks those references instead of re-reading everything.
+
 ## Change Log
@@ -231,2 +260,3 @@ cannot damage what it reads.
 |---|---|---|---|
+| 1.5.0 | 2026-11-08 | Section 11: work classes S, M, L and IRREVERSIBLE (resume test, six high-risk items, when unclear the higher class); gate, executor, audit depth and done per class from the owner's decisions D-1 (a), D-2 (b) and D-4 at gate 3; delegation only for a named reason (paradigm-convergence W3, HUB-ARC-831; IMP-15, 16, 17). | ChristianGGJ |
 | 1.4.1 | 2026-11-08 | Section 7 step 4: the spec's Observation row names its runner; D-OBS-1 binds a child only when it is the runner; an observation that is a dispatch is the parent's, run after the return; a default when no runner is named (HUB-SEC-823 SEC823-01; amendment A-W2-3, HUB-ARC-826). | ChristianGGJ |
```

### agents/cs-agentic-system-architect.md

```diff
@@ -215,2 +215,3 @@ Every engagement runs the canonical protocol in order:
   and the rollback of each item. An item whose rollback is "undo it by hand" is rewritten first.
+  Every work item in the manifest carries a work class (S, M, L or IRREVERSIBLE, `context/spawn-contract.md` section 11) that the owner confirms at the gate; when the class is unclear, the higher class applies. For class S the manifest is inline in chat and the owner's explicit reply is the gate, recorded in the words of record (D-1).
 - **Phase 3 - HUMAN GATE (hard stop).** Present the manifest and stop. The human approves, edits or
@@ -237,3 +238,3 @@ creates an item the manifest does not list and never widens a child's paths beyo
 rows. At most 10 children run in parallel; a stage that would fan out per finding is batched into
-at most 10 groups by affinity.
+at most 10 groups by affinity. Every spec names its delegation reason, one of the five of `context/spawn-contract.md` section 11. Class S is still delegated to one child of the owning role with a short briefing, and the parent re-runs the acceptance as the second party (D-2). A class S item closes on deterministic checks and that re-run, without an auditor dispatch (D-4).
 
```

### agents/cs-agent-security-auditor.md

```diff
@@ -62,2 +62,6 @@ and of its work item's spec apply wherever they are stricter than the rows above
 
+### Audit depth
+
+Depth follows the work class of the item (`context/spawn-contract.md` section 11). Class M gets a focused lens, the lens the spec names. Class L and class IRREVERSIBLE get a full adversarial review. Class S is not dispatched to the auditor (passive tier, D-4) unless the owner asks. At any depth, this agent never audits its own work.
+
 ### Approval and Irreversibility
```

### templates/work-item-spec.md

```diff
@@ -16,2 +16,4 @@ context/spawn-contract.md section 7, "Verdict items". Delete this comment when f
 | Single owner | `<cs-* role>` (routing: context/agent-lanes.md section 5) |
+| Work class | `<S, M, L or IRREVERSIBLE>` per context/spawn-contract.md section 11, with the high-risk item that decided it; class S needs only sections 0, 1 and 3 |
+| Delegation reason | `<one of the five named reasons of context/spawn-contract.md section 11>` |
 | Issued by | `cs-agentic-system-architect`, from the manifest approved at the gate on `<YYYY-MM-DD>` |
```

### workflows/design-ecosystem.md

```diff
@@ -6,3 +6,3 @@ Flagship 5-phase gated workflow for planning, scaffolding, authoring, and valida
 
-Enforces the canonical 5-phase protocol (Discovery, Manifest, Gate, Implementation, Review) when creating new agent ecosystems. Ensures that no directories are created, no files are modified, and no configurations are deployed without explicit human-in-the-loop (HITL) approval, and that all produced artifacts satisfy the repository's strict quality and loop safety gates.
+Enforces the canonical 5-phase protocol (Discovery, Manifest, Gate, Implementation, Review) when creating new agent ecosystems. The Change Manifest assigns every component a work class (S, M, L or IRREVERSIBLE, `context/spawn-contract.md` section 11), which the human confirms at the gate. Ensures that no directories are created, no files are modified, and no configurations are deployed without explicit human-in-the-loop (HITL) approval, and that all produced artifacts satisfy the repository's strict quality and loop safety gates.
 
@@ -69,3 +69,3 @@ The following JSON block defines the gated steps, safety parameters, and error h
       "type": "action",
-      "description": "MANIFEST: Generate a Change Manifest detailing the new skills to create, agents to configure, workflows to write, files to modify, security risks, and rollback plan.",
+      "description": "MANIFEST: Generate a Change Manifest detailing the new skills to create, agents to configure, workflows to write, files to modify, security risks, and rollback plan. Every component gets a work class (S, M, L or IRREVERSIBLE, context/spawn-contract.md section 11).",
       "irreversible": false,
```

### planning/paradigm-convergence/checks/HUB-AGT-821.py

```diff
@@ -53,2 +53,5 @@ def main():
     cur_t = raw_t.decode("utf-8").replace(cr + nl, nl)
+    # W3 (gate 3, HUB-AGT-831) adds the Work class and Delegation reason header rows; dropped from both sides
+    w3_rows = re.compile(r"^\| (Work class|Delegation reason) \|.*\n", re.M)
+    base_t, cur_t = w3_rows.sub("", base_t), w3_rows.sub("", cur_t)
 
```

### planning/paradigm-convergence/checks/HUB-AGT-823.py

```diff
@@ -72,3 +72,5 @@ def drop_observation_row(text):
     return "\n".join(ln for ln in (text or "").split("\n")
-                     if not (ln.startswith("| Observation | ") and not ln.startswith("| Observation | Value |")))
+                     if not (ln.startswith("| Observation | ") and not ln.startswith("| Observation | Value |"))
+                     # W3 (gate 3, HUB-AGT-831) adds two header rows; dropped from both sides
+                     and not ln.startswith(("| Work class | ", "| Delegation reason | ")))
 
```

### planning/paradigm-convergence/checks/HUB-AGT-824.py

```diff
@@ -23,3 +23,5 @@ def lines(rel, base=False):
     path = os.path.join(PC, "baseline-w2c", rel) if base else os.path.join(ROOT, rel)
-    return open(path, encoding="utf-8").read().replace("\r\n", "\n").split("\n")
+    # W3 (gate 3, HUB-AGT-831) adds the Work class and Delegation reason header rows; dropped from both sides
+    return [ln for ln in open(path, encoding="utf-8").read().replace("\r\n", "\n").split("\n")
+            if not ln.startswith(("| Work class | ", "| Delegation reason | "))]
 
```

### planning/paradigm-convergence/checks/HUB-ARC-824.py

```diff
@@ -67,4 +67,4 @@ def main():
                 "contract step 5: NOT PROVIDED hashes go to the evidence file, never into the stored verdict (D-HASH-1)"))
-    # 1.4.0 or a later 1.4.x (A-W2-3 raised it to 1.4.1); the frontmatter equals the newest log row
-    fm = re.search(r'^version: "(1\.4\.\d+)"$', c, re.M)
+    # 1.4.0 or later (A-W2-3 raised it to 1.4.1, W3 to 1.5.0); the frontmatter equals the newest log row
+    fm = re.search(r'^version: "(1\.(?:4|[5-9])\.\d+)"$', c, re.M)
     top = re.search(r"^\| (\d+\.\d+\.\d+) \| \d{4}-", c, re.M)
```

### planning/paradigm-convergence/checks/HUB-ARC-826.py

```diff
@@ -41,4 +41,9 @@ def main():
     res = [("A1", not miss, "step 4 names both runners, the default, D-OBS-1 and the parent-run dispatch (missing: %s)" % (miss or "none"))]
-    res.append(("A2", re.search(r'^version: "1\.4\.1"$', c, re.M) is not None and re.search(r"^\| 1\.4\.1 \| ", c, re.M) is not None,
-                "frontmatter and Change Log at 1.4.1"))
+    # 1.4.1 or later (W3 raised it to 1.5.0): the 1.4.1 row exists and the frontmatter equals the newest log row
+    fm = re.search(r'^version: "(\d+\.\d+\.\d+)"$', c, re.M)
+    top = re.search(r"^\| (\d+\.\d+\.\d+) \| \d{4}-", c, re.M)
+    res.append(("A2", fm is not None and top is not None and fm.group(1) == top.group(1)
+                and tuple(int(x) for x in fm.group(1).split(".")) >= (1, 4, 1)
+                and re.search(r"^\| 1\.4\.1 \| ", c, re.M) is not None,
+                "frontmatter equals the newest Change Log row, at 1.4.1 or later; the 1.4.1 row exists"))
     t = run([sys.executable, "-B", "-m", "unittest", "tests.test_stale_rules"])
```

## Removed lines in the HUB-TLG-831 files against baseline-w3 (parent)

```
== tests/test_subagent_briefing.py
== tests/test_gate_conformance.py
== tests/test_stale_rules.py
== tests/test_friction_bench.py
-                                            "items_without_verdict", "decisions", "escalations"]))
== scripts/friction_bench.py
-        return "/".join("%s=%s" % (k, value[k]) for k in VERDICT_KEYS)
-            "escalations"]
== skills/subagent-briefing/scripts/spawn_brief_builder.py
-        "| Briefing status | %s (generated by spawn_brief_builder.py; every QUOTED section is extracted, not retyped) |"
-           status),
```

## W3 integration (parent)

```
# W3 integration run (parent) 2026-11-09T04:16Z
OVERALL RESULT: PASS
OVERALL (incl. script contract): PASS
validate_repo exit=0
Ran 897 tests in 83.834s

OK
loop agents/cs-agent-designer.md exit=0
loop agents/cs-agent-security-auditor.md exit=0
loop agents/cs-agentic-system-architect.md exit=0
loop agents/cs-project-planner.md exit=0
loop agents/cs-prompt-engineer.md exit=0
loop agents/cs-tooling-engineer.md exit=0
hitl workflows/README.md PASS
hitl workflows/design-ecosystem.md PASS
hitl workflows/diagnose-runaway.md PASS
hitl workflows/gate-multiagent-workflow.md PASS
hitl workflows/harden-agent.md PASS
hitl workflows/project-planning-pipeline.md PASS
hitl workflows/team-development.md PASS
check agents/cs-agent-designer.md exit=0
check agents/cs-agent-security-auditor.md exit=0
check agents/cs-agentic-system-architect.md exit=0
check agents/cs-project-planner.md exit=0
check agents/cs-prompt-engineer.md exit=0
check agents/cs-tooling-engineer.md exit=0
Files: 33   Errors: 0   Warnings: 0
RESULT: PASS
HUB-ARC-831 exit=0
HUB-AGT-831 exit=0
HUB-TLG-831 exit=0
HUB-ARC-824 exit=1
HUB-ARC-826 exit=1
HUB-AGT-821 exit=0
HUB-AGT-822 exit=0
HUB-AGT-823 exit=0
HUB-AGT-824 exit=0
HUB-TLG-821 exit=0
HUB-TLG-822 exit=0
HUB-TLG-823 exit=0
HUB-TLG-824 exit=0
owner_quotes exit=0
owner_words_check exit=0

## Addendum 04:29Z
HUB-ARC-824 A3 and HUB-ARC-826 A2 pinned contract versions 1.4.x and 1.4.1; W3 (gate 3) raised the contract to 1.5.0. Both checks were copied to baseline-w3/checks/ first; they now require the frontmatter to equal the newest Change Log row, at or above their pinned version, with the pinned row present (parent check fixes, disclosed). Re-runs:
HUB-ARC-824 RESULT: PASS
HUB-ARC-826 RESULT: PASS
```

## Parent verification of the producers

```
# HUB-AGT-831 - parent evidence

- prompt sent identical to the audited brief: True
- child tool calls (transcript tool_use entries): 16
- envelope validator exit: 0
- git unchanged: True (snap exit 0)
- touched files: agents/cs-agent-security-auditor.md, agents/cs-agentic-system-architect.md, planning/paradigm-convergence/audits/HUB-AGT-831-report.md, planning/paradigm-convergence/audits/HUB-AGT-831-snap-before.json, templates/work-item-spec.md, workflows/design-ecosystem.md
- touched outside scope: none
- acceptance `py -I planning/paradigm-convergence/checks/HUB-AGT-831.py --child` exit: 0

# HUB-TLG-831 - parent evidence

- prompt sent identical to the audited brief: True
- child tool calls (transcript tool_use entries): 34
- envelope validator exit: 0
- git unchanged: True (snap exit 0)
- touched files: planning/paradigm-convergence/audits/HUB-TLG-831-report.md, planning/paradigm-convergence/audits/HUB-TLG-831-snap-before.json, scripts/friction_bench.py, skills/subagent-briefing/scripts/spawn_brief_builder.py, tests/test_friction_bench.py, tests/test_gate_conformance.py, tests/test_stale_rules.py, tests/test_subagent_briefing.py
- touched outside scope: none
- acceptance `py -I planning/paradigm-convergence/checks/HUB-TLG-831.py --child` exit: 0

```
