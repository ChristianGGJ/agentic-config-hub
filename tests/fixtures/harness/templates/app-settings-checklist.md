# App settings checklist (fixture)

- [ ] The Request Review preset is selected.
- [ ] The Artifact review policy is Request review.
- [ ] No Always Proceed preset is used.

Red-line controls: a cell names a key or rule that a template JSON holds, or says
UNAVAILABLE for what the templates do not bind:

| control | claude-code | antigravity |
|---|---|---|
| CTL-01 | permissions.deny in the managed file | permissions.deny in the agy settings |
| CTL-02 | permissions.ask in the managed file | permissions.ask in the agy settings |
| CTL-03 | UNAVAILABLE in the templates (tools and disallowedTools of the compiled agent file carry it) | UNAVAILABLE in the templates (tools of the compiled agent file carries it) |
| CTL-04 | UNAVAILABLE in the templates (maxTurns of the compiled agent file carries it) | UNAVAILABLE |
| CTL-05 | UNAVAILABLE in the templates (--max-budget-usd on the launch line carries it) | UNAVAILABLE |
