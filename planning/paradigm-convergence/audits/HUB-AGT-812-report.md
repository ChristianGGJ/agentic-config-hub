HUB-AGT-812 Phase 4 is done. `py planning/paradigm-convergence/checks/HUB-AGT-812.py --child` exits 0, with A1-A7 PASS and A8 skipped in child mode. Exit condition fired: success_predicate.

**Summary.** I added three rules to the architect and one to the auditor, all in my own words. Both frontmatters and every other section are unchanged.
- **Architect, IMP-05 (Approval and Irreversibility):** a "Lossless gate relay" bullet. Gates, consent requests and child escalations are relayed to the owner whole, "never summarized, reordered, merged or omitted". Any summary that follows is labeled as the orchestrator's own.
- **Architect, IMP-06 (Phase 4):** one sentence saying the orchestrator "reads back" every write it makes to the `ledger` and to a `spec` (and the manifest). It records nothing as done until the read-back matches.
- **Architect, IMP-11 (Output Contract item 9):** the commit cuts follow the `work unit`, each with its files and a conventional-commit message. They are proposals for the owner's per-action order and are never executed.
- **Auditor, IMP-07 (Output Contract):** a new item 3, "Audited files", a table of path and `sha256` for every file the verdict rules on. It mirrors spawn-contract section 7 step 5: the parent compares the hashes, and a mismatch makes the verdict stale and forces a re-audit. A verdict without the table is malformed and rejected on sight. The auditor has no shell, so it copies the hashes the parent attached and says so. The verdict line is now item 4 and the open questions are item 5.

**Files written (sha256)**
- `agents/cs-agentic-system-architect.md`: 5837694d556515e221a1bb82156d05df97aeea341f4a0cda87634ddd1eb39161
- `agents/cs-agent-security-auditor.md`: 935a6421dd7b67306c2a30f76ea4abb3e7fecc1d946cabbb6f4cfff73b2077f9

**Checks run**
- `py planning/paradigm-convergence/checks/HUB-AGT-812.py --child`: exit 0, which counts as a pass.
- Inside that script, A5 ran `loop_auditor.py --min-score 90` on both files (0, 0), A6 found no new non-ASCII line, and A7 found both frontmatters unchanged.
- A first run of my edit script failed because `python` is not on PATH in the Bash tool (`py` is). It wrote nothing; the edits went in on the `py` run.

**Acceptance**
- A1: PASS
- A2: PASS
- A3: PASS
- A4: PASS
- A5: PASS
- A6: PASS
- A7: PASS
- A8: NOT_APPLICABLE. It is parent-only and runs after the ARC-812c registration recompile (D-ESC-1).

**Deviations.** None. I touched only the two granted files and preserved each file's existing line endings.

**Open risks**
- LOW, owner cs-agentic-system-architect: `.claude/agents/` and `.agents/` are now stale for both agents until ARC-812c recompiles. Run `validate_repo.py` (A8) only after that.

**Awaiting a human order.** None. I ran no git write.

```json
{"envelope_version": "1.0", "work_item": "HUB-AGT-812", "producer": "cs-agent-designer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "agents/cs-agentic-system-architect.md", "sha256": "5837694d556515e221a1bb82156d05df97aeea341f4a0cda87634ddd1eb39161"}, {"path": "agents/cs-agent-security-auditor.md", "sha256": "935a6421dd7b67306c2a30f76ea4abb3e7fecc1d946cabbb6f4cfff73b2077f9"}], "checks_run": [{"command": "py planning/paradigm-convergence/checks/HUB-AGT-812.py --child", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS"}, {"row": "A6", "result": "PASS"}, {"row": "A7", "result": "PASS"}, {"row": "A8", "result": "NOT_APPLICABLE", "reason": "parent-only; runs after the ARC-812c registration recompile (D-ESC-1)"}], "deviations": [], "open_risks": [{"risk": "Compiled copies under .claude/agents and .agents are stale until ARC-812c recompiles", "severity": "LOW", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}
```