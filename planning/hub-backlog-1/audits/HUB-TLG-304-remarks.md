Parent remarks (not ground truth; the spec governs):
1. Working directory: the hub root. Every path in the envelope is hub-relative. Compute each sha256 of the envelope with an inline py -c command that uses hashlib; never type a hash by hand. The dod_rows are A1 to A4. Write the report in English.
2. success_predicate requires an empty deviations list and passing checks. List under checks_run only commands you ran yourself, each with its real exit code and the expected one. If one did not exit as expected, do not declare success_predicate: explain it and fire escalation_trigger.
3. Shell: py and python are pre-approved, and so are cp, mkdir, sha256sum, ls and cd. Always run Python with -B. No heredocs; use the Edit tool for changes.
4. Never write the hub registration (no compile against the hub root). Running the parity check against the hub is read-only and allowed. These two files were never committed (another engagement); you change them, nothing else of that engagement.
5. Before you report, run your acceptance command from the hub root and record its real exit code under checks_run (expected_exit_code 0). It takes several minutes. Nothing under the planning folder is yours.
6. Budget: 45 turns. If you reach it, stop and report what is done and what is not.
