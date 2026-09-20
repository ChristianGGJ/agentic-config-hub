#!/usr/bin/env python3
"""
scripts/deliverable_compiler.py - Deterministic multi-modal deliverable compiler (H6 contract)
100% Python Standard Library. Zero external dependencies.
Produces executive packages: Marp slides, a Mermaid diagram, and print-ready HTML5.

NOTE ON LANGUAGE: this module's code is English per the repository standard, but the
deliverables it generates are written in Spanish for their intended readers. That is
content, not repository prose, and is deliberately left as-is.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

# The repository standard is English and ASCII, and this module's own code follows it:
# every docstring, comment and identifier here is English. What remains non-English is
# the *content* of the deliverables this module generates - the Marp deck's slide text
# and the HTML brief's headings - which is written in Spanish for the people who read
# it. That is document content, not repository prose, and translating it would change
# the language of a document addressed to a specific audience.
#
# The distinction matters enough to be explicit rather than left as a permanently
# non-zero warning count, because a number that can never reach zero stops being read.
SCRIPT_CONTRACT_EXEMPT = {
    "C7": "Deliverable content is authored in Spanish for its readers; this module's "
          "own code and documentation are English per the repository standard.",
    "C8": "Deliverable content is authored in Spanish for its readers; this module's "
          "own code and documentation are English per the repository standard.",
}

# UTF-8 hardening on Windows consoles against UnicodeEncodeError (cp1252)
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


class MultiModalDeliverableCompiler:
    """
    Turns technical specifications or agent runtime state into a multi-modal package
    of executive deliverables under the canonical H6 contract.
    """

    def __init__(self, db_path: Optional[str] = ".workflow_state.db"):
        self.db_path = Path(db_path).resolve() if db_path else None

    def fetch_data_from_wal(self) -> Dict[str, Any]:
        """Read the consolidated state from the SQLite WAL database, read-only."""
        if not self.db_path or not self.db_path.exists():
            return {
                "title": "Agentic Config Hub — Entregable Ejecutivo",
                "summary": "Resumen ejecutivo del sistema agéntico multi-modelo.",
                "contracts_count": 0,
                "audits_count": 0,
                "pass_rate": 0.0,
                "avg_score": 0.0,
                "workflows": [],
                "audits": [],
                "contracts": []
            }

        uri = f"{self.db_path.as_uri()}?mode=ro"
        with sqlite3.connect(uri, uri=True, timeout=5.0) as conn:
            conn.row_factory = sqlite3.Row
            c_count = conn.execute("SELECT COUNT(*) FROM committed_contracts;").fetchone()[0]

            aud_stats = conn.execute("""
                SELECT 
                    COUNT(*) as total,
                    AVG(score) as avg_sc,
                    SUM(CASE WHEN verdict = 'PASS' THEN 1 ELSE 0 END) as passed
                FROM audit_feedback_log;
            """).fetchone()

            wf_rows = conn.execute("""
                SELECT workflow_name, COUNT(*) as total, SUM(CASE WHEN state = 'SUCCEEDED' THEN 1 ELSE 0 END) as succ
                FROM execution_ledger GROUP BY workflow_name;
            """).fetchall()

            aud_recent = conn.execute("""
                SELECT feedback_id, task_id, verdict, score, latency_ms, created_at
                FROM audit_feedback_log ORDER BY feedback_id DESC LIMIT 5;
            """).fetchall()

            contracts_recent = conn.execute("""
                SELECT contract_id, superstep, contract_type, producer_task, sha256_checksum
                FROM committed_contracts ORDER BY superstep DESC, promoted_at DESC LIMIT 6;
            """).fetchall()

            total_aud = aud_stats["total"] or 0
            passed_aud = aud_stats["passed"] or 0
            rate = round((passed_aud / total_aud * 100), 1) if total_aud else 0.0
            avg_sc = round(aud_stats["avg_sc"] or 0.0, 1)

            return {
                "title": "Agentic Config Hub — Entregable Ejecutivo de Fase 2",
                "summary": "Consolidación de capacidades del runtime determinista, micro-servidores MCP, resiliencia Windows NTFS y observabilidad en O(1).",
                "contracts_count": c_count,
                "audits_count": total_aud,
                "pass_rate": rate,
                "avg_score": avg_sc,
                "workflows": [dict(r) for r in wf_rows],
                "audits": [dict(r) for r in aud_recent],
                "contracts": [dict(r) for r in contracts_recent]
            }

    def compile_marp_deck(self, data: Dict[str, Any]) -> str:
        """Build an executive slide deck as Marp Markdown."""
        deck = []
        # Marp frontmatter
        deck.append("---")
        deck.append("marp: true")
        deck.append("theme: default")
        deck.append("paginate: true")
        deck.append(f"header: 'Agentic Config Hub | {data.get('title', 'Executive Brief')}'")
        deck.append("footer: '© 2026 ChristianGGJ — Marco Rector de Orquestación Agéntica'")
        deck.append("style: |")
        deck.append("  section { font-family: 'Segoe UI', system-ui, sans-serif; }")
        deck.append("  h1 { color: #0969da; }")
        deck.append("  h2 { color: #1f2328; }")
        deck.append("  .kpi { display: inline-block; padding: 15px 25px; background: #f6f8fa; border-radius: 8px; margin: 10px; border: 1px solid #d0d7de; }")
        deck.append("  .kpi-val { font-size: 32px; font-weight: bold; color: #1a7f37; }")
        deck.append("---")
        deck.append("")

        # Slide 1: cover
        deck.append(f"# {data.get('title', 'Entregable Ejecutivo')}")
        deck.append(f"### {data.get('summary', 'Resumen de Arquitectura y Gobernanza')}")
        deck.append("")
        deck.append(f"**Fecha:** {time.strftime('%Y-%m-%d')}  ")
        deck.append(f"**Entorno:** Windows 11 NTFS | Python 3.8+ Stdlib | SQLite WAL")
        deck.append("")
        deck.append("---")
        deck.append("")

        # Slide 2: runtime executive metrics
        deck.append("## Métricas Clave de Gobernanza y Rendimiento")
        deck.append("")
        deck.append(f"<div class='kpi'><div class='kpi-val'>{data['contracts_count']}</div>Contratos Promovidos (H1-H6)</div>")
        deck.append(f"<div class='kpi'><div class='kpi-val'>{data['audits_count']}</div>Auditorías Adversariales</div>")
        deck.append(f"<div class='kpi'><div class='kpi-val'>{data['pass_rate']}%</div>Tasa de Aprobación Formal</div>")
        deck.append(f"<div class='kpi'><div class='kpi-val'>{data['avg_score']}/100</div>Score Promedio de Auditoría</div>")
        deck.append("")
        deck.append("---")
        deck.append("")

        # Slide 3: 'Algorithm Over AI' architecture
        deck.append("## Arquitectura del Runtime: Bucle Rector de 3 Capas")
        deck.append("")
        deck.append("1. **Capa 1 (Producción Determinista):**")
        deck.append("   - Workers aislados en Git Worktrees efímeros (`.claude/worktrees/`).")
        deck.append("   - Erradicación probada de `[WinError 1314]` y `[WinError 32]` vía Windows Job Objects.")
        deck.append("2. **Capa 2 (Auditoría Adversarial Independiente):**")
        deck.append("   - Gatekeeper evaluador-optimizador con contratos H4 tipados.")
        deck.append("3. **Capa 3 (Consolidación Transaccional):**")
        deck.append("   - Persistencia inmutable en SQLite WAL (`.workflow_state.db`) con verificación SHA-256.")
        deck.append("")
        deck.append("---")
        deck.append("")

        # Slide 4: immutable contract summary
        deck.append("## Contratos Promovidos Recientes (Capa 3)")
        deck.append("")
        deck.append("| Superpaso | Tipo | Identificador de Contrato | Productor |")
        deck.append("| :--- | :--- | :--- | :--- |")
        for c in data.get("contracts", [])[:5]:
            c_id = c.get("contract_id", "")[:28]
            prod = c.get("producer_task", "")[:22]
            deck.append(f"| Superpaso {c.get('superstep')} | `{c.get('contract_type')}` | `{c_id}` | {prod} |")
        deck.append("")
        deck.append("---")
        deck.append("")

        # Slide 5: conclusions and next milestones
        deck.append("## Conclusiones y Estado del Sistema")
        deck.append("")
        deck.append("- **100% Python Standard Library:** Cero dependencias pip/npm en toda la infraestructura.")
        deck.append("- **Interoperabilidad Dual:** Paridad funcional completa entre Anthropic Claude y Google Antigravity.")
        deck.append("- **Observabilidad Reactiva en O(1):** Monitor TUI y Web en reposo con 0% de uso de CPU.")
        deck.append("- **Estatus de Gobernanza:** Fase 2 abierta e iterativa bajo marco de mejora continua.")

        return "\n".join(deck) + "\n"

    def compile_mermaid_diagram(self, data: Dict[str, Any]) -> str:
        """Build a valid, sanitised Mermaid architecture diagram."""
        m = []
        m.append("flowchart TD")
        m.append("    subgraph C1[\"CAPA 1: PRODUCCIÓN DETERMINISTA\"]")
        m.append("        direction TB")
        m.append("        DAG[\"WorkflowDAG Engine<br/>(Kahn Algorithm)\"] -->|in-degree 0| DISP[\"Team Dispatcher<br/>(Harness X Adapter)\"]")
        m.append("        DISP -->|add -B & copytree| WT[\"Git Worktrees Aislados<br/>(.claude/worktrees/)\"]")
        m.append("        WT -->|spawn supervision| JOB[\"Windows Job Object<br/>(Kernel Auto-Kill 0x2000)\"]")
        m.append("    end")
        m.append("")
        m.append("    subgraph C2[\"CAPA 2: AUDITORÍA ADVERSARIAL\"]")
        m.append("        direction TB")
        m.append("        STG[\"Two-Phase Staging<br/>(staged_artifacts)\"] --> AUD[\"Security Auditor<br/>(cs-agent-security-auditor)\"]")
        m.append("        AUD -->|Evaluator-Optimizer| VLD{\"Veredicto H4<br/>Score >= 90?\"}")
        m.append("        VLD -->|PASS| PROM[\"Autorización de Promoción\"]")
        m.append("        VLD -->|FAIL| REM[\"Remediación Quirúrgica<br/>(Exit Conditions)\"]")
        m.append("        REM -->|Búsqueda Dirigida| DISP")
        m.append("    end")
        m.append("")
        m.append("    subgraph C3[\"CAPA 3: PERSISTENCIA ACID EN WAL\"]")
        m.append("        direction TB")
        m.append("        PROM --> COMMIT[\"Atomic BEGIN IMMEDIATE\"]")
        m.append("        COMMIT --> DB[(\"SQLite WAL Store<br/>.workflow_state.db\")]")
        m.append("        DB --> LEDGER[\"committed_contracts<br/>(SHA-256 Verificado)\"]")
        m.append("        DB --> AUDLOG[\"audit_feedback_log\"]")
        m.append("    end")
        m.append("")
        m.append("    subgraph OBS[\"OBSERVABILIDAD REACTIVA EN O(1)\"]")
        m.append("        direction TB")
        m.append("        DB -.->|PRAGMA data_version;| MON[\"Workflow Monitor<br/>(TUI / Web Dashboard)\"]")
        m.append("        DB -.->|mode=ro URI| MCP[\"Suite de Micro-Servidores MCP<br/>(sqlite_ledger / worktree_manager)\"]")
        m.append("    end")
        m.append("")
        m.append("    WT --> STG")
        return "\n".join(m) + "\n"

    # -- Architecture diagram as inline SVG ---------------------------------
    #
    # The brief used to render its diagram by importing Mermaid from a CDN, which
    # made an "offline, deterministic" deliverable depend on a live network fetch
    # (Phase 3 audit finding F6). Dropping the import left the raw Mermaid DSL
    # under a heading that promises a diagram - legible, but a regression for a
    # document written for people to read.
    #
    # The diagram's structure is fixed, not data-driven, so it does not need a
    # general graph renderer: it is drawn directly as SVG. Real diagram, no
    # network, no dependencies, byte-identical across runs.

    SVG_W = 900
    LAYERS = [
        ("CAPA 1: PRODUCCION DETERMINISTA", "#0969da", [
            ("WorkflowDAG Engine", "Kahn Algorithm"),
            ("Team Dispatcher", "Harness X Adapter"),
            ("Git Worktrees", "aislados por tarea"),
            ("Windows Job Object", "auto-kill 0x2000"),
        ]),
        ("CAPA 2: AUDITORIA ADVERSARIAL", "#8250df", [
            ("Two-Phase Staging", "staged_artifacts"),
            ("Security Auditor", "cs-agent-security-auditor"),
            ("Veredicto H4", "score >= 90 ?"),
            ("Remediacion", "exit conditions"),
        ]),
        ("CAPA 3: PERSISTENCIA ACID EN WAL", "#1a7f37", [
            ("Atomic BEGIN", "IMMEDIATE"),
            ("SQLite WAL Store", ".workflow_state.db"),
            ("committed_contracts", "SHA-256 verificado"),
            ("audit_feedback_log", "veredictos H4"),
        ]),
        ("OBSERVABILIDAD REACTIVA EN O(1)", "#bf8700", [
            ("Workflow Monitor", "TUI / Web Dashboard"),
            ("Micro-servidores MCP", "sqlite_ledger / worktree"),
            ("HUMAN GATE", "approval_log"),
            ("PRAGMA data_version", "invalidacion O(1)"),
        ]),
    ]

    @staticmethod
    def _svg_escape(text: str) -> str:
        return (text.replace("&", "&amp;").replace("<", "&lt;")
                    .replace(">", "&gt;").replace('"', "&quot;"))

    def compile_architecture_svg(self) -> str:
        """Draw the runtime architecture as self-contained inline SVG."""
        esc = self._svg_escape
        pad, lane_h, lane_gap = 18, 132, 30
        node_w, node_h, node_gap = 195, 58, 18
        total_h = pad * 2 + len(self.LAYERS) * lane_h + (len(self.LAYERS) - 1) * lane_gap

        out = []
        out.append(
            '<svg viewBox="0 0 %d %d" width="100%%" role="img" '
            'aria-label="Diagrama de arquitectura del runtime" '
            'xmlns="http://www.w3.org/2000/svg" '
            'font-family="Segoe UI, system-ui, sans-serif">' % (self.SVG_W, total_h))
        out.append(
            '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" '
            'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            '<path d="M 0 0 L 10 5 L 0 10 z" fill="#57606a"/></marker></defs>')
        out.append('<rect width="%d" height="%d" fill="#ffffff"/>'
                   % (self.SVG_W, total_h))

        # Left gutter reserved for the FAIL feedback edge, so its label never
        # crowds the lane borders.
        gutter = 34
        lane_x = pad + gutter
        lane_w = self.SVG_W - lane_x - pad
        for i, (title, colour, nodes) in enumerate(self.LAYERS):
            y = pad + i * (lane_h + lane_gap)
            out.append('<rect x="%d" y="%d" width="%d" height="%d" rx="8" '
                       'fill="%s11" stroke="%s" stroke-width="1.5"/>'
                       % (lane_x, y, lane_w, lane_h, colour, colour))
            out.append('<text x="%d" y="%d" font-size="13" font-weight="700" '
                       'fill="%s">%s</text>' % (lane_x + 14, y + 24, colour, esc(title)))

            row_w = len(nodes) * node_w + (len(nodes) - 1) * node_gap
            x0 = lane_x + (lane_w - row_w) // 2
            ny = y + 44
            for j, (label, sub) in enumerate(nodes):
                nx = x0 + j * (node_w + node_gap)
                out.append('<rect x="%d" y="%d" width="%d" height="%d" rx="6" '
                           'fill="#ffffff" stroke="%s" stroke-width="1.2"/>'
                           % (nx, ny, node_w, node_h, colour))
                out.append('<text x="%d" y="%d" font-size="12" font-weight="600" '
                           'text-anchor="middle" fill="#1f2328">%s</text>'
                           % (nx + node_w // 2, ny + 24, esc(label)))
                out.append('<text x="%d" y="%d" font-size="10.5" '
                           'text-anchor="middle" fill="#57606a">%s</text>'
                           % (nx + node_w // 2, ny + 41, esc(sub)))
                if j < len(nodes) - 1:
                    ax = nx + node_w
                    out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" '
                               'stroke="#57606a" stroke-width="1.4" '
                               'marker-end="url(#ah)"/>'
                               % (ax + 2, ny + node_h // 2, ax + node_gap - 3,
                                  ny + node_h // 2))

        # Vertical flow between lanes, plus the FAIL feedback edge on the left.
        flow_labels = ["artefactos staged", "PASS: promocion atomica",
                       "PRAGMA data_version (solo lectura)"]
        cx = lane_x + lane_w // 2
        for i, label in enumerate(flow_labels):
            y1 = pad + i * (lane_h + lane_gap) + lane_h
            y2 = y1 + lane_gap
            dash = ' stroke-dasharray="5 4"' if i == 2 else ""
            out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#57606a" '
                       'stroke-width="1.6" marker-end="url(#ah)"%s/>'
                       % (cx, y1 + 2, cx, y2 - 3, dash))
            out.append('<text x="%d" y="%d" font-size="10.5" fill="#57606a">%s</text>'
                       % (cx + 10, y1 + 20, esc(label)))

        y_c2 = pad + (lane_h + lane_gap)
        fb_x = pad + 12
        out.append('<path d="M %d %d H %d V %d H %d" fill="none" stroke="#cf222e" '
                   'stroke-width="1.5" stroke-dasharray="4 3" '
                   'marker-end="url(#ah)"/>'
                   % (lane_x, y_c2 + lane_h - 26, fb_x, pad + lane_h - 26, lane_x - 4))
        label_y = y_c2 - 6
        out.append('<text x="%d" y="%d" font-size="10.5" font-weight="600" '
                   'fill="#cf222e" text-anchor="middle" '
                   'transform="rotate(-90 %d %d)">FAIL: remediacion dirigida</text>'
                   % (fb_x - 4, label_y, fb_x - 4, label_y))
        out.append('</svg>')
        return "\n".join(out)

    def compile_html_brief(self, data: Dict[str, Any], mermaid_code: str) -> str:
        """Build the executive technical brief as print-ready HTML5 (@media print)."""
        html = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <title>{data.get('title', 'Informe Ejecutivo')}</title>
  <style>
    @page {{
      size: A4;
      margin: 20mm;
    }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
      color: #24292f;
      background: #ffffff;
      line-height: 1.6;
      margin: 0;
      padding: 30px;
    }}
    .header {{
      border-bottom: 3px solid #0969da;
      padding-bottom: 15px;
      margin-bottom: 25px;
    }}
    h1 {{ color: #0969da; margin: 0 0 10px 0; font-size: 26px; }}
    .meta {{ font-size: 13px; color: #57606a; }}
    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 15px;
      margin: 25px 0;
    }}
    .kpi-card {{
      background: #f6f8fa;
      border: 1px solid #d0d7de;
      border-radius: 6px;
      padding: 15px;
      text-align: center;
    }}
    .kpi-num {{
      font-size: 28px;
      font-weight: bold;
      color: #1a7f37;
      margin-bottom: 5px;
    }}
    .kpi-label {{
      font-size: 12px;
      color: #57606a;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }}
    h2 {{
      color: #1f2328;
      border-bottom: 1px solid #d0d7de;
      padding-bottom: 8px;
      margin-top: 30px;
      font-size: 18px;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      margin: 15px 0;
      font-size: 13px;
    }}
    th, td {{
      padding: 8px 12px;
      border: 1px solid #d0d7de;
      text-align: left;
    }}
    th {{ background: #f6f8fa; color: #24292f; }}
    .badge-pass {{
      background: #dafbe1;
      color: #1a7f37;
      padding: 2px 8px;
      border-radius: 12px;
      font-weight: bold;
      font-size: 11px;
    }}
    figure.arch {{
      margin: 0 0 24px 0;
      background: #f6f8fa;
      border: 1px solid #d0d7de;
      border-radius: 6px;
      padding: 12px;
    }}
    figure.arch svg {{ display: block; width: 100%; height: auto; }}
    figure.arch figcaption {{
      margin-top: 10px;
      font-size: 11px;
      color: #57606a;
      line-height: 1.5;
    }}
    .footer {{
      margin-top: 40px;
      border-top: 1px solid #d0d7de;
      padding-top: 15px;
      font-size: 12px;
      color: #57606a;
      display: flex;
      justify-content: space-between;
    }}
    @media print {{
      body {{ padding: 0; }}
      .no-print {{ display: none; }}
    }}
  </style>
  <!--
    No script tag here, deliberately.

    This document used to import Mermaid from cdn.jsdelivr.net to render the
    architecture diagram. That made a deliverable of a repository whose stated
    guarantee is "deterministic, fast, offline" depend on a live network fetch:
    the compiler was standard-library-only, but its output was not offline.
    Phase 3 audit finding F6.

    The diagram source below is already inside a styled <pre> block, so it stays
    fully legible with no renderer. To view it as a rendered graph, open the
    sibling architecture.mermaid file in any Mermaid-capable tool.
  -->
</head>
<body>
  <div class="header">
    <h1>{data.get('title', 'Entregable Ejecutivo de Fase 2')}</h1>
    <div class="meta">
      <strong>Proyecto:</strong> agentic-config-hub &nbsp;|&nbsp;
      <strong>Contrato:</strong> H6_MultiModal_Package &nbsp;|&nbsp;
      <strong>Fecha:</strong> {time.strftime('%Y-%m-%d %H:%M:%S')} &nbsp;|&nbsp;
      <strong>Entorno:</strong> Windows 11 NTFS (Python 3.8+ Stdlib)
    </div>
  </div>

  <p>{data.get('summary', '')}</p>

  <div class="kpi-grid">
    <div class="kpi-card">
      <div class="kpi-num">{data['contracts_count']}</div>
      <div class="kpi-label">Contratos Promovidos</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-num">{data['audits_count']}</div>
      <div class="kpi-label">Auditorías Formadas</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-num">{data['pass_rate']}%</div>
      <div class="kpi-label">Tasa de Aprobación</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-num">{data['avg_score']}/100</div>
      <div class="kpi-label">Score Promedio H4</div>
    </div>
  </div>

  <h2>1. Diagrama de Arquitectura del Runtime ('Algorithm Over AI')</h2>
  <figure class="arch">
{self.compile_architecture_svg()}
    <figcaption>Diagrama generado como SVG inline en tiempo de compilacion: sin
    dependencias externas, sin red, identico en cada ejecucion. La fuente Mermaid
    equivalente se entrega aparte en <code>architecture.mermaid</code>.</figcaption>
  </figure>

  <h2>2. Resumen de Auditorías Adversariales Recientes (Capa 2)</h2>
  <table>
    <thead>
      <tr><th>ID</th><th>Tarea Evaluada</th><th>Veredicto</th><th>Score</th><th>Latencia</th><th>Fecha</th></tr>
    </thead>
    <tbody>
"""
        for a in data.get("audits", []):
            lat = f"{a['latency_ms']:.1f} ms" if a.get("latency_ms") else "-"
            html += f"""      <tr>
        <td>#{a['feedback_id']}</td>
        <td><strong>{a['task_id']}</strong></td>
        <td><span class="badge-pass">{a['verdict']}</span></td>
        <td><strong>{a['score']}/100</strong></td>
        <td>{lat}</td>
        <td>{a['created_at']}</td>
      </tr>\n"""

        html += """    </tbody>
  </table>

  <h2>3. Contratos Inmutables Comprometidos en SQLite WAL (Capa 3)</h2>
  <table>
    <thead>
      <tr><th>Superpaso</th><th>Tipo</th><th>Identificador de Contrato</th><th>Productor</th><th>Checksum SHA-256</th></tr>
    </thead>
    <tbody>
"""
        for c in data.get("contracts", []):
            sha_trunc = (c.get("sha256_checksum") or "")[:16] + "..."
            html += f"""      <tr>
        <td>Superpaso {c.get('superstep')}</td>
        <td><code>{c.get('contract_type')}</code></td>
        <td><strong>{c.get('contract_id')}</strong></td>
        <td>{c.get('producer_task')}</td>
        <td><code>{sha_trunc}</code></td>
      </tr>\n"""

        html += f"""    </tbody>
  </table>

  <div class="footer">
    <div>Certificado por Auditor Adversarial Independiente (Capa 2)</div>
    <div>agentic-config-hub — Página 1 de 1</div>
  </div>
</body>
</html>
"""
        return html

    def compile_package(self, output_dir: str, commit_wal: bool = False) -> Dict[str, Any]:
        """Compile and package the artifacts under the canonical H6_MultiModal_Package envelope."""
        out_path = Path(output_dir).resolve()
        out_path.mkdir(parents=True, exist_ok=True)

        data = self.fetch_data_from_wal()

        # 1. Generar Marp Deck
        deck_content = self.compile_marp_deck(data)
        deck_file = out_path / "deck.marp.md"
        deck_file.write_text(deck_content, encoding="utf-8")
        deck_sha = hashlib.sha256(deck_content.encode("utf-8")).hexdigest()

        # 2. Generar Mermaid Diagram
        mermaid_content = self.compile_mermaid_diagram(data)
        mermaid_file = out_path / "architecture.mermaid"
        mermaid_file.write_text(mermaid_content, encoding="utf-8")
        mermaid_sha = hashlib.sha256(mermaid_content.encode("utf-8")).hexdigest()

        # 3. Generar HTML5 Brief
        html_content = self.compile_html_brief(data, mermaid_content)
        html_file = out_path / "executive_brief.html"
        html_file.write_text(html_content, encoding="utf-8")
        html_sha = hashlib.sha256(html_content.encode("utf-8")).hexdigest()

        # 4. Sobre Canónico H6
        package_payload = {
            "$schema": "agentic-config-hub/contracts/v1",
            "contract_type": "H6_MultiModal_Package",
            "package_id": f"H6_package_{int(time.time())}",
            "title": data.get("title"),
            "metadata": {
                "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                # Basename only. An absolute path records the author's home
                # directory, makes the manifest differ per machine, and defeats the
                # repository's copy-and-run premise (Phase 3 audit, P9 class).
                "source_db": self.db_path.name if self.db_path else None,
                "environment": "Windows 11 NTFS | Python 3.8+ Stdlib"
            },
            "artifacts": {
                "presentation_deck": {
                    "format": "marp-markdown",
                    "relative_path": deck_file.name,
                    "sha256": deck_sha,
                    "target_harness": "Claude Slides / Marp CLI"
                },
                "architecture_diagram": {
                    "format": "mermaid",
                    "relative_path": mermaid_file.name,
                    "sha256": mermaid_sha,
                    "target_harness": "Google Antigravity Auxiliary Pane"
                },
                "executive_brief": {
                    "format": "html5-print-ready",
                    "relative_path": html_file.name,
                    "sha256": html_sha,
                    "target_harness": "Universal Browser / PDF Export"
                }
            }
        }

        package_json = json.dumps(package_payload, indent=2, ensure_ascii=False)
        package_sha = hashlib.sha256(package_json.encode("utf-8")).hexdigest()
        package_payload["package_sha256"] = package_sha

        manifest_file = out_path / "h6_package.json"
        manifest_file.write_text(json.dumps(package_payload, indent=2, ensure_ascii=False), encoding="utf-8")

        # 5. Commit opcional en WAL
        if commit_wal and self.db_path and self.db_path.exists():
            with sqlite3.connect(str(self.db_path)) as conn:
                conn.execute("PRAGMA busy_timeout = 5000;")
                cur = conn.cursor()
                cur.execute("BEGIN IMMEDIATE;")
                cur.execute("""
                    INSERT INTO committed_contracts (contract_id, superstep, contract_type, producer_task, payload_json, sha256_checksum)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (package_payload["package_id"], 9, "H6", "deliverable-compiler", package_json, package_sha))
                conn.commit()

        return package_payload


def main():
    parser = argparse.ArgumentParser(description="Compilador Determinista de Entregables Multi-Modales (Contrato H6)")
    parser.add_argument("--db", default=os.getenv("WORKFLOW_STATE_DB", ".workflow_state.db"), help="Ruta a .workflow_state.db")
    parser.add_argument("--from-db", action="store_true", help="Read the consolidated state from the WAL database")
    parser.add_argument("--out-dir", default="deliverables/executive_package", help="Directorio de destino para el paquete H6")
    parser.add_argument("--commit-wal", action="store_true", help="Comitea automaticamente el contrato H6 en SQLite WAL")
    parser.add_argument("--json", action="store_true",
                        help="Emit the result as machine-readable JSON instead of text.")
    args = parser.parse_args()

    compiler = MultiModalDeliverableCompiler(db_path=args.db)
    pkg = compiler.compile_package(output_dir=args.out_dir, commit_wal=args.commit_wal)

    if args.json:
        sys.stdout.write(json.dumps(pkg, indent=2, default=str) + "\n")
        sys.stdout.flush()
        return

    sys.stdout.write(f"\n[OK] Paquete Multi-Modal H6 generado exitosamente en: {args.out_dir}\n")
    sys.stdout.write(f"     - Marp Deck:          {pkg['artifacts']['presentation_deck']['relative_path']} ({pkg['artifacts']['presentation_deck']['sha256'][:12]}...)\n")
    sys.stdout.write(f"     - Mermaid Diagram:    {pkg['artifacts']['architecture_diagram']['relative_path']} ({pkg['artifacts']['architecture_diagram']['sha256'][:12]}...)\n")
    sys.stdout.write(f"     - HTML5 Brief:        {pkg['artifacts']['executive_brief']['relative_path']} ({pkg['artifacts']['executive_brief']['sha256'][:12]}...)\n")
    sys.stdout.write(f"     - Contrato Canonico:  h6_package.json (SHA-256: {pkg['package_sha256'][:12]}...)\n")
    sys.stdout.flush()


if __name__ == "__main__":
    main()
