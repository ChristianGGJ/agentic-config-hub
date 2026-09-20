#!/usr/bin/env python3
"""
scripts/agent_compiler.py
=========================
Universal agent specification compiler.
Python 3.8+ standard library only; no pip dependencies.

Operates on a DRY principle:
From the single source of truth in 'agents/cs-*.md', it compiles:
1. Antigravity target: JSON schema for the 'define_subagent' tool, with safety switches.
2. Claude Code target: Markdown manifests at '.claude/agents/<name>.md' with frontmatter and dual anchoring.
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# MODEL MAPS
#
# These are external claims about third-party products: they go stale when a
# vendor ships a new family, and nothing in this repository fails when they do.
# Hardcoding them meant every compiled agent silently aged with the source file
# (Phase 3 audit finding F11).
#
# They now live in model_map.json beside this script, so a family change is a
# data edit visible in a small diff rather than a code change. The literals below
# are the fallback used when that file is absent, and carry a verification date
# per standards/documentation/documentation-standards.md -> External Claims Rule.
# ---------------------------------------------------------------------------

MODEL_MAP_PATH = Path(__file__).resolve().parent / "model_map.json"

# Fallback. Claude IDs verified 2026-09-18 against the bundled claude-api
# reference. Gemini IDs are UNVERIFIED: no authority for them is available in
# this repository (Phase 3 audit finding P8).
DEFAULT_MODEL_MAPS = {
    "_verified": {
        "claude": "2026-09-18 against the bundled claude-api reference",
        "gemini": "UNVERIFIED - no authoritative source available in this repo (P8)",
    },
    "claude": {
        "sonnet": "claude-sonnet-5",
        "opus": "claude-opus-5",
        "haiku": "claude-haiku-4-5",
        "claude-3-7-sonnet": "claude-3-7-sonnet-20250219",
        "claude-3-5-sonnet": "claude-3-5-sonnet-20241022",
        "claude-3-5-haiku": "claude-3-5-haiku-20241022",
    },
    "gemini": {
        "sonnet": "gemini-3.8-flash",
        "opus": "gemini-3.1-pro",
        "haiku": "gemini-3.8-flash",
        "cyber": "gemini-3.8-flash-cyber",
    },
}


def load_model_maps(path: Optional[Path] = None) -> Tuple[Dict[str, str], Dict[str, str]]:
    """Return (claude_map, gemini_map), from model_map.json when present."""
    path = path or MODEL_MAP_PATH
    data = DEFAULT_MODEL_MAPS
    if path.is_file():
        try:
            loaded = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict) and "claude" in loaded:
                data = loaded
        except (ValueError, OSError) as exc:
            sys.stderr.write("[COMPILER] model_map.json unreadable (%s); "
                             "using built-in defaults.\n" % exc)
    return dict(data.get("claude", {})), dict(data.get("gemini", {}))


MODEL_MAP_CLAUDE, MODEL_MAP_GEMINI = load_model_maps()

WRITE_TOOLS_KEYWORDS = {"write", "edit", "bash", "write_file", "replace_file_content", "run_command"}
SUBAGENT_ORCHESTRATOR_ROLES = {"cs-project-planner", "cs-agentic-system-architect", "cs-desktop-orchestrator"}

class AgentSpecParser:
    """Lightweight YAML frontmatter parser for Markdown files (stdlib only)."""
    @staticmethod
    def parse_file(file_path: Path) -> Tuple[Dict[str, Any], str]:
        text = file_path.read_text(encoding="utf-8")
        frontmatter = {}
        body = text

        match = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n(.*)$", text, re.DOTALL)
        if match:
            raw_fm = match.group(1)
            body = match.group(2).strip()

            for line in raw_fm.splitlines():
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if ":" in line:
                    key, val = line.split(":", 1)
                    key = key.strip()
                    val = val.strip()

                    # Parsear listas [item1, item2]
                    if val.startswith("[") and val.endswith("]"):
                        inner = val[1:-1].strip()
                        items = [x.strip() for x in inner.split(",") if x.strip()]
                        frontmatter[key] = items
                    # Parse booleans and numbers
                    elif val.lower() == "true":
                        frontmatter[key] = True
                    elif val.lower() == "false":
                        frontmatter[key] = False
                    else:
                        frontmatter[key] = val

        return frontmatter, body

class UniversalAgentCompiler:
    """Compile canonical agent specifications for multiple harnesses."""

    @staticmethod
    def compile_for_antigravity(name: str, frontmatter: Dict[str, Any], body: str) -> Dict[str, Any]:
        """Build the payload for the 'define_subagent' primitive in Google Antigravity."""
        description = frontmatter.get("description", f"Specialized agent: {name}")
        tools = [t.lower() for t in frontmatter.get("tools", [])]

        has_write = any(w in tools for w in WRITE_TOOLS_KEYWORDS)
        is_orchestrator = name in SUBAGENT_ORCHESTRATOR_ROLES or "invoke_subagent" in tools

        # Inject the thought_signature and isolation directive into the system_prompt
        header = f"# {name}\n\n" if not body.startswith(f"# {name}") else ""
        system_prompt = (
            f"{header}"
            f"{body}\n\n"
            f"## Google Antigravity Runtime Policies:\n"
            f"- Workspace isolation: 'branch' mandatory for write operations.\n"
            f"- Deliberative reasoning: thinking_level=HIGH, temperature=1.0.\n"
            f"  (UNVERIFIED: no authoritative source for the Gemini runtime surface is\n"
            f"  available in this repository - Phase 3 audit finding P8. Verify against\n"
            f"  current Google documentation before relying on these values.)\n"
            f"- Cryptographic safety: Never tamper or drop 'thought_signature' in parts[0].\n"
            f"- Return channel: Return all structured artifacts exclusively via 'send_message'.\n"
            f"- HUMAN GATE: at a step with requires_approval true, prose directed at the\n"
            f"  human reviewer is REQUIRED. Present the manifest and wait for a recorded\n"
            f"  decision before performing the gated work.\n"
        )

        return {
            "name": name,
            "description": description,
            "system_prompt": system_prompt,
            "enable_write_tools": has_write,
            "enable_mcp_tools": True,
            "enable_subagent_tools": is_orchestrator
        }

    @staticmethod
    def compile_for_claude(name: str, frontmatter: Dict[str, Any], body: str) -> str:
        """Build the '.claude/agents/<name>.md' Markdown manifest with dual anchoring."""
        description = frontmatter.get("description", f"Specialized agent: {name}")
        tools = frontmatter.get("tools", ["Read", "Edit", "Write", "Bash"])
        raw_model = frontmatter.get("model", "sonnet").lower()
        claude_model = MODEL_MAP_CLAUDE.get(raw_model, "claude-sonnet-5")

        # Formatear frontmatter
        tools_str = "[" + ", ".join(tools) + "]"
        skills = frontmatter.get("skills", [])
        skills_str = "[" + ", ".join(skills) + "]" if skills else "[]"
        header = f"# {name}\n\n" if not body.startswith(f"# {name}") else ""

        # F4: `domain` is a required frontmatter field per agents/CLAUDE.md. The
        # compiler used to drop it, so every compiled agent violated the repo's own
        # agent contract while scoring 100 HARDENED - the rubric cannot see it.
        domain = frontmatter.get("domain", "engineering")

        claude_md = (
            f"---\n"
            f"name: {name}\n"
            f"description: \"{description}\"\n"
            f"domain: {domain}\n"
            f"model: {claude_model}\n"
            f"tools: {tools_str}\n"
            f"skills: {skills_str}\n"
            f"---\n\n"
            # F5: the original mandate forbade all visible prose and named internal
            # thinking tags. Both are defects. An agent that may only emit typed
            # output cannot hold a Phase 3 HUMAN GATE exchange with a person, and
            # naming thinking tags makes tag leakage more likely, not less.
            # Corrected wording mirrors fase-2-especificaciones-claude.md 4.2.
            f"<system_policy>\n"
            f"  <tool_calling_mandate>\n"
            f"    TOOL CALLING AND CONCURRENCY:\n"
            f"    1. Prefer tool calls over narration. A brief sentence before a tool\n"
            f"       call is allowed; long preambles and restatements are not.\n"
            f"    2. Do not include internal or system XML tags in your response.\n"
            f"    3. If no tool can express what was asked, say so plainly instead of\n"
            f"       guessing.\n"
            f"    4. ATOMICITY: if two tasks both have their dependencies resolved,\n"
            f"       emit both tool calls in your FIRST turn.\n"
            f"    5. HUMAN GATE EXCEPTION: at a step with requires_approval true,\n"
            f"       prose directed at the human reviewer is REQUIRED, not forbidden.\n"
            f"       Present the manifest and wait. Never emit a tool call that\n"
            f"       performs the gated work before approval is recorded.\n"
            f"  </tool_calling_mandate>\n"
            f"</system_policy>\n\n"
            f"{header}"
            f"{body}\n\n"
            f"<pre_flight_checklist>\n"
            f"  [ ] Artifact wrapped in the Canonical Contract Envelope?\n"
            f"  [ ] If it produces H2: are the 6 canonical exit conditions present?\n"
            f"  [ ] If it produces H3: are baseline scores >= 0.85?\n"
            f"  [ ] At a HUMAN GATE: was the manifest presented and approval recorded\n"
            f"      before any gated work ran?\n"
            f"</pre_flight_checklist>\n"
        )
        return claude_md

def compile_agent_file(
    agent_file: Path, 
    target: str = "all", 
    claude_dir: Optional[Path] = None, 
    antigravity_list: Optional[List[Dict[str, Any]]] = None,
    dry_run: bool = False
) -> Dict[str, Any]:
    """Compile a single agent file."""
    fm, body = AgentSpecParser.parse_file(agent_file)
    name = fm.get("name", agent_file.stem)
    summary = {"agent": name, "file": str(agent_file), "targets": []}

    # 1. Compilar para Claude Code CLI
    if target in ("claude", "all"):
        claude_content = UniversalAgentCompiler.compile_for_claude(name, fm, body)
        if claude_dir and not dry_run:
            claude_dir.mkdir(parents=True, exist_ok=True)
            out_file = claude_dir / f"{name}.md"
            out_file.write_text(claude_content, encoding="utf-8")
            summary["targets"].append(f"claude: {out_file.name}")
        else:
            summary["targets"].append("claude: compiled (dry-run)")

    # 2. Compilar para Google Antigravity
    if target in ("antigravity", "all"):
        ag_dict = UniversalAgentCompiler.compile_for_antigravity(name, fm, body)
        if antigravity_list is not None:
            antigravity_list.append(ag_dict)
        summary["targets"].append("antigravity: payload generated")

    return summary

def main():
    parser = argparse.ArgumentParser(description="Universal Agent Spec Compiler (100% Python stdlib)")
    parser.add_argument("--agent", help="Path to one agent file (e.g. agents/cs-agent-designer.md)")
    parser.add_argument("--all", action="store_true", help="Compile every 'cs-*.md' agent in the agents/ directory")
    parser.add_argument("--agents-dir", default="agents", help="Directorio raiz de especificaciones canonicas de agentes")
    parser.add_argument("--target", choices=["antigravity", "claude", "all"], default="all", help="Harness objetivo")
    parser.add_argument("--output-claude-dir", default=".claude/agents", help="Output directory for Claude Code manifests")
    parser.add_argument("--output-antigravity-json", default=".gemini/compiled_subagents.json", help="Output JSON file for the Antigravity catalog")
    parser.add_argument("--dry-run", action="store_true", help="Simulate the compilation without writing files to disk")
    parser.add_argument("--json", action="store_true",
                        help="Emit the result as machine-readable JSON instead of text.")
    args = parser.parse_args()

    if not args.agent and not args.all:
        parser.error("Specify --agent <path> or --all to compile.")

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")

    agents_dir = Path(args.agents_dir).resolve()
    claude_dir = Path(args.output_claude_dir).resolve() if args.target in ("claude", "all") else None
    antigravity_payloads = []

    target_files = []
    if args.agent:
        p = Path(args.agent).resolve()
        if not p.exists():
            print(f"[ERROR] Archivo no encontrado: {p}", file=sys.stderr)
            sys.exit(1)
        target_files.append(p)
    elif args.all:
        target_files = sorted(agents_dir.glob("cs-*.md"))

    if not args.json:
        print(f"[COMPILER] Compilando {len(target_files)} agentes hacia target='{args.target}'...")
    results = []

    for af in target_files:
        res = compile_agent_file(
            af, 
            target=args.target, 
            claude_dir=claude_dir, 
            antigravity_list=antigravity_payloads,
            dry_run=args.dry_run
        )
        results.append(res)
        if not args.json:
            print(f"  [OK] {res['agent']} -> {', '.join(res['targets'])}")

    # Save the compiled Antigravity catalog when applicable
    if args.target in ("antigravity", "all") and antigravity_payloads and not args.dry_run:
        ag_out_path = Path(args.output_antigravity_json).resolve()
        ag_out_path.parent.mkdir(parents=True, exist_ok=True)
        ag_out_path.write_text(json.dumps(antigravity_payloads, indent=2, ensure_ascii=False), encoding="utf-8")
        if not args.json:
            print(f"[COMPILER] Antigravity catalog saved to: {ag_out_path}")

    if args.json:
        print(json.dumps({
            "tool": "agent_compiler",
            "target": args.target,
            "dry_run": bool(getattr(args, "dry_run", False)),
            "compiled": len(results),
            "results": results,
        }, indent=2))
    else:
        print(f"[COMPILER] Compilacion finalizada exitosamente. Total procesados: {len(results)}.")

if __name__ == "__main__":
    main()
