#!/usr/bin/env python3
"""
scripts/workflow_monitor.py - Reactive O(1) TUI and web dashboard over the SQLite WAL store
100% Python Standard Library. Zero external dependencies.
"""
import argparse
import hashlib
import http.server
import json
import os
from pathlib import Path
import socketserver
import sqlite3
import sys
import threading
import time
from typing import Any, Dict, List, Optional, Tuple

# UTF-8 hardening on Windows consoles (prevents UnicodeEncodeError under cp1252)
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

# ANSI terminal colour codes
CLR_RESET = "\033[0m"
CLR_BOLD = "\033[1m"
CLR_DIM = "\033[2m"
CLR_GREEN = "\033[32m"
CLR_YELLOW = "\033[33m"
CLR_RED = "\033[31m"
CLR_CYAN = "\033[36m"
CLR_BLUE = "\033[34m"
CLR_MAGENTA = "\033[35m"


class WorkflowStateReader:
    """Read-only state reader with O(1) reactive change detection via PRAGMA data_version."""

    def __init__(self, db_path: str):
        self.db_path = Path(db_path).resolve()
        if not self.db_path.exists():
            raise FileNotFoundError(f"SQLite database does not exist: {self.db_path}")

    def _get_ro_conn(self) -> sqlite3.Connection:
        uri = f"{self.db_path.as_uri()}?mode=ro"
        conn = sqlite3.connect(uri, uri=True, timeout=5.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout = 5000;")
        return conn

    def get_data_version(self) -> int:
        """Read PRAGMA data_version in O(1) from WAL shared memory."""
        with self._get_ro_conn() as conn:
            cur = conn.execute("PRAGMA data_version;")
            return cur.fetchone()[0]

    def fetch_full_state(self) -> Dict[str, Any]:
        """Read the consolidated runtime state in a single read transaction."""
        with self._get_ro_conn() as conn:
            data_ver = conn.execute("PRAGMA data_version;").fetchone()[0]

            # 1. Workflow and task summary
            cur_wf = conn.execute("""
                SELECT 
                    workflow_name,
                    COUNT(*) as total_tasks,
                    SUM(CASE WHEN state = 'SUCCEEDED' THEN 1 ELSE 0 END) as succeeded,
                    SUM(CASE WHEN state = 'FAILED' THEN 1 ELSE 0 END) as failed,
                    SUM(CASE WHEN state = 'RUNNING' THEN 1 ELSE 0 END) as running,
                    SUM(CASE WHEN state = 'PENDING' THEN 1 ELSE 0 END) as pending,
                    MAX(updated_at) as last_activity
                FROM execution_ledger
                GROUP BY workflow_name
                ORDER BY last_activity DESC;
            """)
            workflows = [dict(r) for r in cur_wf.fetchall()]

            # 2. Metricas de Auditoria Adversarial
            cur_aud = conn.execute("""
                SELECT 
                    feedback_id, task_id, attempt, verdict, score,
                    defect_report_json, latency_ms, created_at
                FROM audit_feedback_log
                ORDER BY feedback_id DESC
                LIMIT 8;
            """)
            audits = []
            for r in cur_aud.fetchall():
                row = dict(r)
                try:
                    row["defect_report"] = json.loads(row["defect_report_json"] or "{}")
                except Exception:
                    row["defect_report"] = {}
                audits.append(row)

            # Aggregated audit metrics
            cur_aud_agg = conn.execute("""
                SELECT 
                    COUNT(*) as total_audits,
                    AVG(score) as avg_score,
                    SUM(CASE WHEN verdict = 'PASS' THEN 1 ELSE 0 END) as pass_count,
                    SUM(CASE WHEN verdict = 'FAIL' THEN 1 ELSE 0 END) as fail_count
                FROM audit_feedback_log;
            """).fetchone()

            # 3. Contracts Inmutables Comprometidos
            cur_contracts = conn.execute("""
                SELECT 
                    contract_id, superstep, contract_type, producer_task,
                    sha256_checksum, payload_json, promoted_at
                FROM committed_contracts
                ORDER BY superstep DESC, promoted_at DESC
                LIMIT 8;
            """)
            contracts = []
            for r in cur_contracts.fetchall():
                row = dict(r)
                payload_str = row.get("payload_json") or ""
                calc_sha = hashlib.sha256(payload_str.encode("utf-8")).hexdigest()
                row["verified"] = (calc_sha == row.get("sha256_checksum"))
                contracts.append(row)

            total_contracts = conn.execute("SELECT COUNT(*) FROM committed_contracts;").fetchone()[0]
            db_size = self.db_path.stat().st_size if self.db_path.exists() else 0

            return {
                "db_path": str(self.db_path),
                "db_size_bytes": db_size,
                "data_version": data_ver,
                "total_committed_contracts": total_contracts,
                "workflows": workflows,
                "audits": audits,
                "audit_summary": {
                    "total_audits": cur_aud_agg["total_audits"] or 0,
                    "avg_score": round(cur_aud_agg["avg_score"] or 0.0, 1),
                    "pass_count": cur_aud_agg["pass_count"] or 0,
                    "fail_count": cur_aud_agg["fail_count"] or 0,
                    "pass_rate_pct": round((cur_aud_agg["pass_count"] / cur_aud_agg["total_audits"] * 100), 1) if cur_aud_agg["total_audits"] else 0.0
                },
                "contracts": contracts,
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
            }


class TerminalRenderer:
    """Render the dashboard to the console as an ANSI table with progress bars."""

    @staticmethod
    def format_progress_bar(completed: int, total: int, width: int = 15) -> str:
        if total <= 0:
            return f"{CLR_DIM}[{'?' * width}] 0%{CLR_RESET}"
        pct = min(1.0, max(0.0, completed / total))
        filled = int(round(width * pct))
        bar = "?" * filled + "?" * (width - filled)
        pct_label = f"{int(pct * 100)}%"
        color = CLR_GREEN if pct == 1.0 else (CLR_CYAN if pct > 0.5 else CLR_YELLOW)
        return f"{color}[{bar}] {pct_label:>4}{CLR_RESET}"

    @classmethod
    def render(cls, state: Dict[str, Any], clear_screen: bool = False) -> None:
        lines: List[str] = []
        if clear_screen:
            # ANSI screen clear, compatible with Windows Terminal and PowerShell
            lines.append("\033[2J\033[H")

        # Header
        size_kb = round(state["db_size_bytes"] / 1024, 1)
        header_title = f" AGENTIC-CONFIG-HUB | REACTIVE DASHBOARD IN O(1) "
        border = "?" * 78
        lines.append(f"{CLR_BLUE}{border}{CLR_RESET}")
        lines.append(f"{CLR_BOLD}{CLR_CYAN}{header_title.center(78)}{CLR_RESET}")
        lines.append(f"{CLR_DIM}DB: {state['db_path']} ({size_kb} KB) | WAL Data Version: {state['data_version']} | {state['timestamp']}{CLR_RESET}")
        lines.append(f"{CLR_BLUE}{border}{CLR_RESET}")

        # 1. Global metrics
        aud_sum = state["audit_summary"]
        rate_clr = CLR_GREEN if aud_sum["pass_rate_pct"] >= 90 else (CLR_YELLOW if aud_sum["pass_rate_pct"] >= 75 else CLR_RED)
        lines.append(f"{CLR_BOLD}[#] METRICAS DEL RUNTIME:{CLR_RESET}")
        lines.append(
            f"   - Contracts Promoted: {CLR_BOLD}{state['total_committed_contracts']}{CLR_RESET}   "
            f"- Auditorias Totales: {CLR_BOLD}{aud_sum['total_audits']}{CLR_RESET}   "
            f"- Aprobaciones: {CLR_GREEN}{aud_sum['pass_count']}{CLR_RESET}   "
            f"- Rechazos: {CLR_RED}{aud_sum['fail_count']}{CLR_RESET}   "
            f"- Rate de Aprobacion: {rate_clr}{aud_sum['pass_rate_pct']}%{CLR_RESET} (Prom: {aud_sum['avg_score']}/100)"
        )
        lines.append("")

        # 2. Active workflows and progress
        lines.append(f"{CLR_BOLD}WORKFLOWS AND TASK FRONTIER:{CLR_RESET}")
        if not state["workflows"]:
            lines.append(f"   {CLR_DIM}(no runs recorded in execution_ledger){CLR_RESET}")
        else:
            lines.append(f"   {'WORKFLOW':<24} {'PROGRESS':<24} {'SUCC':<6} {'FAIL':<6} {'RUN':<6} {'PEND':<6}")
            lines.append(f"   {'-'*24} {'-'*24} {'-'*6} {'-'*6} {'-'*6} {'-'*6}")
            for wf in state["workflows"]:
                name = wf["workflow_name"][:23]
                prog = cls.format_progress_bar(wf["succeeded"] or 0, wf["total_tasks"])
                s_succ = f"{CLR_GREEN}{wf['succeeded'] or 0}{CLR_RESET}"
                s_fail = f"{CLR_RED}{wf['failed'] or 0}{CLR_RESET}" if wf['failed'] else "0"
                s_run = f"{CLR_YELLOW}{wf['running'] or 0}{CLR_RESET}" if wf['running'] else "0"
                s_pend = f"{wf['pending'] or 0}"
                lines.append(f"   {name:<24} {prog:<33} {s_succ:<15} {s_fail:<15} {s_run:<15} {s_pend:<6}")
        lines.append("")

        # 3. Evaluator-optimizer loop (audits)
        lines.append(f"{CLR_BOLD}ADVERSARIAL AUDIT HISTORY (LAYER 2):{CLR_RESET}")
        if not state["audits"]:
            lines.append(f"   {CLR_DIM}(no audits recorded in audit_feedback_log){CLR_RESET}")
        else:
            lines.append(f"   {'ID':<4} {'AUDITED TASK':<30} {'VERDICT':<12} {'SCORE':<8} {'DEFECTS':<10} {'LATENCY':<10}")
            lines.append(f"   {'-'*4} {'-'*30} {'-'*12} {'-'*8} {'-'*10} {'-'*10}")
            for a in state["audits"]:
                v_str = f"{CLR_GREEN}PASS{CLR_RESET}" if a["verdict"] == "PASS" else f"{CLR_RED}FAIL{CLR_RESET}"
                sc_str = f"{CLR_GREEN}{a['score']}/100{CLR_RESET}" if a["score"] >= 90 else f"{CLR_RED}{a['score']}/100{CLR_RESET}"
                defects_count = len(a["defect_report"].get("defects", []))
                def_str = f"{CLR_RED}{defects_count} def{CLR_RESET}" if defects_count else f"{CLR_GREEN}0 def{CLR_RESET}"
                lat_str = f"{a['latency_ms']:.1f} ms" if a.get("latency_ms") else "-"
                t_name = a["task_id"][:29]
                lines.append(f"   {a['feedback_id']:<4} {t_name:<30} {v_str:<21} {sc_str:<17} {def_str:<19} {lat_str:<10}")
        lines.append("")

        # 4. Latest immutable contracts
        lines.append(f"{CLR_BOLD}PROMOTED CONTRACTS (LAYER 3 - WAL):{CLR_RESET}")
        if not state["contracts"]:
            lines.append(f"   {CLR_DIM}(no contracts promoted in committed_contracts){CLR_RESET}")
        else:
            lines.append(f"   {'SUPERSTEP':<11} {'TYPE':<6} {'CONTRACT ID':<30} {'PRODUCER':<22} {'INTEGRITY':<10}")
            lines.append(f"   {'-'*11} {'-'*6} {'-'*30} {'-'*22} {'-'*10}")
            for c in state["contracts"]:
                verif_str = f"{CLR_GREEN}SHA-256 OK{CLR_RESET}" if c["verified"] else f"{CLR_RED}SHA MISMATCH{CLR_RESET}"
                c_id = c["contract_id"][:29]
                prod = c["producer_task"][:21]
                lines.append(f"   Superpaso {c['superstep']:<2} {c['contract_type']:<6} {c_id:<30} {prod:<22} {verif_str}")

        lines.append(f"{CLR_BLUE}{border}{CLR_RESET}")
        sys.stdout.write("\n".join(lines) + "\n")
        sys.stdout.flush()


def run_watch_loop(reader: WorkflowStateReader, interval: float = 1.0) -> None:
    """O(1) reactive loop: refresh only when PRAGMA data_version changes."""
    last_version = -1
    sys.stdout.write(f"{CLR_CYAN}[MONITOR O(1)] Iniciando observacion reactiva sobre {reader.db_path} (Refresco cada {interval}s)... Presiona Ctrl+C para salir.{CLR_RESET}\n")
    sys.stdout.flush()

    try:
        while True:
            current_version = reader.get_data_version()
            if current_version != last_version:
                state = reader.fetch_full_state()
                TerminalRenderer.render(state, clear_screen=True)
                last_version = current_version
            time.sleep(interval)
    except KeyboardInterrupt:
        sys.stdout.write(f"\n{CLR_YELLOW}[MONITOR O(1)] Reactive monitor stopped by the user.{CLR_RESET}\n")
        sys.stdout.flush()


# ---------------------------------------------------------------------------
# MINI-SERVIDOR WEB REACTIVO EN PYTHON STDLIB (OPCI?N --web)
# ---------------------------------------------------------------------------
HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Agentic Config Hub - Reactive Dashboard</title>
  <style>
    :root {
      --bg: #0d1117; --card-bg: #161b22; --border: #30363d;
      --text: #c9d1d9; --text-dim: #8b949e; --accent: #58a6ff;
      --green: #3fb950; --red: #f85149; --yellow: #d29922;
    }
    body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: var(--bg); color: var(--text); margin: 0; padding: 20px; }
    .header { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid var(--border); padding-bottom: 15px; margin-bottom: 20px; }
    .header h1 { margin: 0; font-size: 22px; color: var(--accent); }
    .badge { background: #21262d; border: 1px solid var(--border); padding: 4px 10px; border-radius: 6px; font-size: 13px; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-bottom: 25px; }
    .card { background: var(--card-bg); border: 1px solid var(--border); border-radius: 8px; padding: 15px; }
    .card h3 { margin: 0 0 8px 0; font-size: 13px; color: var(--text-dim); text-transform: uppercase; }
    .card .val { font-size: 26px; font-weight: bold; }
    .val.green { color: var(--green); } .val.red { color: var(--red); } .val.accent { color: var(--accent); }
    table { width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 13px; }
    th, td { text-align: left; padding: 10px; border-bottom: 1px solid var(--border); }
    th { color: var(--text-dim); background: #161b22; }
    .pill { padding: 2px 8px; border-radius: 4px; font-weight: bold; font-size: 11px; }
    .pill.pass { background: rgba(63, 185, 80, 0.2); color: var(--green); border: 1px solid var(--green); }
    .pill.fail { background: rgba(248, 81, 73, 0.2); color: var(--red); border: 1px solid var(--red); }
    .pulse { animation: pulse-anim 1.5s infinite; }
    @keyframes pulse-anim { 0% { opacity: 1; } 50% { opacity: 0.4; } 100% { opacity: 1; } }
  </style>
</head>
<body>
  <div class="header">
    <h1>? Agentic Config Hub ? Dashboard Reactive O(1)</h1>
    <div class="badge"><span class="pulse" style="color: var(--green);">?</span> WAL Data Version: <b id="d-version">-</b> | <span id="last-updated">Loading...</span></div>
  </div>

  <div class="grid">
    <div class="card"><h3>Contracts Promoted</h3><div class="val accent" id="m-contracts">-</div></div>
    <div class="card"><h3>Total Audits</h3><div class="val" id="m-audits">-</div></div>
    <div class="card"><h3>Approval Rate</h3><div class="val green" id="m-rate">-</div></div>
    <div class="card"><h3>Score Average</h3><div class="val" id="m-avg">-</div></div>
  </div>

  <div class="card" style="margin-bottom: 20px;">
    <h3>Active Workflows and Progress</h3>
    <table id="tbl-workflows">
      <thead><tr><th>Workflow</th><th>Total Tasks</th><th>Succeeded</th><th>Failed</th><th>Running</th><th>Pending</th></tr></thead>
      <tbody></tbody>
    </table>
  </div>

  <div class="card" style="margin-bottom: 20px;">
    <h3>Adversarial Audit History (Layer 2)</h3>
    <table id="tbl-audits">
      <thead><tr><th>ID</th><th>Task</th><th>Attempt</th><th>Verdict</th><th>Score</th><th>Latencia</th></tr></thead>
      <tbody></tbody>
    </table>
  </div>

  <script>
    let currentVersion = -1;
    async function checkUpdate() {
      try {
        const res = await fetch('/api/state');
        const data = await res.json();
        if (data.data_version !== currentVersion) {
          currentVersion = data.data_version;
          updateUI(data);
        }
      } catch (e) { console.error("Error polling state:", e); }
    }

    function updateUI(data) {
      document.getElementById('d-version').innerText = data.data_version;
      document.getElementById('last-updated').innerText = data.timestamp;
      document.getElementById('m-contracts').innerText = data.total_committed_contracts;
      document.getElementById('m-audits').innerText = data.audit_summary.total_audits;
      document.getElementById('m-rate').innerText = data.audit_summary.pass_rate_pct + '%';
      document.getElementById('m-avg').innerText = data.audit_summary.avg_score + '/100';

      // Workflows
      const wfTbody = document.querySelector('#tbl-workflows tbody');
      wfTbody.innerHTML = (data.workflows.length === 0) ? '<tr><td colspan="6">Sin workflows</td></tr>' :
        data.workflows.map(w => `<tr>
          <td><b>${w.workflow_name}</b></td><td>${w.total_tasks}</td>
          <td style="color:var(--green)">${w.succeeded || 0}</td>
          <td style="color:var(--red)">${w.failed || 0}</td>
          <td style="color:var(--yellow)">${w.running || 0}</td>
          <td>${w.pending || 0}</td></tr>`).join('');

      // Audits
      const audTbody = document.querySelector('#tbl-audits tbody');
      audTbody.innerHTML = (data.audits.length === 0) ? '<tr><td colspan="6">Sin auditorias</td></tr>' :
        data.audits.map(a => `<tr>
          <td>#${a.feedback_id}</td><td><b>${a.task_id}</b></td><td>${a.attempt}</td>
          <td><span class="pill ${a.verdict === 'PASS' ? 'pass' : 'fail'}">${a.verdict}</span></td>
          <td><b>${a.score}/100</b></td><td>${a.latency_ms ? a.latency_ms.toFixed(1) + ' ms' : '-'}</td></tr>`).join('');
    }

    // Lightweight client-side polling, once per second
    setInterval(checkUpdate, 1000);
    checkUpdate();
  </script>
</body>
</html>
"""

def run_web_server(reader: WorkflowStateReader, port: int = 8080) -> None:
    """Start a stdlib HTTP server that serves the reactive dashboard locally."""
    class WebHandler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/" or self.path == "/index.html":
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(HTML_TEMPLATE.encode("utf-8"))
            elif self.path == "/api/state":
                state = reader.fetch_full_state()
                payload = json.dumps(state, ensure_ascii=False)
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(payload.encode("utf-8"))
            else:
                self.send_response(404)
                self.end_headers()

        def log_message(self, format, *args):
            # Silenciar logs HTTP ordinarios en consola
            pass

    server_address = ("", port)
    with socketserver.TCPServer(server_address, WebHandler) as httpd:
        sys.stdout.write(f"{CLR_GREEN}>> Servidor Web Reactive disponible en http://localhost:{port}/{CLR_RESET}\n")
        sys.stdout.write(f"{CLR_DIM}Press Ctrl+C to stop the server.{CLR_RESET}\n")
        sys.stdout.flush()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            sys.stdout.write(f"\n{CLR_YELLOW}[WEB] Servidor web detenido.{CLR_RESET}\n")


def main():
    parser = argparse.ArgumentParser(description="Reactive TUI / web dashboard in O(1) over SQLite WAL")
    parser.add_argument("--db", default=os.getenv("WORKFLOW_STATE_DB", ".workflow_state.db"), help="Ruta a .workflow_state.db")
    parser.add_argument("--watch", action="store_true", help="Enable the live reactive TUI with O(1) passive polling")
    parser.add_argument("--interval", type=float, default=1.0, help="Polling interval in seconds for --watch (default: 1.0s)")
    parser.add_argument("--web", action="store_true", help="Lanza el mini-servidor web reactivo local")
    parser.add_argument("--port", type=int, default=8080, help="Port for the local web server (default: 8080)")
    parser.add_argument("--json", action="store_true",
                        help="Emit the result as machine-readable JSON instead of text.")
    args = parser.parse_args()

    reader = WorkflowStateReader(db_path=args.db)

    if args.web:
        run_web_server(reader, port=args.port)
    elif args.watch:
        run_watch_loop(reader, interval=args.interval)
    else:
        # Immediate terminal snapshot
        state = reader.fetch_full_state()
        if args.json:
            sys.stdout.write(json.dumps(state, indent=2, default=str) + "\n")
        else:
            TerminalRenderer.render(state, clear_screen=False)


if __name__ == "__main__":
    main()
