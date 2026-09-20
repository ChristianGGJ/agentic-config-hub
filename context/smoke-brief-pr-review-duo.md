# Project Brief: PR Review Duo

**Target ecosystem:** `ecosystems/_local/pr-review-duo/`
**Requested by:** repository owner
**Scope class:** minimal (deliberately small, for an end-to-end pipeline run)

## Objective

A two-agent ecosystem that reviews Python pull requests in a single repository and
produces one consolidated review comment. Nothing more: no CI integration, no
multi-repo support, no auto-merge.

## Required capabilities

1. **Diff comprehension** - read a unified diff and identify which functions changed.
2. **Correctness review** - flag defects a reader of the diff could miss: off-by-one
   errors, unhandled exceptions, changed behaviour with unchanged tests.
3. **Review consolidation** - merge findings into one comment, ordered by severity,
   with file and line references.

## Roles wanted

- **`cs-pr-reviewer`** - reads the diff, produces findings.
- **`cs-review-consolidator`** - merges findings into the final comment and decides
  whether the PR is blocked.

## Constraints

- Python 3.8+ standard library only in any tooling; no third-party dependencies.
- No network calls.
- Every agent carries the six canonical exit conditions.
- The consolidator never reviews its own findings; the reviewer never decides the
  final verdict.
- Output is a comment draft for a human to post. The ecosystem never posts anything
  itself.

## Budget

Total engagement budget: 20 tool calls, 2 components.

## Acceptance criteria

- Each agent file scores >= 90 (HARDENED) under `loop_auditor.py`.
- The ecosystem lives entirely under `ecosystems/_local/pr-review-duo/`.
- No file outside that directory is created or modified.
