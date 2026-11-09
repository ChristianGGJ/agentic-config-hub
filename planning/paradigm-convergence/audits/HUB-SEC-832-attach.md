# HUB-SEC-832 attachment - tool output the parent ran (2026-11-09T05:09Z)

Read the builder, the tests and the checks from disk. Before-copies are in planning/paradigm-convergence/baseline-w3b/.

## sha256 of every path on the spec's Reviewed line

```
13a139064d11d628bac16f0d748c069a8451a29a77ee22cdef232418cdfa0661  context/spawn-contract.md
cdd3ccd93bde886f37ed70f7259b28d5714f35fd54c03f5a4ad8e13321487590  AGENTS.md
d1e77e31bed2f08aef5494624d503670cc1af1fba3a242920fce4016832b697e  planning/paradigm-convergence/specs/HUB-ARC-832.md
684bc0397514cb30f42d3e062977bc4b9602d7251ea0e3060b92df3703a7b2d9  planning/paradigm-convergence/manifest-w3.md
b5c07c88faf0bdec483995caac44fa9495ce67825f50bdc26ae8535e2674436f  planning/paradigm-convergence/checks/HUB-ARC-831.py
dd3de5ca09a15b4d3334c906505c68f3a02f2f132a75a5e59f6f14802888299a  agents/cs-agentic-system-architect.md
386d470ba380f1a3c26a6d1f26c7feb915af442f82d0f59b653ccfb59d849bc7  templates/work-item-spec.md
c4f7773dc8c59e4848c26edaeb69dfe063523d4cad0ece28166358531ea0018d  skills/subagent-briefing/scripts/spawn_brief_builder.py
b13c268abf1d2270f747085c568d4b3eddb514c676f1d438bea4c21cd4c3ff24  tests/test_subagent_briefing.py
29b2cc1dbb05df27069132cc82277c26ba91ef6b8134763c89a4380a6f3cbfc8  planning/paradigm-convergence/checks/HUB-ARC-833.py
f050892b6fb392adf8c02a2b7d17b01bb52828509303e1132c05a29f6132a224  planning/paradigm-convergence/checks/HUB-AGT-832.py
1d7b49c8df16e7ff07c4e0f1a341909b384ee57c329f2deb9a8562c965b8fa12  planning/paradigm-convergence/checks/HUB-TLG-832.py
c517d5d3bbbe66d689c9ebac671ec00adebb016d753e1c2ecd4217ee448f65b5  planning/paradigm-convergence/audits/ARC-834a-diff.json
ecdafc19b16f0f88c619a119b475e6d767a0e3eb25073ad3521b76493e3982fa  planning/paradigm-convergence/audits/ARC-834b-diff.json
57e715479623fcbb0c56e809a9c88efa4bd10cc3d6f917a8038d23d96c28a2cd  planning/paradigm-convergence/audits/HUB-TLG-832-observation.txt
c83a6eae90853d898f6825fb8caff2c75493f00d82a6dea69a3b67aa3e6484a6  planning/paradigm-convergence/specs/HUB-ARC-833.md
f71b24393213655a9b0bd1afab7a9d95bd06fe8c558feb71e0bb153e0806ff99  planning/paradigm-convergence/specs/HUB-AGT-832.md
2ad97c9ab81c23d7110c475e3b5b95e9b91bf38436cc5a32bd4d638f6993d381  planning/paradigm-convergence/specs/HUB-TLG-832.md
2c8e78e9cc2be7c7be8901c78487af843bfe5a4083be37c65f8b6b27ed2f6cb9  planning/paradigm-convergence/specs/HUB-ARC-834.md
b93aab606d23085be93afaf9d5f13afac35fb5340480004fff602a96dab9b095  planning/paradigm-convergence/audits/HUB-SEC-831-verdict.md
702d364a48bbb769114ae519c83da97816465af5d93076faabfaf489ccbe334b  planning/paradigm-convergence/audits/W3-integration-b.txt
```

## Diffs against baseline-w3b

### context/spawn-contract.md

```diff
@@ -2,3 +2,3 @@
 name: "agentic-config-hub-spawn-contract"
-version: "1.5.0"
+version: "1.5.1"
 description: "Who may spawn a subagent in agentic-config-hub, how deep, with which briefing, and what the parent verifies when the child returns"
@@ -152,3 +152,5 @@ after steps 2 and 3, so its own files never read as the child's.
    before-snapshot, into `planning/<engagement>/audits/<item>-evidence.md` under "Hashes for NOT
-   PROVIDED rows", never into the stored verdict, which stays verbatim (decision D-HASH-1).
+   PROVIDED rows", never into the stored verdict, which stays verbatim (decision D-HASH-1). A class S
+   item is the one exception: it is not sent to the auditor and closes on the parent's re-run of
+   step 4 (section 11, D-4).
 
@@ -235,3 +237,3 @@ higher class applies. Discovery may raise a class; it never lowers one without t
 |---|---|---|---|---|---|---|
-| **S** | Passes the resume test (below), is reversible, stays inside one lane and names no high-risk item | An inline manifest in chat: the owner's request verbatim, the files, the acceptance check; a spec with sections 0, 1 and 3 | The owner's explicit reply to the inline manifest, recorded in the words of record (D-1 a) | One delegated child of the owning role with a short briefing; the parent re-runs the acceptance as the second party (D-2 b) | Passive: deterministic checks and the parent's re-run, no auditor dispatch (D-4) | The acceptance re-run by the second party and every gate green |
+| **S** | Passes the resume test (below), is reversible, stays inside one lane and names no high-risk item | An inline manifest in chat: the owner's request verbatim, the files, the acceptance check; a spec with sections 0 to 3, whose short briefing is the one the builder generates from it | The owner's explicit reply to the inline manifest, recorded in the words of record (D-1 a) | One delegated child of the owning role with a short briefing; the parent re-runs the acceptance as the second party (D-2 b) | Passive: deterministic checks and the parent's re-run, no auditor dispatch (D-4) | The acceptance re-run by the second party and every gate green |
 | **M** | Fails the resume test, or names one high-risk item | A spec with section 0, S# and A# rows | A hard gate on the manifest | One child per item | The auditor, with a focused lens | Conformance and a verdict bound to sha256 |
@@ -248,3 +250,4 @@ command count and the length of a todo list never decide a class.
 **For every class.** Every irreversible action is gated per action, whatever the class (I8). An S
-item never closes without the second party's re-run of its acceptance (I2). No class changes S1-S9.
+item never closes without the second party's re-run of its acceptance (I2). An item the
+orchestrator owns is never class S: it has no child to be its second party. No class changes S1-S9.
 
@@ -260,2 +263,3 @@ the parent spot-checks those references instead of re-reading everything.
 |---|---|---|---|
+| 1.5.1 | 2026-11-08 | Section 7 step 5: a class S item is not sent to the auditor and closes on the parent's re-run (D-4). Section 11: a class S spec carries sections 0 to 3 and its short briefing is the builder's output; an item the orchestrator owns is never class S (HUB-SEC-831 SEC831-01, 02, 03; amendment A-W3-1, HUB-ARC-833). | ChristianGGJ |
 | 1.5.0 | 2026-11-08 | Section 11: work classes S, M, L and IRREVERSIBLE (resume test, six high-risk items, when unclear the higher class); gate, executor, audit depth and done per class from the owner's decisions D-1 (a), D-2 (b) and D-4 at gate 3; delegation only for a named reason (paradigm-convergence W3, HUB-ARC-831; IMP-15, 16, 17). | ChristianGGJ |
```

### AGENTS.md

```diff
@@ -22,4 +22,5 @@ only the rules every harness must see.
   is unchanged, derives the touched files itself, re-runs the acceptance command and sends the
-  artifact to `cs-agent-security-auditor`. Nobody audits their own work (`context/spawn-contract.md`
-  section 7).
+  artifact to `cs-agent-security-auditor`, except a class S item, which closes on that re-run
+  (`context/spawn-contract.md` section 11, D-4). Nobody audits their own work
+  (`context/spawn-contract.md` section 7).
 - The engagement's ledger has one writer, the orchestrator (`context/spawn-contract.md` section 9).
```

### planning/paradigm-convergence/specs/HUB-ARC-832.md

```diff
@@ -7,2 +7,3 @@
 | Single owner | `cs-agentic-system-architect` |
+| Work class | M (contracts others consume: high-risk item 3, the registration other roles load; never S, the orchestrator owns it) |
 | Issued by | `cs-agentic-system-architect`, from W3 approved at gate 3 on `2026-11-08` (`manifest-w3.md`, row HUB-ARC-832) |
@@ -62,2 +63,3 @@ Restore the sources from `baseline-w3/` and recompile. No commit by any agent.
 | r1 | 2026-11-08 | Issued before step a; section 0 and the wave row corrected right after step a ran (a substitution error, disclosed) |
+| r2 | 2026-11-08 | Work class row added (HUB-SEC-831 SEC831-04; amendment A-W3-1) |
 
```

### planning/paradigm-convergence/checks/HUB-ARC-831.py

```diff
@@ -63,3 +63,5 @@ def main():
     v = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "validate_repo.py")])
-    ok5 = (fm is not None and fm.group(1) == "1.5.0" and top is not None and top.group(1) == "1.5.0"
+    # 1.5.0 or later (A-W3-1 raised it to 1.5.1): the 1.5.0 row exists and the frontmatter equals the newest log row
+    ok5 = (fm is not None and top is not None and fm.group(1) == top.group(1)
+           and tuple(int(x) for x in fm.group(1).split(".")) >= (1, 5, 0) and re.search(r"^\| 1\.5\.0 \| ", c, re.M) is not None
            and non_ascii(CONTRACT) <= non_ascii(BASE) and t == 0 and v == 0)
```

### agents/cs-agentic-system-architect.md

```diff
@@ -265,4 +265,5 @@ field against spawn-contract section 8), bound to the briefed role and work
 item; confirm the git snapshot; derive the touched files; re-run the spec's acceptance command
-(never the child's own list); send the artifact to `cs-agent-security-auditor`; store the verdict
-verbatim; only then update the ledger. A claim that cannot be verified is escalated to the human,
+(never the child's own list); send the artifact to `cs-agent-security-auditor`, except a class S
+item, which is not sent and closes on that re-run (`context/spawn-contract.md` section 11, D-4);
+store the verdict verbatim; only then update the ledger. A claim that cannot be verified is escalated to the human,
 never recorded as done.
```

### templates/work-item-spec.md

```diff
@@ -16,3 +16,3 @@ context/spawn-contract.md section 7, "Verdict items". Delete this comment when f
 | Single owner | `<cs-* role>` (routing: context/agent-lanes.md section 5) |
-| Work class | `<S, M, L or IRREVERSIBLE>` per context/spawn-contract.md section 11, with the high-risk item that decided it; class S needs only sections 0, 1 and 3 |
+| Work class | `<S, M, L or IRREVERSIBLE>` per context/spawn-contract.md section 11, with the high-risk item that decided it; class S needs sections 0 to 3 and never applies to an item the orchestrator owns |
 | Delegation reason | `<one of the five named reasons of context/spawn-contract.md section 11>` |
```

### skills/subagent-briefing/scripts/spawn_brief_builder.py

```diff
@@ -64,3 +64,5 @@ def envelope_shapes(config):
 CLASS_RE = re.compile(r"^\s*`?(S|M|L|IRREVERSIBLE)\b")
-RISK_MARK_RE = re.compile(r"\([1-6]\)")
+FENCE_RE = re.compile(r"^[ \t]*(?:`{3,}|~{3,})[^\n]*\n(.*?)^[ \t]*(?:`{3,}|~{3,})[ \t]*$", re.M | re.S)
+PLACEHOLDER_RE = re.compile(r"<[^<>]+>")
+RISK_MARK_RE =re.compile(r"\([1-6]\)")
 RISK_PHRASE_RE = re.compile(r"data or irreversible effects|\bsecurity\b|contracts others consume|\bconcurrency\b|"
@@ -90,5 +92,15 @@ def check_work_class(spec_text):
         accept = lib.find_section(spec_text, "3. Acceptance") or ""
-        if "Acceptance command" not in accept:
+        label = accept.find("Acceptance command")
+        if label < 0:
             raise lib.RefusalError("the spec's Work class row says S but section 3 has no Acceptance command "
                                    "block for the second party to re-run")
+        block = FENCE_RE.search(accept, label)
+        first = ""
+        if block:
+            lines = [ln.strip() for ln in block.group(1).splitlines() if ln.strip()]
+            first = lines[0] if lines else ""
+        if not first or PLACEHOLDER_RE.search(first):
+            raise lib.RefusalError("the spec's Work class row says S but its Acceptance command has no real "
+                                   "command (a fenced block whose first line is a command, not empty and not a "
+                                   "placeholder) for the second party to re-run")
     elif klass == "IRREVERSIBLE":
```

### planning/paradigm-convergence/manifest-w3.md (section 1 only)

```diff
```

## Removed lines in tests/test_subagent_briefing.py against baseline-w3b

```
-    def classed(self, cell, reason=None, gated="none", accept=True, rollback=None):
-            text = text.replace("| # | Criterion", "**Acceptance command**\n\n| # | Criterion", 1)
```

## W3 integration after A-W3-1 (parent)

```
# W3 integration after A-W3-1 (parent) 2026-11-09T04:56Z
OVERALL RESULT: PASS
OVERALL (incl. script contract): PASS
validate_repo exit=0
Ran 900 tests in 84.607s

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
Files: 32   Errors: 0   Warnings: 0
RESULT: PASS
HUB-ARC-833 exit=0
HUB-AGT-832 exit=0
HUB-TLG-832 exit=0
HUB-ARC-831 exit=0
HUB-AGT-831 exit=0
HUB-TLG-831 exit=0
HUB-ARC-824 exit=0
HUB-ARC-826 exit=0
HUB-AGT-821 exit=0
HUB-AGT-822 exit=0
HUB-AGT-823 exit=0
HUB-AGT-824 exit=0
HUB-TLG-822 exit=0
HUB-TLG-823 exit=0
HUB-TLG-824 exit=0
owner_quotes exit=0
owner_words_check exit=0
```

## Parent verification of the producers

```
# HUB-AGT-832 - parent evidence

- prompt sent identical to the audited brief: True
- child tool calls (transcript tool_use entries): 7
- envelope validator exit: 0
- git unchanged: True (snap exit 0)
- touched files: agents/cs-agentic-system-architect.md, planning/paradigm-convergence/audits/HUB-AGT-832-report.md, planning/paradigm-convergence/audits/HUB-AGT-832-snap-before.json, templates/work-item-spec.md
- touched outside scope: none
- acceptance `py -I planning/paradigm-convergence/checks/HUB-AGT-832.py --child` exit: 0

# HUB-TLG-832 - parent evidence

- prompt sent identical to the audited brief: True
- child tool calls (transcript tool_use entries): 13
- envelope validator exit: 0
- git unchanged: True (snap exit 0)
- touched files: planning/paradigm-convergence/audits/HUB-TLG-832-report.md, planning/paradigm-convergence/audits/HUB-TLG-832-snap-before.json, skills/subagent-briefing/scripts/spawn_brief_builder.py, tests/test_subagent_briefing.py
- touched outside scope: none
- acceptance `py -I planning/paradigm-convergence/checks/HUB-TLG-832.py --child` exit: 0

```
