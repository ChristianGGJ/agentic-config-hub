#!/usr/bin/env python3
"""
scripts/team_dispatcher.py
==========================
Concurrent dispatcher and MCP Dispatcher Bridge server for Claude Desktop and the Claude Code CLI.
Python 3.8+ standard library only; no external dependencies.

Capabilities:
1. Batch CLI mode: unattended concurrent task dispatch into isolated git worktrees.
2. MCP bridge mode (--mcp-mode): JSON-RPC server over stdio for Claude Desktop.
3. Windows NTFS resilience: recursive copy (against [WinError 1314]), kernel-level Windows
   Job Objects (JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE 0x2000), and collision-free worktree add -B.
"""

import argparse
import ctypes
from ctypes import wintypes
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# WINDOWS JOB OBJECTS GUARD (NTFS Kernel Supervision)
# ---------------------------------------------------------------------------
JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE = 0x2000
JobObjectExtendedLimitInformation = 9
PROCESS_SET_QUOTA = 0x0100
PROCESS_TERMINATE = 0x0001

class IO_COUNTERS(ctypes.Structure):
    _fields_ = [
        ("ReadOperationCount", ctypes.c_uint64),
        ("WriteOperationCount", ctypes.c_uint64),
        ("OtherOperationCount", ctypes.c_uint64),
        ("ReadTransferCount", ctypes.c_uint64),
        ("WriteTransferCount", ctypes.c_uint64),
        ("OtherTransferCount", ctypes.c_uint64),
    ]

class JOBOBJECT_BASIC_LIMIT_INFORMATION(ctypes.Structure):
    _fields_ = [
        ("PerProcessUserTimeLimit", ctypes.c_int64),
        ("PerJobUserTimeLimit", ctypes.c_int64),
        ("LimitFlags", wintypes.DWORD),
        ("MinimumWorkingSetSize", ctypes.c_size_t),
        ("MaximumWorkingSetSize", ctypes.c_size_t),
        ("ActiveProcessLimit", wintypes.DWORD),
        ("Affinity", ctypes.c_size_t),
        ("PriorityClass", wintypes.DWORD),
        ("SchedulingClass", wintypes.DWORD),
    ]

class JOBOBJECT_EXTENDED_LIMIT_INFORMATION(ctypes.Structure):
    _fields_ = [
        ("BasicLimitInformation", JOBOBJECT_BASIC_LIMIT_INFORMATION),
        ("IoInfo", IO_COUNTERS),
        ("ProcessMemoryLimit", ctypes.c_size_t),
        ("JobMemoryLimit", ctypes.c_size_t),
        ("PeakProcessMemoryLimit", ctypes.c_size_t),
        ("PeakJobMemoryLimit", ctypes.c_size_t),
    ]

class WindowsJobObjectGuard:
    """Supervise the Windows process tree, guaranteeing atomic kill when the host closes."""
    _job_handle = None

    @classmethod
    def get_or_create_job(cls):
        if os.name != "nt":
            return None
        if cls._job_handle is not None:
            return cls._job_handle

        kernel32 = ctypes.windll.kernel32
        job = kernel32.CreateJobObjectW(None, None)
        if not job:
            return None

        info = JOBOBJECT_EXTENDED_LIMIT_INFORMATION()
        info.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE

        success = kernel32.SetInformationJobObject(
            job,
            JobObjectExtendedLimitInformation,
            ctypes.byref(info),
            ctypes.sizeof(info)
        )
        if not success:
            kernel32.CloseHandle(job)
            return None

        cls._job_handle = job
        return job

    @classmethod
    def assign_process(cls, pid: int) -> bool:
        if os.name != "nt" or not pid:
            return False
        job = cls.get_or_create_job()
        if not job:
            return False
        kernel32 = ctypes.windll.kernel32
        h_proc = kernel32.OpenProcess(PROCESS_SET_QUOTA | PROCESS_TERMINATE, False, pid)
        if not h_proc:
            return False
        try:
            return bool(kernel32.AssignProcessToJobObject(job, h_proc))
        finally:
            kernel32.CloseHandle(h_proc)

# ---------------------------------------------------------------------------
# WORKTREE MANAGEMENT & PROMPT BUILDING
# ---------------------------------------------------------------------------
def build_dual_anchored_prompt(task_id: str, description: str, inputs: List[str], outputs: List[str]) -> str:
    """Build the dual-anchored prompt (top mandate + bottom checklist).

    The mandate below used to forbid all visible prose and name internal thinking
    tags. That is the same defect corrected in agent_compiler.py during Wave 5b
    (audit finding F5), which lived here too: an agent restricted to typed output
    cannot present a manifest to a human and wait at a HUMAN GATE, and naming
    thinking tags makes tag leakage into visible output more likely, not less.
    """
    return (
        f"<system_policy>\n"
        f"  <tool_calling_mandate>\n"
        f"    TOOL CALLING AND OUTPUT:\n"
        f"    1. Prefer the typed JSON contract over narration. A brief sentence\n"
        f"       before it is allowed; long preambles are not.\n"
        f"    2. Do not include internal or system XML tags in your response.\n"
        f"    3. If no contract can express the result, say so plainly instead of\n"
        f"       guessing.\n"
        f"    4. HUMAN GATE EXCEPTION: at a step with requires_approval true, prose\n"
        f"       directed at the human reviewer is REQUIRED, not forbidden. Present\n"
        f"       the manifest and wait for a recorded decision before doing the\n"
        f"       gated work.\n"
        f"  </tool_calling_mandate>\n"
        f"</system_policy>\n\n"
        f"<task_execution>\n"
        f"  Task ID: {task_id}\n"
        f"  Description: {description}\n"
        f"  Required inputs: {json.dumps(inputs)}\n"
        f"  Contractual outputs: {json.dumps(outputs)}\n"
        f"</task_execution>\n\n"
        f"<pre_flight_checklist>\n"
        f"  [ ] Is the artifact wrapped in the Canonical Contract Envelope?\n"
        f"  [ ] If it produces H2: are all 6 exit conditions defined and non-empty?\n"
        f"  [ ] If it produces H3: are all baseline metrics >= 0.85?\n"
        f"  [ ] At a HUMAN GATE: was the manifest presented and a decision recorded\n"
        f"      before any gated work ran?\n"
        f"</pre_flight_checklist>"
    )

def spawn_agent_worktree(
    repo_root: Path, 
    task_id: str, 
    agent_name: str, 
    prompt: str, 
    allowed_tools: str = "Read,Edit,Write,Bash",
    max_turns: int = 10
) -> Tuple[subprocess.Popen, Path, Any]:
    """Create the worktree, replicate the catalog by portable recursive copy, launch claude -p."""
    wt_dir = repo_root / ".claude" / "worktrees" / task_id
    branch_name = f"subagent/{task_id}"

    # 1. Create the isolated git worktree (-B forces branch reset on retries)
    wt_dir.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["git", "worktree", "add", "-B", branch_name, str(wt_dir), "HEAD"],
        cwd=str(repo_root),
        check=False,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    # 2. Portable recursive copy (catalog-amnesia fix, against [WinError 1314])
    target_claude_dir = wt_dir / ".claude"
    target_claude_dir.mkdir(parents=True, exist_ok=True)
    
    # Replicate agents (.claude/agents and agents/)
    for source_candidate in [repo_root / ".claude" / "agents", repo_root / "agents"]:
        if source_candidate.exists() and source_candidate.is_dir():
            target_agents = target_claude_dir / "agents"
            shutil.copytree(str(source_candidate), str(target_agents), dirs_exist_ok=True)
            
    # Replicate skills when present
    src_skills = repo_root / ".claude" / "skills"
    if src_skills.exists() and src_skills.is_dir():
        shutil.copytree(str(src_skills), str(target_claude_dir / "skills"), dirs_exist_ok=True)

    # 3. Prepare the headless invocation
    cmd = [
        "claude",
        "--agent", agent_name,
        "-p", prompt,
        "--allowedTools", allowed_tools,
        "--output-format", "json",
        "--bare",
        "--max-turns", str(max_turns)
    ]

    result_file_path = wt_dir / "result.json"
    log_handle = open(result_file_path, "w", encoding="utf-8")

    try:
        # 4. Launch the unattended process inside its own worktree
        proc = subprocess.Popen(
            cmd,
            cwd=str(wt_dir),
            stdout=log_handle,
            stderr=subprocess.STDOUT,
            shell=(os.name == "nt")  # Resolver claude.cmd en Windows
        )
        
        # 5. Immediate supervision via a Windows Job Object (kernel-level orphan kill)
        if proc.pid:
            WindowsJobObjectGuard.assign_process(proc.pid)

        return proc, wt_dir, log_handle
    except Exception:
        log_handle.close()
        raise

# ---------------------------------------------------------------------------
# PROTOCOLO MCP SERVER STDIO (Claude Desktop Integration)
# ---------------------------------------------------------------------------
def run_mcp_server(repo_root: Path):
    """Run a standard MCP server over stdio, Python standard library only."""
    sys.stderr.write("[MCP-SERVER] agentic-dispatcher-bridge iniciado sobre stdio.\n")
    sys.stderr.flush()

    while True:
        try:
            line = sys.stdin.readline()
            if not line:
                break
            line = line.strip()
            if not line:
                continue

            req = json.loads(line)
            req_id = req.get("id")
            method = req.get("method")
            params = req.get("params", {})

            # 1. Handshake Initialize
            if method == "initialize":
                res = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {
                            "tools": {}
                        },
                        "serverInfo": {
                            "name": "agentic-dispatcher-bridge",
                            "version": "1.0.0"
                        }
                    }
                }
                sys.stdout.write(json.dumps(res, ensure_ascii=False) + "\n")
                sys.stdout.flush()

            # 2. Initialized notification (no response expected)
            elif method == "notifications/initialized":
                pass

            # 3. Ping
            elif method == "ping":
                res = {"jsonrpc": "2.0", "id": req_id, "result": {}}
                sys.stdout.write(json.dumps(res, ensure_ascii=False) + "\n")
                sys.stdout.flush()

            # 4. Tool catalog (tools/list)
            elif method == "tools/list":
                res = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "tools": [
                            {
                                "name": "dispatch_agent_tasks",
                                "description": "Dispatch a batch of concurrent agent tasks into isolated Git worktrees on Windows NTFS.",
                                "inputSchema": {
                                    "type": "object",
                                    "properties": {
                                        "tasks": {
                                            "type": "array",
                                            "items": {
                                                "type": "object",
                                                "properties": {
                                                    "id": {"type": "string"},
                                                    "agent": {"type": "string"},
                                                    "description": {"type": "string"},
                                                    "inputs": {"type": "array", "items": {"type": "string"}},
                                                    "outputs": {"type": "array", "items": {"type": "string"}}
                                                },
                                                "required": ["id", "agent", "description"]
                                            }
                                        }
                                    },
                                    "required": ["tasks"]
                                }
                            },
                            {
                                "name": "get_workflow_state",
                                "description": "Query the execution ledger and committed contracts in the SQLite WAL store.",
                                "inputSchema": {
                                    "type": "object",
                                    "properties": {
                                        "superstep": {"type": "integer", "description": "Optional superstep to filter by"}
                                    }
                                }
                            }
                        ]
                    }
                }
                sys.stdout.write(json.dumps(res, ensure_ascii=False) + "\n")
                sys.stdout.flush()

            # 5. Tool execution (tools/call)
            elif method == "tools/call":
                tool_name = params.get("name")
                args = params.get("arguments", {})

                if tool_name == "dispatch_agent_tasks":
                    tasks = args.get("tasks", [])
                    dispatched_info = []
                    for t in tasks:
                        tid = t["id"]
                        agent = t.get("agent", "cs-agent-designer")
                        desc = t.get("description", "")
                        inputs = t.get("inputs", [])
                        outputs = t.get("outputs", [])
                        tools = t.get("allowed_tools", "Read,Edit,Write,Bash")

                        prompt = build_dual_anchored_prompt(tid, desc, inputs, outputs)
                        proc, wt_dir, log_h = spawn_agent_worktree(repo_root, tid, agent, prompt, tools)
                        dispatched_info.append({"id": tid, "pid": proc.pid, "worktree": str(wt_dir)})
                        log_h.close()

                    res_text = json.dumps({"status": "DISPATCHED", "workers": dispatched_info}, indent=2)
                    res = {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "content": [{"type": "text", "text": res_text}]
                        }
                    }
                elif tool_name == "get_workflow_state":
                    db_file = repo_root / ".workflow_state.db"
                    state_summary = {}
                    if db_file.exists():
                        import sqlite3
                        conn = sqlite3.connect(str(db_file))
                        cur = conn.cursor()
                        cur.execute("SELECT contract_id, contract_type, producer_task, sha256_checksum FROM committed_contracts")
                        state_summary["committed_contracts"] = [
                            {"id": r[0], "type": r[1], "producer": r[2], "hash": r[3]} for r in cur.fetchall()
                        ]
                        conn.close()
                    else:
                        state_summary["status"] = "No database found."

                    res = {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "content": [{"type": "text", "text": json.dumps(state_summary, indent=2)}]
                        }
                    }
                else:
                    res = {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "error": {"code": -32601, "message": f"Herramienta '{tool_name}' no encontrada"}
                    }

                sys.stdout.write(json.dumps(res, ensure_ascii=False) + "\n")
                sys.stdout.flush()

            else:
                if req_id is not None:
                    res = {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "error": {"code": -32601, "message": f"Method '{method}' no soportado"}
                    }
                    sys.stdout.write(json.dumps(res, ensure_ascii=False) + "\n")
                    sys.stdout.flush()

        except Exception as e:
            sys.stderr.write(f"[MCP-ERROR] {str(e)}\n")
            sys.stderr.flush()

# ---------------------------------------------------------------------------
# CLI BATCH DISPATCHER MAIN
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="Despachador Concurrente Claude Code CLI & Servidor MCP")
    parser.add_argument("--batch", help="Path to the JSON file holding the list of tasks to dispatch")
    parser.add_argument("--repo-root", default=".", help="Root path of the git repository")
    parser.add_argument("--mcp-mode", action="store_true", help="Start the MCP Dispatcher Bridge server over stdio for Claude Desktop")
    parser.add_argument("--json", action="store_true",
                        help="Emit the result as machine-readable JSON instead of text.")
    args = parser.parse_args()

    root = Path(args.repo_root).resolve()

    if args.mcp_mode:
        run_mcp_server(root)
        return

    if not args.batch:
        parser.error("--batch is required unless running in --mcp-mode.")

    with open(args.batch, "r", encoding="utf-8") as f:
        tasks = json.load(f)

    if not args.json:
        print(f"[DISPATCHER] Dispatching {len(tasks)} concurrent tasks across worktrees...")
    running_jobs = []
    dispatch_report = []

    try:
        for t in tasks:
            tid = t["id"]
            agent = t.get("agent", "cs-agent-designer")
            desc = t.get("description", "")
            inputs = t.get("inputs", [])
            outputs = t.get("outputs", [])
            tools = t.get("allowed_tools", "Read,Edit,Write,Bash")

            prompt = build_dual_anchored_prompt(tid, desc, inputs, outputs)
            proc, wt_dir, log_handle = spawn_agent_worktree(root, tid, agent, prompt, tools)
            running_jobs.append((tid, proc, wt_dir, log_handle))

        # Deterministic synchronization barrier
        if not args.json:
            print("[DISPATCHER] Esperando finalizacion de procesos secundarios...")
        for tid, proc, wt_dir, log_handle in running_jobs:
            try:
                proc.wait()
            finally:
                log_handle.close()
            dispatch_report.append({
                "task_id": tid,
                "worktree": str(wt_dir),
                "returncode": proc.returncode,
                "ok": proc.returncode == 0,
            })
            if not args.json:
                print(f"[SYNC] Task '{tid}' finished with return code {proc.returncode}.")

        if args.json:
            print(json.dumps({
                "tool": "team_dispatcher",
                "dispatched": len(tasks),
                "succeeded": sum(1 for r in dispatch_report if r["ok"]),
                "failed": sum(1 for r in dispatch_report if not r["ok"]),
                "results": dispatch_report,
            }, indent=2))
    except Exception as e:
        print(f"[DISPATCHER-ERROR] Exception during the execution cycle: {e}", file=sys.stderr)
        for tid, proc, wt_dir, log_handle in running_jobs:
            try:
                log_handle.close()
            except Exception:
                pass
        raise

if __name__ == "__main__":
    main()
