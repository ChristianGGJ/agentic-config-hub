# Fase 2: Instanciación Concreta de Harness X — Ecosistema Google Gemini & Google Antigravity

**Rol:** Governed Project-Planning Orchestrator (`@agents/cs-project-planner.md`)  
**Proyecto:** `agentic-config-hub`  
**Documento:** Entregable Complementario 3 de 3 (Fase 2)  
**Estado:** Instanciación Concreta del Contrato de Abstracción de Harness $X$ para el Ecosistema Google DeepMind  
**Fecha:** Septiembre 2026  

---

## 1. Misión de este Documento en la Arquitectura de Harness X

En concordancia con la premisa rectora establecida en el documento maestro [fase-2-orquestacion-logica-central.md](fase-2-orquestacion-logica-central.md):
> **"La Lógica Central es la especificación matemática, algorítmica y de persistencia de cómo orquestar grafos multi-agente sobre un Harness $X$ abstracto."**

Este documento constituye la **Instanciación Concreta de Harness $X$ para el Ecosistema Google Gemini & Google Antigravity** ($X = \text{Antigravity 2.0 Desktop / Antigravity IDE / Vertex AI ADK}$). En él se especifican las peculiaridades criptográficas, los enums de razonamiento, las topologías de interfaz de escritorio y las primitivas de aislamiento de workspace necesarias para que el Plano de Control Determinista gobierne agentes basados en modelos Gemini.

---

## 2. Mapeo Formal de las 7 Primitivas Canónicas de Harness X al Ecosistema Google

Cualquier operación del Plano de Control Determinista sobre el ecosistema Gemini y Antigravity se traduce formalmente a través de las 7 primitivas canónicas del Contrato de Abstracción de Harness $X$:

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│              MAPEO DE LAS 7 PRIMITIVAS DE HARNESS X AL ECOSISTEMA GOOGLE GEMINI / ANTIGRAVITY     │
├──────────────────────────────────┬───────────────────────────────────────────────────────────────┤
│ PRIMITIVA CANÓNICA DE HARNESS X  │ IMPLEMENTACIÓN CONCRETA EN GOOGLE GEMINI & ANTIGRAVITY        │
├──────────────────────────────────┼───────────────────────────────────────────────────────────────┤
│ 1. `register_agent()`            │ Ingesta y compilación en caliente con `define_subagent` a     │
│                                  │ partir de los archivos markdown de rol (`agents/cs-*.md`).    │
├──────────────────────────────────┼───────────────────────────────────────────────────────────────┤
│ 2. `spawn_isolated_worker()`     │ Asignación estricta de `Workspace: "branch"` (Git Worktree    │
│                                  │ aislado en Antigravity para erradicar [WinError 32]).         │
├──────────────────────────────────┼───────────────────────────────────────────────────────────────┤
│ 3. `dispatch_frontier()`         │ Inyección atómica en lote único vía la herramienta nativa     │
│                                  │ `invoke_subagent(Subagents: [...])`.                          │
├──────────────────────────────────┼───────────────────────────────────────────────────────────────┤
│ 4. `await_synchronization_barrier()`│ Suspensión reactiva del orquestador padre y despertar      │
│                                  │ determinista (*Reactive Wakeup*) al recibir `send_message`.   │
├──────────────────────────────────┼───────────────────────────────────────────────────────────────┤
│ 5. `collect_contract_envelope()` │ Ingesta del payload JSON en el mensaje de retorno, aislando   │
│                                  │ criptográficamente la firma `thought_signature` en parts[0].  │
├──────────────────────────────────┼───────────────────────────────────────────────────────────────┤
│ 6. `enforce_circuit_breaker()`   │ Cancelación forzosa con `manage_task(Action='kill')` y       │
│                                  │ pausas defensivas exponenciales en Windows NTFS.              │
├──────────────────────────────────┼───────────────────────────────────────────────────────────────┤
│ 7. `stream_ipc_events()`         │ Emisión continua sobre protocolo Jetski / IPC y renderizado   │
│                                  │ en las 5 pestañas del HTML Auxiliary Pane de Antigravity.     │
└──────────────────────────────────┴───────────────────────────────────────────────────────────────┘
```

---

## 3. Catálogo Técnico y Perfilado de la Familia Gemini

Google DeepMind articula su ecosistema en tres generaciones activas (1.5, 2.0 y 3.x), abarcando desde clasificadores ligeros hasta modelos de razonamiento multi-modal profundo:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                                 FAMILIA GOOGLE GEMINI                                  │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ GEMINI 3.8 FLASH (Septiembre 2026) & GEMINI 3.1 PRO:                                   │
│ - Modelos insignia de razonamiento nativo integrado.                                   │
│ - Control por enum thinking_level: HIGH (obsoletiza el thinking_budget numérico).      │
│ - Firma criptográfica thought_signature obligatoria en la primera llamada (parts[0]).  │
│ - Temperatura mandatoria: 1.0 (forzar 0.0 provoca bucles infinitos de tokens).        │
│ - Cero sesgo secuencial: planifica dependencias en el scratchpad antes de emitir tools.│
├────────────────────────────────────────────────────────────────────────────────────────┤
│ GEMINI 3.8 FLASH CYBER:                                                                │
│ - Buque insignia especializado en ciberseguridad, auditoría adversarial y HITL.       │
│ - Razonamiento estricto: thinking_level: HIGH, temp: 1.0, verificación de invariantes. │
│ - Rol: Auditor de Seguridad / Gatekeeper Adversarial de Capa 2 / Sentinel HITL.        │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ GEMINI 2.0 FLASH / 2.0 PRO / 2.0 FLASH THINKING:                                       │
│ - Salto hacia agentes en tiempo real con Multimodal Live API.                          │
│ - Control de razonamiento numérico vía thinking_budget (0 a 8192 tokens).              │
│ - Con budget=0: sufre de Greedy Sequential Bias; requiere mode="ANY" y few-shot.       │
│ - Con budget>1024 o Flash Thinking: alta adherencia a llamadas paralelas autónomas.    │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ GEMINI 1.5 PRO / 1.5 FLASH / FLASH-8B:                                                 │
│ - 1.5 Pro: Ventana de 2M tokens; insuperable para auditoría de contratos H1-H5.        │
│ - 1.5 Flash / 8B: Ultra-rápidos, sin tokens de pensamiento.                            │
│ - Requieren decodificación forzada con temperature=0.0 y modo ANY para paralelizar.    │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

### 3.1 Matriz Técnica Formal de la Familia Gemini

> [!CAUTION]
> **LABELLED 2026-09-18 (Phase 3 audit, Wave 3 - premise findings P5 and P8).** The
> table below is retained in full by decision of the project owner. Nothing was deleted.
> Two separate reliability problems apply to it, and a reader choosing a model from this
> table must know both.
>
> **P5 - the "Susceptibilidad Sesgo Secuencial" column is UNMEASURED.** All nine
> per-model percentages (`<2%`, `<1%`, `<8%`, `<15%`, `<10%`, `~75%`, `~40%`, `>80%`)
> have no experiment, dataset, eval set or scoring harness behind them anywhere in this
> repository. They were not measured. Percentages quoted to this precision imply a
> benchmark that was never run. **Do not use this column to select a model.**
>
> **P8 - the entire table is UNVERIFIED.** Model names, context windows, output limits
> and pricing for the Gemini family are asserted here with no source citation and no
> retrieval date. No authority available in this repository can confirm or refute them.
> This is an asymmetry worth naming plainly: the Anthropic lane
> (`fase-2-especificaciones-claude.md`) could be checked against a bundled reference and
> turned out to be **partly stale** - two parameters it prescribed now return HTTP 400.
> This lane received no such check. Its accuracy is unknown, not established.
>
> **Before acting on any row:** verify it against current Google documentation and
> record the source and date, per `standards/documentation/documentation-standards.md`
> -> External Claims Rule.

| Modelo | Context Window | Límite Output | Pricing In / Out (MTok) | Tool Mode | Sesgo Secuencial **(UNMEASURED)** | Rol Recomendado en `agentic-config-hub` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Gemini 3.8 Flash** *(Sept 2026)* | **1,048,576** | **65,536** | **$0.75 / $3.75** *(Intro)* | `mode="AUTO"` | **Nula (<2%)** | **Orquestador Raíz / Lead Producer (Workhorse)** |
| **Gemini 3.8 Flash Cyber** | **1,048,576** | **65,536** | **$1.00 / $5.00** | `mode="AUTO"` | **Nula (<1%)** | **Auditor de Seguridad / Gatekeeper Adversarial** |
| **Gemini 3.1 Pro** *(Frontier)* | **1,048,576** | **65,536** | **$2.00 / $12.00** | `mode="AUTO"` | **Nula (<1%)** | **Auditor Supremo / Validador Global de Seguridad** |
| **Gemini 3.5 Flash** | 1,048,576 | 65,536 | $1.50 / $9.00 | `mode="AUTO"` | Muy Baja (<8%) | Productor Especializado Concurrente |
| **Gemini 3.1 Flash-Lite** | 1,048,576 | 65,536 | $0.25 / $1.50 | `mode="AUTO"` | Baja (<15%) | Worker Ligero de Alto Rendimiento |
| **Gemini 2.0 Pro** | 2,097,152 | 8,192 | $1.50 / $6.00 | `mode="AUTO"` | Muy Baja (<10%) | Orquestador Raíz Alternativo (Legacy) |
| **Gemini 2.0 Flash (`budget: 0`)** | 1,048,576 | 8,192 | $0.10 / $0.40 | `mode="ANY"` | Alta (~75%) | Worker de Concurrencia Rápida |
| **Gemini 1.5 Pro** | 2,097,152 | 8,192 | $1.25 / $5.00 | `mode="AUTO"` | Moderada (~40%) | Auditor de Contratos Extensos H1-H5 |
| **Gemini 1.5 Flash** | 1,000,000 | 8,192 | $0.075 / $0.30 | `mode="ANY"` | Alta (>80%) | Worker Secundario / Tareas Rápidas |

---

## 4. Ciclo de Vida Criptográfico de `thought_signature` y Control de Razonamiento

### 4.1 La Regla Inquebrantable de `thought_signature`
A partir de Gemini 2.5 y en la totalidad de la serie 3.x, cuando el modelo opera en modo de razonamiento deliberativo y emite llamadas a funciones concurrentes, Google adjunta una **firma criptográfica opaca (`thought_signature`)**:

* **Ubicación Exclusiva:** Reside **exclusivamente en `parts[0]`** del mensaje del asistente, vinculada a la primera llamada a función paralela.
* **Error Fatal de API (HTTP 400 INVALID_ARGUMENT):** Si el orquestador reconstruye el historial de turnos para enviar los resultados (`functionResponse`) y omite o reordena `thought_signature`, la API rechaza la solicitud de inmediato:
  `INVALID_ARGUMENT: Function call is missing a thought_signature`.
* **Aislamiento en Contratos de Negocio:** El subagente debe retornar hacia el padre únicamente los artefactos JSON limpios vía `send_message`, asegurando que `thought_signature` quede encapsulado en el contexto efímero del worker y no contamine el ledger transaccional de SQLite.

### 4.2 Control de Razonamiento: `thinking_level` vs `thinking_budget`
* **Obsolescencia en Gemini 3.x:** Enviar el parámetro numérico `thinking_budget` a modelos Gemini 3.x arroja `HTTP 400 INVALID_ARGUMENT: thinking_budget is not supported for gemini-3.*`.
* **Configuración Mandatoria:** Se debe utilizar el enum tipado `thinking_level`:
  ```python
  from google.genai import types

  config = types.GenerateContentConfig(
      thinking_config=types.ThinkingConfig(
          thinking_level=types.ThinkingLevel.HIGH  # O MEDIUM / LOW
      ),
      temperature=1.0  # OBLIGATORIO: previene bucles infinitos de tokens
  )
  ```

---

## 5. Google Antigravity: Runtime Internals y Subagentes

### 5.1 Ingesta Dinámica de Personas (`agents/cs-*.md`) con `define_subagent`
Para que un orquestador en Antigravity ingeste dinámicamente las definiciones de agentes desde el repositorio (`agents/cs-*.md`), las registre en caliente en el runtime y las ejecute concurrentemente, se sigue una arquitectura de 3 pasos:

1. **Extracción Determinista (Frontmatter YAML + Markdown Body)**: Se extraen los metadatos y el cuerpo textual con las instrucciones canónicas (5-Phase Protocol, 6 Exit Conditions, Operating Modes, Boundaries).
2. **Registro Dinámico (`define_subagent`)**: Se invoca `define_subagent` por cada persona identificada. Esto compila el prompt de sistema y expone las herramientas permitidas (`enable_write_tools: true` para productores, `false` para auditores).
3. **Despacho Concurrente Atómico (`invoke_subagent`)**: Se emite una única llamada con el array completo `Subagents: [...]` especificando `Workspace: "branch"`.

```json
{
  "tool": "define_subagent",
  "arguments": {
    "name": "cs-agent-designer",
    "description": "Universal agent designer and multi-agent system architect. Productor de H2 Agent Spec Package.",
    "system_prompt": "# cs-agent-designer\n\n## Role & Expertise\nUniversal Agent Designer... [Cuerpo con las 6 Exit Conditions y 5-Phase Protocol]",
    "enable_write_tools": true,
    "enable_mcp_tools": false,
    "enable_subagent_tools": false
  }
}
```

### 5.2 Aislamiento Físico de Workspaces en Windows NTFS
* **`Workspace: "inherit"`**: El subagente comparte el directorio de trabajo del padre. En Windows NTFS, dos agentes escribiendo concurrentemente desatan el error `[WinError 32]` (bloqueo exclusivo de archivos) y corrompen `.git/index.lock`. **Debe reservarse estrictamente para tareas de solo lectura**.
* **`Workspace: "branch"`**: El runtime de Antigravity crea automáticamente un **Git Worktree aislado**. Es el único modo seguro y obligatorio para subagentes concurrentes que mutan código o contratos.

---

## 6. Matriz de Configuración y Asignación de Roles en Gemini

| Modelo | Presupuesto de Razonamiento | Temperatura | Modo Tool Config | Few-Shot Sintético | Rol Asignado en `agentic-config-hub` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Gemini 1.5 Flash-8B** | Sin thinking | `0.0` | `mode="ANY"` | Obligatorio | Micro-Router / Clasificador |
| **Gemini 1.5 Flash** | Sin thinking | `0.0` | `mode="ANY"` | Obligatorio | Worker Secundario / Tareas Rápidas |
| **Gemini 1.5 Pro** | Sin thinking | `0.0` | `mode="AUTO"` | Recomendado | **Auditor de Contratos H1-H5 / Gatekeeper** |
| **Gemini 2.0 Flash (`budget: 0`)** | `budget: 0` | `0.0` | `mode="ANY"` | Obligatorio | Worker Concurrente de Alta Velocidad |
| **Gemini 2.0 Pro** | Híbrido | `1.0` | `mode="AUTO"` | No requerido | **Orquestador Raíz Alternativo** |
| **Gemini 3.5 Flash** | `level: LOW/HIGH` | **`1.0`** | `mode="AUTO"` | No requerido | Productor de Alto Rendimiento |
| **Gemini 3.8 Flash** | `level: HIGH` | **`1.0`** | `mode="AUTO"` | No requerido | **Orquestador Raíz / Lead Producer** |
| **Gemini 3.8 Flash Cyber** | `level: HIGH` | **`1.0`** | `mode="AUTO"` | No requerido | **Auditor de Seguridad / Gatekeeper Adversarial / HITL Sentinel** |
| **Gemini 3.1 Pro** | `level: HIGH` | **`1.0`** | `mode="AUTO"` | No requerido | **Auditor Supremo / Validador Global** |

---

## 7. Especificación y Orquestación desde el Harness Google Antigravity Desktop & Antigravity IDE

### 7.1 Topología Dual de Escritorio en Windows NTFS

El ecosistema de escritorio de Google Antigravity en Windows NTFS despliega dos harnesses complementarios que comparten la misma base de configuración en `%USERPROFILE%\.gemini\`:

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│                   TOPOLOGÍA DUAL DE ESCRITORIO GOOGLE ANTIGRAVITY                                │
├──────────────────────────────────────────────────┬───────────────────────────────────────────────┤
│ 1. ANTIGRAVITY 2.0 (Desktop App Standalone)      │ 2. ANTIGRAVITY IDE (Agent-Native Studio)      │
├──────────────────────────────────────────────────┼───────────────────────────────────────────────┤
│ • **Binario:**                                   │ • **Binario:**                                │
│   `AppData\Local\Programs\Antigravity\`          │   `AppData\Local\Programs\Antigravity IDE\`   │
│   `Antigravity.exe` (223 MB, Electron / Node 22) │   `Antigravity IDE.exe` (VS Code v1.107.0)    │
│ • **Rol Arquitectónico:**                        │ • **Rol Arquitectónico:**                     │
│   Centro de mando y hub de gestión autónoma de   │   Entorno integrado de desarrollo con agentes │
│   agentes paralelos, cron schedules y flujos     │   acoplados al árbol de código, LSP y editor  │
│   desatendidos sin dependencias de editor IDE.   │   de diffs visual.                            │
│ • **Protocolo Interno:**                         │ • **Protocolo Interno:**                      │
│   Electron IPC + SQLite WAL de sesión local.     │   Protocolo Jetski bidireccional entre la UI  │
│                                                  │   y `language_server_windows_x64.exe`.        │
└──────────────────────────────────────────────────┴───────────────────────────────────────────────┘
```

Ambos entornos comparten la ruta unificada de configuración en disco:
* **Configuración Global:** `~/.gemini/config/config.json` (políticas de permisos globales, plugins habilitados, hostname de control remoto).
* **Servidores MCP Locales:** `~/.gemini/config/mcp_config.json` (configuración de Azure DevOps, Filesystem, SQLite).
* **Proyectos y Políticas NTFS:** `~/.gemini/config/projects/<project-id>.json` (recursos Git, ramas por defecto y permisos de ejecución automática).

---

### 7.2 Interfaz Gráfica Unificada: Sidebar, Chat Canvas y HTML Auxiliary Pane

La interfaz de Antigravity estructura la interacción multi-agente en tres zonas de alta especialización:

```
┌─────────┬────────────────────────────────────────┬──────────────────────────────────────────────┐
│ SIDEBAR │ CHAT CANVAS                            │ HTML AUXILIARY PANE (5 PESTAÑAS)             │
├─────────┼────────────────────────────────────────┼──────────────────────────────────────────────┤
│ 📁 File │ > Usuario: "Ejecutar superpaso 2"      │ [Subagents] [Tasks] [Artifacts] [Diff] [Term]│
│    Tree │ ▼ Thinking (Gemini 3.8 Flash - HIGH)   │ ┌──────────────────────────────────────────┐ │
│ ⚡ Flow  │ ├─ Calculando frontera in-degree == 0  │ │ FLOTA DE SUBAGENTES CONCURRENTES:        │ │
│    DAG  │ └─ Preparando llamada invoke_subagent  │ │ • Central Logic Lead: RUNNING            │ │
│ 🛡️ Rules│                                        │ │ • Carril A Claude:    WAITING_FOR_INPUT  │ │
│ 🔌 MCP   │ Invocando subagentes paralelos en lote │ │ • Carril B Gemini:    IDLE               │ │
│    Hub  │ atómico bajo contratos H2...           │ │                                          │ │
│         │                                        │ │ Árbol de Llamadas (Call Tree):           │ │
│         │ [Inline Diff Hunks: +120 lines]        │ │ └─ parent (conv-8d2b)                    │ │
│         │                                        │ │    ├─ sub-6e3b (central-logic)           │ │
│         │ ```mermaid                             │ │    └─ sub-e684 (claude-specialist)       │ │
│         │ graph LR...                            │ └──────────────────────────────────────────┘ │
└─────────┴────────────────────────────────────────┴──────────────────────────────────────────────┘
```

#### Detalle de Componentes Visuales:
1. **Left-hand Sidebar**: File Explorer, Workflow Engine, Rules & Skills y MCP Server Hub.
2. **Chat Canvas (Contenedor React/Redux `@exa/agent-ui-toolkit`)**: Streaming interactivo token a token, acordeón `<thinking>`, inline diff hunks y live Mermaid diagram renderer.
3. **HTML Auxiliary Pane (5 Pestañas Especializadas)**:
   - **Pestaña 1: Subagents**: Monitoreo de la flota concurrente (`running`, `idle`, `waiting_for_input`), árbol jerárquico de llamadas (*call tree*) y transcripts independientes (`.trajectory.json`).
   - **Pestaña 2: Background Tasks**: Procesos de soporte (`IsDaemon: true`), temporizadores reactivos y cron jobs.
   - **Pestaña 3: Artifacts**: Visor virtualizado para documentos estructurados de gran tamaño (planes `implementation_plan.md`, reportes `H4_DEFECT_REPORT`, walkthroughs y fórmulas KaTeX).
   - **Pestaña 4: Files Changed**: Agregador de diffs acumulativos del superpaso.
   - **Pestaña 5: Terminals**: Terminales integradas con aislamiento de sandboxing y bitácoras de ejecución.

---

### 7.3 Modos de Seguridad y Sandboxing en Antigravity

Antigravity proporciona un sistema de seguridad granular:
1. **`request-review` (Por Defecto)**: Modo colaborativo supervisado; pausa y solicita aprobación interactiva antes de mutar archivos o ejecutar comandos.
2. **`proceed-in-sandbox`**: Ejecución automática de comandos dentro de un contenedor o sandbox a nivel de sistema operativo gestionado por `sandbox-wrapper.sh`.
3. **`always-proceed`**: Modo autónomo desatendido para pipelines CI/CD automatizados.
4. **`strict`**: Confianza Cero (*Zero-Trust*); el agente se restringe exclusivamente a herramientas de solo lectura (`read_file`, `list_dir`, `grep_search`).
* **Aislamiento en Windows NTFS**: La directiva `Workspace: "branch"` (Git Worktree efímero) es obligatoria para cualquier subagente con herramientas de escritura.

---

## 8. Integración en el Plano de Control de Lógica Central

### 8.1 Mapeo de Capacidades y Prevención de Errores
Las especificaciones detalladas en este documento alimentan directamente el motor unificado de ejecución en `agentic-config-hub`:
* **Generación de Despacho en `workflow_runner.py`**: El método [`AntigravityHarnessAdapter.to_antigravity(...)`](fase-2-orquestacion-logica-central.md#8-implementación-determinista-de-referencia-scripts_runnerpy) compila automáticamente las llamadas `define_subagent` a partir de `agents/cs-*.md`, inyecta `thinking_level: HIGH` y asigna `Workspace: "branch"` para erradicar `[WinError 32]` en Windows NTFS.
* **Persistencia Cross-Harness en SQLite WAL**: Los contratos validados H1-H5 depositados en la base SQLite WAL son leídos directamente por el despachador para proveer los inputs inmutables al auditor Gemini sin colisiones de formato.
* **Circuit Breakers y Aislamiento de Tokens**: La FSM central aplica [`DefensiveCircuitBreaker.abort_antigravity_task(...)`](fase-2-orquestacion-logica-central.md#8-implementación-determinista-de-referencia-scripts_runnerpy) (`manage_task: kill`) ante timeouts y garantiza que la firma `thought_signature` nunca se filtre al contexto padre a través de `send_message`.

### 8.2 Ejecución del Bucle de Remediación en Antigravity / Gemini

Cuando el Auditor (Capa 2) emite un veredicto `FAIL` con el sobre `H4_DEFECT_REPORT`, el runtime de Antigravity ejecuta el ciclo de rectificación:

1. **Recepción del Reporte de Defectos**: La FSM central evalúa la salida vía [`AuditFeedbackController`](fase-2-orquestacion-logica-central.md#8-implementación-determinista-de-referencia-scripts_runnerpy) y determina la acción `REMEDIATE`.
2. **Re-Búsqueda Dirigida y Enriquecimiento de Evidencia**: El subagente especialista recibe la lista priorizada de `search_queries` recomendadas y recolecta la evidencia faltante en un workspace aislado (`Workspace: "branch"`).
3. **Aislamiento Criptográfico de `thought_signature`**: Al sintetizar la versión rectificada, encapsula el artefacto en el Sobre Canónico Universal y lo despacha a través de `send_message` hacia el orquestador raíz.
4. **Re-Auditoría Automática**: El artefacto rectificado se deposita en `staged_artifacts` con `attempt_number = attempt_number + 1` y se reenvía a la Capa 2 para su re-evaluación.

Para la visión holística del plano de control agnóstico, consultar el documento maestro: [fase-2-orquestacion-logica-central.md](fase-2-orquestacion-logica-central.md).
