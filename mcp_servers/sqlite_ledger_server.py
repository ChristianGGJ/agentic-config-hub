#!/usr/bin/env python3
"""
mcp_servers/sqlite_ledger_server.py - MCP micro-server for transactional ledger inspection
100% Python Standard Library. Zero external dependencies.
MCP specification: 2024-11-05. Read-only access to the SQLite WAL store.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import sys
from typing import Any, Dict, List, Optional

from base_mcp import BaseMCPServer

SCRIPT_CONTRACT_EXEMPT = {
    "C3": "stdout is the JSON-RPC 2.0 protocol channel for this MCP stdio server. "
           "Adding a --json flag would write non-protocol bytes into that channel and "
           "break every client. The server already speaks JSON on stdout by design.",
}



class SQLiteLedgerMCPServer(BaseMCPServer):
    """
    MCP micro-server exposing tools to query and inspect the transactional state
    of workflows, committed contracts and audit logs in the SQLite WAL store
    (.workflow_state.db). Read-only (mode=ro), for maximum speed and zero contention.
    """

    def __init__(self, db_path: str = ".workflow_state.db"):
        super().__init__(server_name="mcp-sqlite-ledger", server_version="1.0.0")
        self.db_path = Path(db_path).resolve()
        self._register_ledger_tools()

    def _get_ro_connection(self) -> sqlite3.Connection:
        """Open a strictly read-only (mode=ro) connection to the SQLite WAL store."""
        if not self.db_path.exists():
            raise FileNotFoundError(f"Database does not exist at path: {self.db_path}")
        # Connection via URI with mode=ro
        uri = f"{self.db_path.as_uri()}?mode=ro"
        conn = sqlite3.connect(uri, uri=True, timeout=5.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout = 5000;")
        return conn

    def _register_ledger_tools(self) -> None:
        """Register the transactional inspection tool catalog."""

        # 1. ledger_get_data_version
        self.register_tool(
            name="ledger_get_data_version",
            description="Read PRAGMA data_version in O(1) for instant reactive cache invalidation.",
            input_schema={
                "type": "object",
                "properties": {},
                "additionalProperties": False
            },
            handler=self.handle_get_data_version
        )

        # 2. ledger_list_workflows
        self.register_tool(
            name="ledger_list_workflows",
            description="List workflows registered in the execution ledger, with task counts and states.",
            input_schema={
                "type": "object",
                "properties": {},
                "additionalProperties": False
            },
            handler=self.handle_list_workflows
        )

        # 3. ledger_get_workflow_tasks
        self.register_tool(
            name="ledger_get_workflow_tasks",
            description="Return the detailed task list for one workflow, with states, retries and timestamps.",
            input_schema={
                "type": "object",
                "properties": {
                    "workflow_name": {
                        "type": "string",
                        "description": "Workflow identifier, for example 'team-development'."
                    }
                },
                "required": ["workflow_name"],
                "additionalProperties": False
            },
            handler=self.handle_get_workflow_tasks
        )

        # 4. ledger_get_committed_contracts
        self.register_tool(
            name="ledger_get_committed_contracts",
            description="Query committed immutable contracts, with optional filtering and SHA-256 verification.",
            input_schema={
                "type": "object",
                "properties": {
                    "superstep": {
                        "type": "integer",
                        "description": "Optional superstep number to filter by."
                    },
                    "contract_type": {
                        "type": "string",
                        "description": "Optional contract type (H1, H2, H3, H4, H5)."
                    },
                    "producer_task": {
                        "type": "string",
                        "description": "Optional producing-task identifier."
                    }
                },
                "additionalProperties": False
            },
            handler=self.handle_get_committed_contracts
        )

        # 5. ledger_get_audit_history
        self.register_tool(
            name="ledger_get_audit_history",
            description="Query the adversarial auditor verdict history (audit_feedback_log).",
            input_schema={
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "string",
                        "description": "Optional task id to filter the history."
                    },
                    "verdict": {
                        "type": "string",
                        "enum": ["PASS", "FAIL"],
                        "description": "Optional verdict filter."
                    },
                    "limit": {
                        "type": "integer",
                        "default": 20,
                        "description": "Maximum number of records to return (default 20)."
                    }
                },
                "additionalProperties": False
            },
            handler=self.handle_get_audit_history
        )

        # 6. ledger_get_summary_stats
        self.register_tool(
            name="ledger_get_summary_stats",
            description="Return global runtime metrics: contracts, audits, mean score and approval rate.",
            input_schema={
                "type": "object",
                "properties": {},
                "additionalProperties": False
            },
            handler=self.handle_get_summary_stats
        )

    # ---------------------------------------------------------------------------
    # MANEJADORES DE HERRAMIENTAS
    # ---------------------------------------------------------------------------
    def handle_get_data_version(self, args: Dict[str, Any]) -> Dict[str, Any]:
        with self._get_ro_connection() as conn:
            cur = conn.execute("PRAGMA data_version;")
            ver = cur.fetchone()[0]
            return {
                "db_path": str(self.db_path),
                "data_version": ver,
                "note": "If data_version is unchanged between queries, the database content is identical (O(1))."
            }

    def handle_list_workflows(self, args: Dict[str, Any]) -> Dict[str, Any]:
        with self._get_ro_connection() as conn:
            cur = conn.execute("""
                SELECT 
                    workflow_name,
                    COUNT(*) as total_tasks,
                    SUM(CASE WHEN state = 'SUCCEEDED' THEN 1 ELSE 0 END) as succeeded,
                    SUM(CASE WHEN state = 'FAILED' THEN 1 ELSE 0 END) as failed,
                    SUM(CASE WHEN state = 'RUNNING' THEN 1 ELSE 0 END) as running,
                    SUM(CASE WHEN state = 'PENDING' THEN 1 ELSE 0 END) as pending,
                    MIN(created_at) as started_at,
                    MAX(updated_at) as last_activity
                FROM execution_ledger
                GROUP BY workflow_name
                ORDER BY last_activity DESC;
            """)
            rows = [dict(r) for r in cur.fetchall()]
            return {
                "total_workflows": len(rows),
                "workflows": rows
            }

    def handle_get_workflow_tasks(self, args: Dict[str, Any]) -> Dict[str, Any]:
        wf_name = args.get("workflow_name")
        with self._get_ro_connection() as conn:
            cur = conn.execute("""
                SELECT 
                    task_id, workflow_name, state, agent, attempt,
                    payload_hash, error_report, created_at, updated_at
                FROM execution_ledger
                WHERE workflow_name = ?
                ORDER BY updated_at ASC;
            """, (wf_name,))
            tasks = [dict(r) for r in cur.fetchall()]
            return {
                "workflow_name": wf_name,
                "task_count": len(tasks),
                "tasks": tasks
            }

    def handle_get_committed_contracts(self, args: Dict[str, Any]) -> Dict[str, Any]:
        query = "SELECT contract_id, superstep, contract_type, producer_task, payload_json, sha256_checksum, promoted_at FROM committed_contracts WHERE 1=1"
        params: List[Any] = []

        if "superstep" in args and args["superstep"] is not None:
            query += " AND superstep = ?"
            params.append(args["superstep"])
        if "contract_type" in args and args["contract_type"]:
            query += " AND contract_type = ?"
            params.append(args["contract_type"])
        if "producer_task" in args and args["producer_task"]:
            query += " AND producer_task = ?"
            params.append(args["producer_task"])

        query += " ORDER BY superstep ASC, promoted_at ASC;"

        with self._get_ro_connection() as conn:
            cur = conn.execute(query, params)
            contracts = []
            for r in cur.fetchall():
                row_dict = dict(r)
                payload_str = row_dict.get("payload_json") or ""
                computed_sha = hashlib.sha256(payload_str.encode("utf-8")).hexdigest()
                is_valid_hash = (computed_sha == row_dict.get("sha256_checksum"))
                
                # Try to parse the JSON for readability
                try:
                    parsed_payload = json.loads(payload_str)
                except Exception:
                    parsed_payload = payload_str

                contracts.append({
                    "contract_id": row_dict["contract_id"],
                    "superstep": row_dict["superstep"],
                    "contract_type": row_dict["contract_type"],
                    "producer_task": row_dict["producer_task"],
                    "sha256_checksum": row_dict["sha256_checksum"],
                    "sha256_verified": is_valid_hash,
                    "promoted_at": row_dict["promoted_at"],
                    "payload": parsed_payload
                })

            return {
                "count": len(contracts),
                "contracts": contracts
            }

    def handle_get_audit_history(self, args: Dict[str, Any]) -> Dict[str, Any]:
        query = "SELECT feedback_id, task_id, attempt, verdict, score, defect_report_json, payload_hash, remediation_status, latency_ms, created_at FROM audit_feedback_log WHERE 1=1"
        params: List[Any] = []

        if "task_id" in args and args["task_id"]:
            query += " AND task_id = ?"
            params.append(args["task_id"])
        if "verdict" in args and args["verdict"]:
            query += " AND verdict = ?"
            params.append(args["verdict"])

        limit = args.get("limit", 20)
        query += " ORDER BY feedback_id DESC LIMIT ?;"
        params.append(limit)

        with self._get_ro_connection() as conn:
            cur = conn.execute(query, params)
            audits = []
            for r in cur.fetchall():
                row_dict = dict(r)
                defect_raw = row_dict.get("defect_report_json") or "{}"
                try:
                    defect_parsed = json.loads(defect_raw)
                except Exception:
                    defect_parsed = defect_raw

                audits.append({
                    "feedback_id": row_dict["feedback_id"],
                    "task_id": row_dict["task_id"],
                    "attempt": row_dict["attempt"],
                    "verdict": row_dict["verdict"],
                    "score": row_dict["score"],
                    "defect_report": defect_parsed,
                    "remediation_status": row_dict["remediation_status"],
                    "latency_ms": row_dict["latency_ms"],
                    "created_at": row_dict["created_at"]
                })

            return {
                "count": len(audits),
                "audits": audits
            }

    def handle_get_summary_stats(self, args: Dict[str, Any]) -> Dict[str, Any]:
        with self._get_ro_connection() as conn:
            # Contratos
            c_contracts = conn.execute("SELECT COUNT(*) FROM committed_contracts;").fetchone()[0]
            # Audits
            aud_stats = conn.execute("""
                SELECT 
                    COUNT(*) as total_audits,
                    AVG(score) as avg_score,
                    SUM(CASE WHEN verdict = 'PASS' THEN 1 ELSE 0 END) as pass_count,
                    SUM(CASE WHEN verdict = 'FAIL' THEN 1 ELSE 0 END) as fail_count
                FROM audit_feedback_log;
            """).fetchone()

            # Tareas del ledger
            ledger_stats = conn.execute("""
                SELECT 
                    COUNT(*) as total_tasks,
                    SUM(CASE WHEN state = 'SUCCEEDED' THEN 1 ELSE 0 END) as succeeded_tasks,
                    SUM(CASE WHEN state = 'FAILED' THEN 1 ELSE 0 END) as failed_tasks
                FROM execution_ledger;
            """).fetchone()

            # Data version
            d_ver = conn.execute("PRAGMA data_version;").fetchone()[0]

            db_size_bytes = self.db_path.stat().st_size if self.db_path.exists() else 0

            return {
                "database_path": str(self.db_path),
                "database_size_bytes": db_size_bytes,
                "current_data_version": d_ver,
                "total_committed_contracts": c_contracts,
                "audit_metrics": {
                    "total_audits": aud_stats["total_audits"],
                    "average_score": round(aud_stats["avg_score"], 2) if aud_stats["avg_score"] is not None else 0.0,
                    "pass_count": aud_stats["pass_count"] or 0,
                    "fail_count": aud_stats["fail_count"] or 0,
                    "pass_rate_pct": round((aud_stats["pass_count"] / aud_stats["total_audits"] * 100), 1) if aud_stats["total_audits"] else 0.0
                },
                "task_metrics": {
                    "total_ledger_tasks": ledger_stats["total_tasks"],
                    "succeeded_tasks": ledger_stats["succeeded_tasks"] or 0,
                    "failed_tasks": ledger_stats["failed_tasks"] or 0
                }
            }


def main():
    parser = argparse.ArgumentParser(description="Micro-Servidor MCP de Inspeccion Transaccional SQLite WAL")
    parser.add_argument("--db", default=os.getenv("WORKFLOW_STATE_DB", ".workflow_state.db"), help="Ruta a .workflow_state.db")
    args = parser.parse_args()

    server = SQLiteLedgerMCPServer(db_path=args.db)
    server.run()


if __name__ == "__main__":
    main()
