# Write lanes of the engagement upstream-ai-standard W4 (product plane: consede-erp)

Root: `.` (product work confined strictly to `ecosystems/_local/consede-erp/`, plus engagement governance in `planning/upstream-ai-standard/` and backups in `.rollback/consede-erp-w4/`). Hub root pillars (`standards/`, `skills/`, `agents/`, `workflows/`, `scripts/`, `context/`, `tests/`, `.claude/`, `.agents/`, `docs/`) are out of every child lane (`B1`-`B2`).

## 2. Write lanes

In a product engagement the same hub lanes apply inside `ecosystems/<project-name>/` (`B1`), and the hub's root pillars are out of every lane (`B2`).

### cs-agentic-system-architect

- `planning/upstream-ai-standard/**`, except `planning/upstream-ai-standard/plan/**`
- `.rollback/consede-erp-w4/**`
- `ecosystems/_local/consede-erp/AGENTS.md`
- `ecosystems/_local/consede-erp/agentic/README.md`
- `ecosystems/_local/consede-erp/agentic/context/**`
- `ecosystems/_local/consede-erp/agentic/agents/tech-lead-agent.md`
- `ecosystems/_local/consede-erp/.claude/agents/**`, `ecosystems/_local/consede-erp/.claude/skills/**`, `ecosystems/_local/consede-erp/agentic/harness/compile-report.json`

### cs-agent-designer

- `ecosystems/_local/consede-erp/agentic/agents/business-analyst-agent.md`
- `ecosystems/_local/consede-erp/agentic/agents/architect-agent.md`
- `ecosystems/_local/consede-erp/agentic/agents/pm-agent.md`
- `ecosystems/_local/consede-erp/agentic/skills/pre-dev-shaping/**` except `scripts/**` and `*.py`
- `ecosystems/_local/consede-erp/agentic/workflows/pre-dev-to-implementation-plan.md`

### cs-tooling-engineer

- `ecosystems/_local/consede-erp/agentic/tools/**`
- `ecosystems/_local/consede-erp/agentic/harness/settings.json`
- `ecosystems/_local/consede-erp/.claude/settings.json`

### cs-solution-designer

- `ecosystems/_local/consede-erp/docs/design/**`

### cs-agent-security-auditor

- none (read-only in every phase)
