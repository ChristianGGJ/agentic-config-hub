#!/usr/bin/env python3
"""
mcp_servers/worktree_manager_server.py - MCP micro-server for git worktree management
100% Python Standard Library. Zero external dependencies.
MCP specification: 2024-11-05.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from typing import Any, Dict, List, Optional

from base_mcp import BaseMCPServer

SCRIPT_CONTRACT_EXEMPT = {
    "C3": "stdout is the JSON-RPC 2.0 protocol channel for this MCP stdio server. "
           "Adding a --json flag would write non-protocol bytes into that channel and "
           "break every client. The server already speaks JSON on stdout by design.",
}



class WorktreeManagerMCPServer(BaseMCPServer):
    """
    MCP micro-server exposing tools to manage the lifecycle of isolated git worktrees
    used by subagents on Windows NTFS.
    """

    def __init__(self, repo_root: Optional[str] = None):
        super().__init__(server_name="mcp-worktree-manager", server_version="1.0.0")
        if repo_root:
            self.repo_root = Path(repo_root).resolve()
        else:
            self.repo_root = Path(__file__).resolve().parent.parent
        self._register_worktree_tools()

    def _register_worktree_tools(self) -> None:
        """Register the worktree management tool catalog."""

        # 1. worktree_list
        self.register_tool(
            name="worktree_list",
            description="List active git worktrees in the repository, with branches, HEAD commits and lock state.",
            input_schema={
                "type": "object",
                "properties": {},
                "additionalProperties": False
            },
            handler=self.handle_worktree_list
        )

        # 2. worktree_create
        self.register_tool(
            name="worktree_create",
            description="Create an isolated git worktree for a subagent, forcing branch recreation (-B) and replicating the catalog.",
            input_schema={
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "string",
                        "description": "Task identifier (e.g. 'design-agents')."
                    },
                    "branch_name": {
                        "type": "string",
                        "description": "Optional branch name, default 'subagent/<task_id>'."
                    },
                    "replicate_catalog": {
                        "type": "boolean",
                        "default": True,
                        "description": "If true, replicate .claude/agents and skills into the worktree to prevent catalog amnesia."
                    }
                },
                "required": ["task_id"],
                "additionalProperties": False
            },
            handler=self.handle_worktree_create
        )

        # 3. worktree_inspect_diff
        self.register_tool(
            name="worktree_inspect_diff",
            description="Inspect git status --short and git diff inside one worktree without touching the main repository.",
            input_schema={
                "type": "object",
                "properties": {
                    "worktree_path": {
                        "type": "string",
                        "description": "Absolute or relative path of the worktree to inspect."
                    },
                    "cached": {
                        "type": "boolean",
                        "default": False,
                        "description": "When true, inspect staged changes (--cached)."
                    }
                },
                "required": ["worktree_path"],
                "additionalProperties": False
            },
            handler=self.handle_worktree_inspect_diff
        )

        # 4. worktree_sanitize_locks
        self.register_tool(
            name="worktree_sanitize_locks",
            description="Detect and remove orphaned locks (index.lock) by resolving worktree gitdir pointer files and checking that git.exe is idle.",
            input_schema={
                "type": "object",
                "properties": {
                    "target_dir": {
                        "type": "string",
                        "description": "Optional worktree or git directory path. Defaults to the main repository."
                    }
                },
                "additionalProperties": False
            },
            handler=self.handle_worktree_sanitize_locks
        )

        # 5. worktree_prune
        self.register_tool(
            name="worktree_prune",
            description="Run git worktree prune and optionally remove finished worktree directories with NTFS cleanup.",
            input_schema={
                "type": "object",
                "properties": {
                    "directories_to_remove": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Paths of ephemeral worktree directories to remove from disk."
                    },
                    "dry_run": {
                        "type": "boolean",
                        "default": False,
                        "description": "If true, report what would be cleaned without deleting anything."
                    }
                },
                "additionalProperties": False
            },
            handler=self.handle_worktree_prune
        )

    # ---------------------------------------------------------------------------
    # MANEJADORES DE HERRAMIENTAS
    # ---------------------------------------------------------------------------
    def handle_worktree_list(self, args: Dict[str, Any]) -> Dict[str, Any]:
        res = subprocess.run(
            ["git", "worktree", "list", "--porcelain"],
            cwd=str(self.repo_root),
            capture_output=True,
            text=True,
            check=False
        )
        if res.returncode != 0:
            raise RuntimeError(f"Error ejecutando git worktree list: {res.stderr}")

        worktrees = []
        current: Dict[str, Any] = {}
        for line in res.stdout.splitlines():
            line = line.strip()
            if not line:
                if current:
                    worktrees.append(current)
                    current = {}
                continue
            if line.startswith("worktree "):
                if current:
                    worktrees.append(current)
                    current = {}
                current["path"] = line.split(" ", 1)[1]
            elif line.startswith("HEAD "):
                current["head"] = line.split(" ", 1)[1]
            elif line.startswith("branch "):
                current["branch"] = line.split(" ", 1)[1]
            elif line == "bare":
                current["bare"] = True
            elif line.startswith("locked"):
                current["locked"] = True
            elif line.startswith("prunable"):
                current["prunable"] = True

        if current:
            worktrees.append(current)

        return {
            "repo_root": str(self.repo_root),
            "total_worktrees": len(worktrees),
            "worktrees": worktrees
        }

    def handle_worktree_create(self, args: Dict[str, Any]) -> Dict[str, Any]:
        task_id = args.get("task_id")
        branch_name = args.get("branch_name") or f"subagent/{task_id}"
        replicate = args.get("replicate_catalog", True)

        wt_dir = self.repo_root / ".claude" / "worktrees" / task_id
        wt_dir.parent.mkdir(parents=True, exist_ok=True)

        # 1. Create the worktree with -B to force a branch reset on retries
        cmd = ["git", "worktree", "add", "-B", branch_name, str(wt_dir), "HEAD"]
        proc = subprocess.run(cmd, cwd=str(self.repo_root), capture_output=True, text=True, check=False)
        if proc.returncode != 0:
            raise RuntimeError(f"git worktree add fallo: {proc.stderr}")

        # 2. Portable catalog replication (works around WinError 1314)
        replicated_sources = []
        if replicate:
            target_claude = wt_dir / ".claude"
            target_claude.mkdir(parents=True, exist_ok=True)

            for src in [self.repo_root / ".claude" / "agents", self.repo_root / "agents"]:
                if src.exists() and src.is_dir():
                    shutil.copytree(str(src), str(target_claude / "agents"), dirs_exist_ok=True)
                    replicated_sources.append(str(src))

            src_skills = self.repo_root / ".claude" / "skills"
            if src_skills.exists() and src_skills.is_dir():
                shutil.copytree(str(src_skills), str(target_claude / "skills"), dirs_exist_ok=True)
                replicated_sources.append(str(src_skills))

        return {
            "task_id": task_id,
            "branch": branch_name,
            "worktree_path": str(wt_dir),
            "replicated_catalogs": replicated_sources,
            "status": "CREATED_AND_ISOLATED"
        }

    def handle_worktree_inspect_diff(self, args: Dict[str, Any]) -> Dict[str, Any]:
        wt_path_str = args.get("worktree_path")
        wt_path = Path(wt_path_str)
        if not wt_path.is_absolute():
            wt_path = self.repo_root / wt_path

        if not wt_path.exists():
            raise FileNotFoundError(f"Worktree path does not exist: {wt_path}")

        cached_flag = ["--cached"] if args.get("cached") else []

        status_proc = subprocess.run(
            ["git", "status", "--short"],
            cwd=str(wt_path),
            capture_output=True,
            text=True,
            check=False
        )

        diff_proc = subprocess.run(
            ["git", "diff"] + cached_flag,
            cwd=str(wt_path),
            capture_output=True,
            text=True,
            check=False
        )

        return {
            "worktree_path": str(wt_path),
            "status_short": status_proc.stdout.strip(),
            "has_changes": bool(status_proc.stdout.strip()),
            "diff_output": diff_proc.stdout,
            "diff_lines": len(diff_proc.stdout.splitlines())
        }

    def handle_worktree_sanitize_locks(self, args: Dict[str, Any]) -> Dict[str, Any]:
        target = args.get("target_dir")
        base = Path(target) if target else self.repo_root
        if not base.is_absolute():
            base = self.repo_root / base

        # 1. Comprobar si hay procesos git.exe activos
        git_running = False
        try:
            if os.name == "nt":
                tl = subprocess.run(["tasklist", "/FI", "IMAGENAME eq git.exe"], capture_output=True, text=True, check=False)
                git_running = "git.exe" in tl.stdout
            else:
                pg = subprocess.run(["pgrep", "git"], capture_output=True, text=True, check=False)
                git_running = (pg.returncode == 0)
        except Exception:
            git_running = False

        if git_running:
            return {
                "sanitized": False,
                "reason": "Active git processes detected. Sanitisation aborted to prevent corruption."
            }

        # 2. Locate the real gitdir (handles the .git pointer file)
        git_entry = base / ".git"
        git_dir = git_entry
        if git_entry.is_file():
            try:
                content = git_entry.read_text(encoding="utf-8").strip()
                if content.startswith("gitdir:"):
                    raw_path = content.split("gitdir:", 1)[1].strip()
                    git_dir = Path(raw_path)
                    if not git_dir.is_absolute():
                        git_dir = (base / git_dir).resolve()
            except Exception:
                pass

        lock_file = git_dir / "index.lock"
        lock_removed = False
        if lock_file.exists():
            try:
                lock_file.unlink()
                lock_removed = True
            except Exception as e:
                return {
                    "sanitized": False,
                    "error": f"Fallo al remover {lock_file}: {str(e)}"
                }

        return {
            "sanitized": True,
            "target_dir": str(base),
            "git_dir_resolved": str(git_dir),
            "index_lock_found": lock_file.exists() or lock_removed,
            "index_lock_removed": lock_removed
        }

    def handle_worktree_prune(self, args: Dict[str, Any]) -> Dict[str, Any]:
        dry_run = args.get("dry_run", False)
        dirs_to_remove = args.get("directories_to_remove", [])

        # 1. git worktree prune
        prune_cmd = ["git", "worktree", "prune"]
        if dry_run:
            prune_cmd.append("--dry-run")
        prune_res = subprocess.run(prune_cmd, cwd=str(self.repo_root), capture_output=True, text=True, check=False)

        # 2. Physical removal with exponential backoff against [WinError 32]
        deleted = []
        failed = []

        if not dry_run:
            for d_str in dirs_to_remove:
                p = Path(d_str)
                if not p.is_absolute():
                    p = self.repo_root / p
                if p.exists() and p.is_dir():
                    success = False
                    for backoff in [0.1, 0.2, 0.4]:
                        try:
                            shutil.rmtree(str(p))
                            success = True
                            deleted.append(str(p))
                            break
                        except OSError:
                            time.sleep(backoff)
                    if not success:
                        failed.append(str(p))

        return {
            "dry_run": dry_run,
            "git_prune_stdout": prune_res.stdout.strip(),
            "directories_removed": deleted,
            "directories_failed": failed
        }


def main():
    parser = argparse.ArgumentParser(description="Micro-Servidor MCP de Gestion de Git Worktrees")
    parser.add_argument("--repo-root", default=None, help="Root path of the git repository")
    args = parser.parse_args()

    server = WorktreeManagerMCPServer(repo_root=args.repo_root)
    server.run()


if __name__ == "__main__":
    main()
