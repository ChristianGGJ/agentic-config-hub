# HUB-SEC-944 Supplemental Evidence (D-HASH-1)

Parent-recorded SHA-256 digest for the single file read by `cs-agent-security-auditor` (`7e6660cf-600e-4bc6-850d-8f8257329ec9`) that was listed as `NOT PROVIDED` in `planning/upstream-ai-standard/audits/HUB-SEC-944-verdict.md` Section 3 (outside the 15 digests in `HUB-SEC-944-files.txt`):

| Path | sha256 |
|---|---|
| `planning/upstream-ai-standard/specs/HUB-SEC-944.md` | `5697c672edb877e2bfa833e0c46fb5627127c0ccf0b31f06b2ce62fe8f7feebc` |

## Pre-Snap & Integrity Verification

- `HUB-SEC-944-pre-snap.json` verified after subagent completion: `HEAD`, `refs`, `stash`, `worktree`, `.git/config`, `.git/hooks`, `eco_hashes` (`3516` files), and all `15` core deliverable SHA-256 digests in `HUB-SEC-944-files.txt` matched 100%.
- `status_lines` delta consisted exclusively of `?? planning/upstream-ai-standard/audits/HUB-SEC-944-pre-snap.json`.
- `handoff_envelope_validator.py` on `HUB-SEC-944-verdict.md` returned only `ENV004: 1` (`success_predicate with no checks`), expected for a read-only Defensive Isolation auditor.
