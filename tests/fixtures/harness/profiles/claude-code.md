# Claude Code profile (fixture)

The minimum-version table, as a profile renders it from version-floors.json.

| mechanism | claim ids | lower bound | used by |
|---|---|---|---|
| Reference and floor | D-18 | 2.1.292 | every row |
| Subagent `maxTurns` | CC-13 | 2.1.246 | CTL-04 |
| Input-redirect Read rules; `tee` checked against Edit rules | CC-54 | 2.1.257; 2.1.269 | CTL-01, CTL-09 |
| `requiredMinimumVersion` | CC-82, CC-05 | Not stated (O-08); added to the managed file later | CTL-19 |
