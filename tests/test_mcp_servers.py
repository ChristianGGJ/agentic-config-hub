#!/usr/bin/env python3
"""
tests/test_mcp_servers.py - Deterministic test suite for the MCP server suite.
100% Python Standard Library (unittest, subprocess, json).
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest


class TestMCPServers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.repo_root = Path(__file__).resolve().parent.parent
        cls.py_exe = sys.executable

    def _send_json_rpc(self, proc: subprocess.Popen, req: dict) -> dict:
        """Send a JSON-RPC request and read the response."""
        line = json.dumps(req, ensure_ascii=False) + "\n"
        proc.stdin.write(line)
        proc.stdin.flush()
        out_line = proc.stdout.readline()
        self.assertTrue(out_line, "The MCP server returned no output (possible crash or EOF)")
        return json.loads(out_line.strip())

    def test_01_sqlite_ledger_handshake_and_tools(self):
        """Verify the initialize handshake, tools/list and tool calls on sqlite_ledger_server.py."""
        server_script = self.repo_root / "mcp_servers" / "sqlite_ledger_server.py"
        proc = subprocess.Popen(
            [self.py_exe, "-B", str(server_script), "--db", ".workflow_state.db"],
            cwd=str(self.repo_root),
            env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        try:
            # 1. Initialize
            init_req = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {"protocolVersion": "2024-11-05"}
            }
            res = self._send_json_rpc(proc, init_req)
            self.assertEqual(res["id"], 1)
            self.assertEqual(res["result"]["protocolVersion"], "2024-11-05")
            self.assertEqual(res["result"]["serverInfo"]["name"], "mcp-sqlite-ledger")

            # 2. Ping
            ping_req = {"jsonrpc": "2.0", "id": 2, "method": "ping"}
            res = self._send_json_rpc(proc, ping_req)
            self.assertEqual(res["id"], 2)
            self.assertEqual(res["result"], {})

            # 3. tools/list
            list_req = {"jsonrpc": "2.0", "id": 3, "method": "tools/list"}
            res = self._send_json_rpc(proc, list_req)
            self.assertEqual(res["id"], 3)
            tools = res["result"]["tools"]
            tool_names = [t["name"] for t in tools]
            self.assertIn("ledger_get_data_version", tool_names)
            self.assertIn("ledger_get_summary_stats", tool_names)
            self.assertIn("ledger_get_committed_contracts", tool_names)
            self.assertIn("ledger_get_audit_history", tool_names)

            # 4. tools/call -> ledger_get_data_version
            call_req = {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {
                    "name": "ledger_get_data_version",
                    "arguments": {}
                }
            }
            res = self._send_json_rpc(proc, call_req)
            self.assertEqual(res["id"], 4)
            self.assertFalse(res["result"]["isError"])
            content_text = res["result"]["content"][0]["text"]
            data = json.loads(content_text)
            self.assertIn("data_version", data)
            self.assertIsInstance(data["data_version"], int)

            # 5. tools/call -> ledger_get_summary_stats
            call_stats = {
                "jsonrpc": "2.0",
                "id": 5,
                "method": "tools/call",
                "params": {
                    "name": "ledger_get_summary_stats",
                    "arguments": {}
                }
            }
            res = self._send_json_rpc(proc, call_stats)
            self.assertEqual(res["id"], 5)
            self.assertFalse(res["result"]["isError"])
            stats = json.loads(res["result"]["content"][0]["text"])
            self.assertGreaterEqual(stats["total_committed_contracts"], 1)
            self.assertGreaterEqual(stats["audit_metrics"]["total_audits"], 1)

        finally:
            if proc.stdin:
                proc.stdin.close()
            if proc.stdout:
                proc.stdout.close()
            if proc.stderr:
                proc.stderr.close()
            proc.terminate()
            proc.wait(timeout=2.0)

    def test_02_worktree_manager_handshake_and_tools(self):
        """Verify the initialize handshake, tools/list and tool calls on worktree_manager_server.py."""
        server_script = self.repo_root / "mcp_servers" / "worktree_manager_server.py"
        proc = subprocess.Popen(
            [self.py_exe, "-B", str(server_script), "--repo-root", str(self.repo_root)],
            cwd=str(self.repo_root),
            env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        try:
            # 1. Initialize
            init_req = {
                "jsonrpc": "2.0",
                "id": 10,
                "method": "initialize",
                "params": {"protocolVersion": "2024-11-05"}
            }
            res = self._send_json_rpc(proc, init_req)
            self.assertEqual(res["id"], 10)
            self.assertEqual(res["result"]["serverInfo"]["name"], "mcp-worktree-manager")

            # 2. tools/list
            list_req = {"jsonrpc": "2.0", "id": 11, "method": "tools/list"}
            res = self._send_json_rpc(proc, list_req)
            self.assertEqual(res["id"], 11)
            tools = res["result"]["tools"]
            tool_names = [t["name"] for t in tools]
            self.assertIn("worktree_list", tool_names)
            self.assertIn("worktree_create", tool_names)
            self.assertIn("worktree_inspect_diff", tool_names)
            self.assertIn("worktree_sanitize_locks", tool_names)
            self.assertIn("worktree_prune", tool_names)

            # 3. tools/call -> worktree_list
            call_req = {
                "jsonrpc": "2.0",
                "id": 12,
                "method": "tools/call",
                "params": {
                    "name": "worktree_list",
                    "arguments": {}
                }
            }
            res = self._send_json_rpc(proc, call_req)
            self.assertEqual(res["id"], 12)
            self.assertFalse(res["result"]["isError"])
            wt_data = json.loads(res["result"]["content"][0]["text"])
            self.assertIn("total_worktrees", wt_data)
            self.assertGreaterEqual(wt_data["total_worktrees"], 1)

            # 4. tools/call -> worktree_sanitize_locks
            call_san = {
                "jsonrpc": "2.0",
                "id": 13,
                "method": "tools/call",
                "params": {
                    "name": "worktree_sanitize_locks",
                    "arguments": {}
                }
            }
            res = self._send_json_rpc(proc, call_san)
            self.assertEqual(res["id"], 13)
            self.assertFalse(res["result"]["isError"])
            san_data = json.loads(res["result"]["content"][0]["text"])
            self.assertIn("sanitized", san_data)

        finally:
            if proc.stdin:
                proc.stdin.close()
            if proc.stdout:
                proc.stdout.close()
            if proc.stderr:
                proc.stderr.close()
            proc.terminate()
            proc.wait(timeout=2.0)

    def test_03_error_handling(self):
        """Verify JSON-RPC error handling (-32601 unknown method, and similar)."""
        server_script = self.repo_root / "mcp_servers" / "sqlite_ledger_server.py"
        proc = subprocess.Popen(
            [self.py_exe, "-B", str(server_script)],
            cwd=str(self.repo_root),
            env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        try:
            unknown_req = {"jsonrpc": "2.0", "id": 99, "method": "unknown_method"}
            res = self._send_json_rpc(proc, unknown_req)
            self.assertEqual(res["id"], 99)
            self.assertIn("error", res)
            self.assertEqual(res["error"]["code"], -32601)
        finally:
            if proc.stdin:
                proc.stdin.close()
            if proc.stdout:
                proc.stdout.close()
            if proc.stderr:
                proc.stderr.close()
            proc.terminate()
            proc.wait(timeout=2.0)


if __name__ == "__main__":
    unittest.main()
