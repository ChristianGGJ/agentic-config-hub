---
title: "/scaffold-ecosystem - Slash Command for AI Coding Agents"
description: "Scaffold a four-pillar agentic config ecosystem (context/, skills/, agents/, workflows/) in the product plane. Usage: /scaffold-ecosystem. Slash command for Claude Code, Codex CLI, Gemini CLI."
---

# /scaffold-ecosystem

<div class="page-meta" markdown>
<span class="meta-badge">:material-console: Slash Command</span>
<span class="meta-badge">:material-github: <a href="https://github.com/ChristianGGJ/agentic-config-hub/tree/main/commands\scaffold-ecosystem.md">Source</a></span>
</div>


Scaffold the directory structure for a new four-pillar agentic configuration ecosystem, seeded with hardened template examples. Target: `$ARGUMENTS`.

If `$ARGUMENTS` is empty, ask the user what name to give the new ecosystem (kebab-case, e.g. `erp-mobilefirst`).

## Usage

```bash
/scaffold-ecosystem erp-mobilefirst                     # -> ecosystems/erp-mobilefirst/
/scaffold-ecosystem client-x --output ecosystems/_local # private client work (git-ignored)
```

## Where Ecosystems Live

- **Default output is `ecosystems/`** — the product plane. Never scaffold a product into the hub's root pillars (boundaries rule F10).
- Client-sensitive or experimental work goes to `ecosystems/_local/` (git-ignored, rule F11).
- A different `--output` is allowed only when the user explicitly asks for an out-of-repo destination.

## Step 1: Dry Run (Manifest for the HUMAN GATE)

Print the file plan first and show it to the user for approval:

```bash
python skills/agentic-system-architect/scripts/ecosystem_scaffolder.py {project_name} --output ecosystems --dry-run
```

The plan lists 12 files: `README.md`, `MANIFEST.md`, `HANDOFF.md`, `context/` (README, architecture, boundaries, glossary, `operating-envelope.md`, `work-classes.md`), `agents/example-agent.md`, `skills/example-skill/SKILL.md` and `workflows/example-workflow.md`.

This is the Phase 3 HUMAN GATE: do not write anything until the user confirms the plan. Offer `--pillars context,agents` style subsets if the user only needs part of the structure.

## Step 2: Execute Scaffolder

After confirmation:

```bash
python skills/agentic-system-architect/scripts/ecosystem_scaffolder.py {project_name} --output ecosystems
```

This writes the same 12 files, including the four new ones (`MANIFEST.md`, `HANDOFF.md`, `context/operating-envelope.md`, `context/work-classes.md`).

Add `--force` only if the user explicitly wants to overwrite an existing ecosystem.

## Step 3: Gate the Generated Components

```bash
python skills/agentic-system-architect/scripts/loop_auditor.py ecosystems/{project_name}/agents/example-agent.md --min-score 90
python skills/agentic-system-architect/scripts/hitl_gate_validator.py ecosystems/{project_name}/workflows/example-workflow.md --json
```

Both must pass (HARDENED / PASS) before reporting success. Read the `result` key of the validator's JSON output: the validator exits 0 even when the result is FAIL, so the exit code alone proves nothing.

## Step 4: Register and Hand Off

1. Add a row to the registry table in `ecosystems/README.md` (name, target project, status `draft`, creation date).
2. Fill the generated `ecosystems/{project_name}/MANIFEST.md` from the approved plan with frontmatter `status: draft`: the owner's request verbatim, a work class and S# per component, a rationale per design decision.
3. Fill `context/operating-envelope.md` (no `<...>` placeholder left) and mention `ecosystems/{project_name}/HANDOFF.md` at delivery; it is completed at hand-off and ends with proposed commits that no agent runs.
4. Report the created file tree, the audit results, and the next step: fill `context/` with the target project's ground truth (CONTEXTUALIZED mode) and author components against the manifest.
