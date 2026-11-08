# HUB-SEC-811 attachment - tool output the parent ran (2026-11-08)

## Diffs against the baseline copies

### templates/work-item-spec.md

```diff
--- planning/paradigm-convergence/baseline/templates/work-item-spec.md	2026-10-16 22:07:10.674887200 -0600
+++ templates/work-item-spec.md	2026-11-08 15:23:27.469347700 -0600
@@ -21,6 +21,24 @@
 | Ledger state at issue | `assigned`, cycles 0/3, score `-` |
 | Budget | 40 tool calls (30 child + 10 parent verification), or 60 for the control plane (context/spawn-contract.md section 6); `max_iterations` 3 |
 
+## 0. Original request
+
+Paste the owner's request, order or gate answer **verbatim**, in the owner's own language, as a
+quote block that carries its date and channel (chat, gate, ticket). One quote per order. The quote
+is **immutable** once the spec is issued: when the owner changes the order, append the new words as
+a new dated quote below; never edit them into the old one. Then derive the requirements in the
+table below. Each S# quotes the fragment of the owner's words it comes from, so every later
+criterion can be traced to what the owner actually said. If section 0 and section 2 disagree,
+section 0 wins: escalate to the owner instead of choosing between them.
+
+> `<the owner's words, exactly as given>`
+> - `<YYYY-MM-DD>`, `<chat | gate | ticket>`
+
+| S# | Owner's words (verbatim quote) | Requirement derived for this item |
+|---|---|---|
+| S1 | `<fragment of the quote above>` | `<what this item must therefore do>` |
+| S2 | `<fragment of the quote above>` | `<what this item must therefore do>` |
+
 ## 1. Scope
 
 **Files written by the owner:** `<path>`, `<path>`. Concrete file paths only, no wildcards: the
@@ -36,10 +54,16 @@
 
 ## 3. Acceptance
 
-| # | Criterion (machine-checkable) | Check |
-|---|---|---|
-| A1 | `<observable property>` | `<command>` exits `<code>` |
-| A2 | `<observable property>` | `<command>` exits `<code>` |
+Size the tests by the request, not by habit: one RED test per requested rule (a failing-first test
+covering the cases that rule names), one regression test per touched option (proof that each
+existing command, option or interface the change touches still behaves as before), and
+no other cases. The `Proves` column names the S# ids a row proves; a row that proves no S# (a regression
+guard, a contract check) says `guard`.
+
+| # | Proves | Criterion (machine-checkable) | Check |
+|---|---|---|---|
+| A1 | `S1` | `<observable property>` | `<command>` exits `<code>` |
+| A2 | `guard` | `<observable property>` | `<command>` exits `<code>` |
 
 **Acceptance command** (the parent re-runs this, never the child's own list):
 
```

### skills/spec-driven-workflow/SKILL.md

```diff
--- planning/paradigm-convergence/baseline/skills/spec-driven-workflow/SKILL.md	2026-07-11 18:08:17.296057600 -0600
+++ skills/spec-driven-workflow/SKILL.md	2026-11-08 15:23:08.901442700 -0600
@@ -176,6 +176,7 @@
 2. Each edge case becomes a test case.
 3. Tests are stubs — they define the assertion but not the implementation.
 4. All tests MUST fail initially (red phase of TDD).
+5. Size the test set by the request, not by habit: one RED test per requested rule (a failing-first test covering the cases that rule names), one regression test per touched option (proof that each existing command, option or interface the change touches still behaves as before), and no other cases.
 
 **Exit criteria:** You have a test file where every test fails with "not implemented" or equivalent.
 
```

### skills/subagent-briefing/assets/briefing-config.hub.json

```diff
--- planning/paradigm-convergence/baseline/skills/subagent-briefing/assets/briefing-config.hub.json	2026-10-16 22:04:46.034929700 -0600
+++ skills/subagent-briefing/assets/briefing-config.hub.json	2026-11-08 15:34:32.405955900 -0600
@@ -77,6 +77,7 @@
   "git_rule_id": "S1",
   "work_item_pattern": "^HUB-[A-Z]{2,4}-[0-9]{3}$",
   "spec_sections": [
+    "0. Original request",
     "1. Scope",
     "2. Content",
     "3. Acceptance"
```

### skills/subagent-briefing/scripts/spawn_brief_builder.py

```diff
--- planning/paradigm-convergence/baseline/skills/subagent-briefing/scripts/spawn_brief_builder.py	2026-10-18 01:15:28.654702800 -0600
+++ skills/subagent-briefing/scripts/spawn_brief_builder.py	2026-11-08 15:34:32.405955900 -0600
@@ -138,7 +138,10 @@
         if part is None:
             raise lib.RefusalError("the spec has no section '%s'" % heading)
         spec_quotes.append(part)
-    own_rows, other_rows = lib.labeled_tokens(spec_quotes[0], config["spec_scope_label"])
+    scope_quote = next((q for q in spec_quotes if config["spec_scope_label"] in q), None)
+    if scope_quote is None:
+        raise lib.RefusalError("no configured spec section carries the scope line '%s'" % config["spec_scope_label"])
+    own_rows, other_rows = lib.labeled_tokens(scope_quote, config["spec_scope_label"])
     gated_rows = lib.row_tokens(lib.spec_field(spec_text, "Gated files"))
     gated = lib.gated_globs(quote("gated"))
     for path in args.paths:
```

### skills/subagent-briefing/SKILL.md

```diff
--- planning/paradigm-convergence/baseline/skills/subagent-briefing/SKILL.md	2026-10-18 23:13:01.143376200 -0600
+++ skills/subagent-briefing/SKILL.md	2026-11-08 15:43:44.184015800 -0600
@@ -103,6 +103,17 @@
 the `--json` output. Parent remarks (`--remarks`) and tool output for a child without a shell
 (`--attach`) go under headings that say they are not ground truth.
 
+### The owner's original request
+
+A briefing quotes the owner's own words, not a summary of them. Section `0. Original request` of
+the work-item spec holds the request verbatim, and the builder quotes it byte for byte ahead of the
+scope, as the first of the configured `spec_sections`. The builder finds the scope by its heading
+(`1. Scope`), never by its position in that list, so the order of the sections is free. A spec
+that lacks section 0 is refused (exit 2) with a message naming the missing heading, and a briefing
+whose owner quote differs from the spec fails the auditor under SB15, which covers every configured
+section. The reason: each paraphrase between the owner and the worker loses requirements, and a
+worker that never reads the owner's words can satisfy the spec while missing the request.
+
 ## What the builder refuses (exit 2)
 
 | Refusal | Why |
```

### tests/test_subagent_briefing.py

```diff
--- planning/paradigm-convergence/baseline/tests/test_subagent_briefing.py	2026-11-07 21:33:57.011770500 -0600
+++ tests/test_subagent_briefing.py	2026-11-08 15:35:14.173580500 -0600
@@ -58,6 +58,10 @@
 | Gated files | {gated} |
 | Budget | 40 tool calls; `max_iterations` 3 |
 
+## 0. Original request
+
+> 2026-11-08, chat: "test request"
+
 ## 1. Scope
 
 **Files written by the owner:** {scope}.
@@ -611,5 +615,56 @@
         self.assertEqual(code, 2)
 
 
+ORIGINAL_SPEC = os.path.join(FIXTURES, "original-request-spec.md")
+
+
+class OriginalRequestTests(Base):
+    def brief(self, spec, paths=("scripts/model_map.json",)):
+        argv = ["--config", CONFIG, "--root", ROOT, "--parent", ORCH, "--role", TOOLING,
+                "--work-item", "HUB-TLG-921", "--spec", spec, "--phase", "4", "--json"]
+        for path in paths:
+            argv += ["--paths", path]
+        code, out, err = run(builder, argv)
+        return code, json.loads(out) if out.strip() else {}, err + out
+
+    def fixture_text(self):
+        with open(ORIGINAL_SPEC, encoding="utf-8", newline="") as handle:
+            return handle.read().replace("\r\n", "\n")
+
+    def test_section_zero_is_quoted_byte_for_byte(self):
+        code, result, err = self.brief(ORIGINAL_SPEC)
+        self.assertEqual(code, 0, err)
+        quote = lib.find_section(self.fixture_text(), "0. Original request")
+        self.assertIn(lib.demote_headings(quote), result["briefing"])
+        self.assertEqual(self.audit(result["briefing"], TOOLING, spec=ORIGINAL_SPEC), set())
+
+    def test_a_spec_without_section_zero_is_refused(self):
+        stripped = re.sub(r"^## 0\. Original request\n.*?(?=^## 1\. Scope)", "", self.fixture_text(),
+                          flags=re.M | re.S)
+        path = os.path.join(self.tmp, "no-section-zero.md")
+        with open(path, "w", encoding="utf-8", newline="\n") as handle:
+            handle.write(stripped)
+        code, result, err = self.brief(path)
+        self.assertEqual(code, 2)
+        self.assertIn("Original request", err)
+
+    def test_an_altered_owner_quote_fires_sb15(self):
+        code, result, err = self.brief(ORIGINAL_SPEC)
+        altered = result["briefing"].replace("sin parafrasear", "con parafrasis", 1)
+        self.assertNotEqual(altered, result["briefing"])
+        self.assertIn("SB15", self.audit(altered, TOOLING, spec=ORIGINAL_SPEC))
+
+    def test_granted_paths_still_parse_from_scope_with_section_zero_first(self):
+        code, result, err = self.brief(ORIGINAL_SPEC)
+        self.assertEqual(code, 0, err)
+        self.assertIn("- `scripts/model_map.json`", result["briefing"])
+        self.assertEqual(lib.load_config(CONFIG)["spec_sections"][0], "0. Original request")
+
+    def test_paths_outside_the_scope_line_are_still_refused(self):
+        code, result, err = self.brief(ORIGINAL_SPEC, paths=("scripts/other.py",))
+        self.assertEqual(code, 2)
+        self.assertIn("is not on the spec's", err)
+
+
 if __name__ == "__main__":
     unittest.main()
```

### skills/subagent-briefing/assets/fixtures/original-request-spec.md (new file)

Not inlined: it is a complete work-item spec and its field rows would read as this briefing's. Read it from disk.

## Acceptance re-runs (parent)

### py planning/paradigm-convergence/checks/HUB-AGT-811.py
```
A1 PASS - headings 0-6 present, in order, section 0 before Scope
A2 PASS - section 0 requires a verbatim, immutable quote
A3 PASS - an S# table header naming a verbatim quote, before Acceptance
A4 PASS - acceptance table header carries the Proves column
A5 PASS - testing-cardinality rule in both files
A6 PASS - template ASCII; SKILL.md adds no non-ASCII line (baseline 22)
A7 PASS - header field rows intact; SKILL.md adds no hub-path reference (skill stays self-contained)
A8 PASS - validate_repo.py exit 0 (got 0)
RESULT: PASS
exit=0
```

### py planning/paradigm-convergence/checks/HUB-TLG-811.py
```
A1 PASS - config lists '0. Original request'
A2 PASS - spec with section 0: built (0), quoted byte for byte (True), strict audit PASS (0)
A3 PASS - spec without section 0 refused, naming it (exit 2)
A4 PASS - altered owner quote fires SB15 (exit 1)
A5 PASS - briefing suite green (0) with >= 3 new tests (42 -> 47)
A6 PASS - script contract --strict on the changed scripts and test (0)
A7 PASS - full suite green (0)
A8 PASS - validate_repo.py exit 0 (0)
A9 PASS - SKILL.md documents section 0: named, verbatim, refusal; no new templates/ path
RESULT: PASS
exit=0
```

## Registration after ARC-812a/b (per agent, --check)
```
agents/cs-agent-designer.md exit=0
agents/cs-agent-security-auditor.md exit=0
agents/cs-agentic-system-architect.md exit=0
agents/cs-project-planner.md exit=0
agents/cs-prompt-engineer.md exit=0
agents/cs-tooling-engineer.md exit=0
```

## Unchanged scripts (sha256 equal to baseline)
```
skills/subagent-briefing/scripts/spawn_prompt_auditor.py unchanged
skills/subagent-briefing/scripts/briefing_lib.py unchanged
```
