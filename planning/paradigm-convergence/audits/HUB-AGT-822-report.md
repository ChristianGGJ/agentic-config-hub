HUB-AGT-822, Phase 4 done. The child check `py planning/paradigm-convergence/checks/HUB-AGT-822.py --child` exits 0 with A1-A6 and A8 PASS. A7 is skipped in child mode, so the parent runs it after ARC-823. I made 4 edits in 3 files and wrote nothing else.

1. **Summary**
   - Auditor, Output Contract item 3 (N2): the table now binds `staleness`, `not coverage`. A ruled-on file with no attached hash is listed as `NOT PROVIDED`, and the parent fills it from its before-snapshot.
   - Architect, Approval and Irreversibility (N3): the lossless-relay bullet now says a relay of a child report or `verdict` `cites` the `stored` `verbatim` file, `planning/<engagement>/audits/<item>-report.md` or `-verdict.md`.
   - Architect, Phase 4 (N4): the read-back sentence is extended. The orchestrator `reads back` every write to the ledger, a spec, the manifest and every stored `verdict` file. The rule `overrides` the `harness` default of not re-reading an edited file, and a read-back matches when the text read equals the `intended text`.
   - Tooling engineer (SEC821-12): the `success_predicate` row now adds that a delivered script or tool is also observed running on real input (`observation`, `real input`), as `context/spawn-contract.md` section 6 requires.

2. **Files written (sha256)**
   - `agents/cs-agentic-system-architect.md`: 4bcefc5029035e62580c4245ac0b48d79dae2d90b861a84cc80976f397915a86
   - `agents/cs-agent-security-auditor.md`: a20cff4cdba3585b4dd3478ba84ecf37ded8ee0e99c7112f99d286493165b142
   - `agents/cs-tooling-engineer.md`: 89e768f9c698f27fcf59264302f03e1cc613575ef8b1cd6646437a94fded23c6

3. **Checks run**
   - `py planning/paradigm-convergence/checks/HUB-AGT-822.py --child` exited 0; 0 is the pass code.

4. **Acceptance**
   - A1 PASS, A2 PASS, A3 PASS, A4 PASS (loop_auditor >= 90), A5 PASS, A6 PASS, A8 PASS.
   - A7 is NOT_APPLICABLE for the child. The spec makes it a parent-only check after ARC-823 (decision D-ESC-1).

5. **Deviations**: none. Frontmatters are unchanged, the W1 clauses remain, and all text is ASCII.

6. **Open risks**: none new.

7. **Awaiting a human order**: none. No git write was made. The generated registration needs the parent's recompile (ARC-823).

```json
{"envelope_version": "1.0", "work_item": "HUB-AGT-822", "producer": "cs-agent-designer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "agents/cs-agentic-system-architect.md", "sha256": "4bcefc5029035e62580c4245ac0b48d79dae2d90b861a84cc80976f397915a86"}, {"path": "agents/cs-agent-security-auditor.md", "sha256": "a20cff4cdba3585b4dd3478ba84ecf37ded8ee0e99c7112f99d286493165b142"}, {"path": "agents/cs-tooling-engineer.md", "sha256": "89e768f9c698f27fcf59264302f03e1cc613575ef8b1cd6646437a94fded23c6"}], "checks_run": [{"command": "py planning/paradigm-convergence/checks/HUB-AGT-822.py --child", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS"}, {"row": "A6", "result": "PASS"}, {"row": "A7", "result": "NOT_APPLICABLE", "reason": "parent-only check run after ARC-823 recompiles the registration; skipped in --child mode per decision D-ESC-1"}, {"row": "A8", "result": "PASS"}], "deviations": [], "open_risks": [], "awaiting_human_order": []}
```