# HUB-SEC-943 Supplemental Evidence (D-HASH-1)

Parent-recorded SHA-256 digests for the four additional ground-truth files read by `cs-agent-security-auditor` (`2b092a96-1b2e-4449-91b0-eba7a09ba6b7`) that were listed as `NOT PROVIDED` in `planning/upstream-ai-standard/audits/HUB-SEC-943-verdict.md` Section 3 (outside the 12 core deliverables in `HUB-SEC-943-files.txt`):

| Path | sha256 |
|---|---|
| `standards/upstream-agentic-standard/conformance/schemas/design-package.schema.json` | `19d68b47dc733392dee4d539603ff6ae74ce83459ca3b572d07749181907abe9` |
| `standards/upstream-agentic-standard/conformance/schemas/domain-data-model.schema.json` | `5fc7bcc956bd0daffb20f0e4dfb99613dafe43e152038d68e102c2727f0940f8` |
| `standards/upstream-agentic-standard/conformance/README.md` | `4147ffa0bdb6917abb0fbf7ca65ce4645c5158e54673b86976f7b3ef81cb4eb7` |
| `planning/upstream-ai-standard/manifest-w4.2.md` | `d05c8f64e3b1da25fedecf8ca03517dae5afeab721ee3f433f2f1042d0241363` |

## Pre-Snap & Integrity Verification

- `HUB-SEC-943-pre-snap.json` verified after subagent completion: `HEAD`, `refs`, `stash`, `worktree`, `.git/config`, `.git/hooks`, `eco_hashes` (`3516` files), and all `12` core deliverable SHA-256 digests in `HUB-SEC-943-files.txt` matched 100%.
- `status_lines` delta consisted exclusively of `?? planning/upstream-ai-standard/audits/HUB-SEC-943-pre-snap.json`.
- `handoff_envelope_validator.py` on `HUB-SEC-943-verdict.md` returned only `ENV004: 1` (`success_predicate with no checks`), expected for a read-only Defensive Isolation auditor.
