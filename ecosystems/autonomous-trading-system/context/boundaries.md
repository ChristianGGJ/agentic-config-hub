# Boundaries & Security Controls

## Scope
- Allowed execution space: strictly inside `ecosystems/autonomous-trading-system/`.
- Phase: **Phase A (Paper Trading)** only. Real capital deployment and production broker keys are strictly forbidden.
- Escalation contact: `investment-committee-lead` (human supervisor).

## Tool & Network Restrictions
- Tool allowlist: Read, Write, Bash (for local python scripts), Grep, Glob.
- No unapproved third-party network calls; mock/offline generators are provided for automated testing.
- All Python scripts are stdlib-only and run deterministic algorithms.
