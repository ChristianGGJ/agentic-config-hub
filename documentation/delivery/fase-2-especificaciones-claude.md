# Fase 2: Instanciación Concreta de Harness X — Ecosistema Anthropic Claude (Claude Code CLI & Claude for Desktop)

**Rol:** Governed Project-Planning Orchestrator (`@agents/cs-project-planner.md`)  
**Proyecto:** `agentic-config-hub`  
**Documento:** Entregable Complementario 2 de 3 (Fase 2)  
**Estado:** Instanciación Concreta del Contrato de Abstracción de Harness $X$ para el Ecosistema Anthropic  
**Fecha:** Septiembre 2026  

---

## 1. Misión de este Documento en la Arquitectura de Harness X

En concordancia con la premisa rectora establecida en el documento maestro [fase-2-orquestacion-logica-central.md](fase-2-orquestacion-logica-central.md):
> **"La Lógica Central es la especificación matemática, algorítmica y de persistencia de cómo orquestar grafos multi-agente sobre un Harness $X$ abstracto."**

Este documento constituye la **Instanciación Concreta de Harness $X$ para el Ecosistema Anthropic Claude** ($X = \text{Claude Code CLI / Claude for Desktop}$). Aquí se resuelven de forma exhaustiva las peculiaridades de sintaxis, APIs, flags de terminal, configuración de modelos y salvaguardas de sistema operativo requeridas para que el Plano de Control Determinista gobierne agentes basados en modelos Claude.

---

## 2. Mapeo Formal de las 7 Primitivas Canónicas de Harness X al Ecosistema Anthropic

Cualquier operación del Plano de Control Determinista sobre el ecosistema Claude se traduce formalmente a través de las 7 primitivas canónicas del Contrato de Abstracción de Harness $X$:

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│              MAPEO DE LAS 7 PRIMITIVAS DE HARNESS X AL ECOSISTEMA ANTHROPIC CLAUDE               │
├──────────────────────────────────┬───────────────────────────────────────────────────────────────┤
│ PRIMITIVA CANÓNICA DE HARNESS X  │ IMPLEMENTACIÓN EN CLAUDE CODE CLI Y CLAUDE DESKTOP 2.X.X      │
├──────────────────────────────────┼───────────────────────────────────────────────────────────────┤
│ 1. `register_agent()`            │ Manifiestos en `.claude/agents/*.md` o `--agent <name>` en    │
│                                  │ CLI; selector de roles y catálogo en Pestaña Code de Desktop. │
├──────────────────────────────────┼───────────────────────────────────────────────────────────────┤
│ 2. `spawn_isolated_worker()`     │ Git Worktrees en `.claude/worktrees/<id>` vía CLI, o toggle   │
│                                  │ nativo de "Worktree" en la Pestaña Code de Desktop 2.X.X.    │
├──────────────────────────────────┼───────────────────────────────────────────────────────────────┤
│ 3. `dispatch_frontier()`         │ Invocación headless desatendida (`claude --agent ...`) en CLI,│
│                                  │ o despacho concurrente de Subagentes en Pestaña Code.         │
├──────────────────────────────────┼───────────────────────────────────────────────────────────────┤
│ 4. `await_synchronization_barrier()`│ Barrera `wait ${pids}` en Bash/Python, o monitoreo en      │
│                                  │ Tasks Pane y Agent Map en la Pestaña Code de Desktop 2.X.X.   │
├──────────────────────────────────┼───────────────────────────────────────────────────────────────┤
│ 5. `collect_contract_envelope()` │ Extracción de `<task_dir>/result.json` y salida de subagentes │
│                                  │ validada bajo el Canonical Contract Envelope JSON.            │
├──────────────────────────────────┼───────────────────────────────────────────────────────────────┤
│ 6. `enforce_circuit_breaker()`   │ Windows Job Objects / `taskkill /F /T`, desbloqueo de Git     │
│                                  │ (`git worktree unlock`) y control de aborto en Tasks Pane.   │
├──────────────────────────────────┼───────────────────────────────────────────────────────────────┤
│ 7. `stream_ipc_events()`         │ Transmisión continua NDJSON, visor visual de diffs, Tasks Pane│
│                                  │ y renderizado de contratos H1-H5 en Sandbox de Artifacts.     │
└──────────────────────────────────┴───────────────────────────────────────────────────────────────┘
```

---

## 3. Catálogo Técnico y Perfilado de la Familia Claude

A fecha de septiembre de 2026, la infraestructura de modelos de Anthropic articula su catálogo entre modelos de producción de vanguardia con razonamiento adaptativo/extendido y modelos consolidados de mantenimiento:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                                FAMILIA ANTHROPIC CLAUDE                                │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ CLAUDE OPUS 5 (`claude-opus-5`) [PRODUCCIÓN / FRONTERA CRÍTICA]:                       │
│ - Lanzamiento: Julio 2026. Buque insignia para razonamiento complejo y auditoría.     │
│ - Ventana: 1,000,000 tokens (1M) | Salida: 128,000 tokens.                             │
│ - Adaptive Thinking nativo por defecto. Pricing: $5.00 / $25.00 MTok (Fast: $10/$50). │
│ - Rol: Supervisor Meta-DAG, Auditor Maestro Nivel 2, Arquitectura Crítica.             │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ CLAUDE SONNET 5 (`claude-sonnet-5`) [PRODUCCIÓN / WORKHORSE PRINCIPAL]:                │
│ - Lanzamiento: Junio 2026. Estándar de la industria para ingeniería y desarrollo.      │
│ - Ventana: 1,000,000 tokens (1M) | Salida: 128,000 tokens.                             │
│ - Adaptive & Explicit Thinking. Pricing: $2.00 / $10.00 MTok. Prompt Caching (-90%).   │
│ - Rol: Despachador Determinista, Ejecutor Principal de Código y Contratos Tipados.    │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ CLAUDE HAIKU 4.5 (`claude-haiku-4-5-20251001` / `claude-haiku-4-5`) [ALTA ESCALA]:     │
│ - Lanzamiento: Octubre 2025. Ultra-baja latencia para pipelines masivos.               │
│ - Ventana: 200k tokens | Salida: 64,000 tokens. Pricing: $1.00 / $5.00 MTok.           │
│ - Extended Thinking manual configurable (paridad con Sonnet generación previa).       │
│ - Rol: Tareas Concurrentes de Alta Velocidad, Extracción y Parsing de Schemas H1-H3.   │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ MODELOS DE FRONTERA ESPECIALIZADOS (CLAUDE FABLE 5.1 & MYTHOS 5.1):                    │
│ - Claude Fable 5.1 (`claude-fable-5-1`): GA Sep 2026, 1M ctx, 128k out, $10/$50 MTok.  │
│ - Claude Mythos 5.1: Modelo restringido bajo programa de seguridad crítica.            │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ LÍNEA HISTÓRICA / MANTENIMIENTO:                                                       │
│ - Claude 3.7 Sonnet (`claude-3-7-sonnet-20250219`): Hybrid Reasoning (200k/64k, $3/$15).│
│ - Claude 3.5 Sonnet v2 (`claude-3-5-sonnet-20241022`): Sin thinking nativo (200k/8k).   │
│ - Claude 3.5 Haiku (`claude-3-5-haiku-20241022`): Sin thinking (HTTP 400 si se envía). │
│ - Claude 3 Opus: Deprecado formalmente a principios de 2026.                          │
│ - Claude 3.5 Opus: Formalmente cancelado a favor del desarrollo de la arquitectura 3.7/5.│
└────────────────────────────────────────────────────────────────────────────────────────┘
```

### 3.1 Matriz Técnica Formal de la Familia Claude

| Modelo | Model ID Exacto (API) | Estado de Ciclo de Vida | Ventana Contexto | Salida Máxima | Pricing Entrada / Salida (MTok) | Pricing Cache Read / Write | Soporte Extended Thinking | Rol Recomendado en `agentic-config-hub` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Claude Opus 5** | `claude-opus-5` | General Availability (Jul 2026) | **1,000,000** | **128,000** | $5.00 / $25.00 *(Fast: $10/$50)* | $0.50 / $6.25 | **Adaptive Thinking** (Nativo) | Supervisor Meta-DAG, Auditor Maestro Nivel 2 |
| **Claude Sonnet 5** | `claude-sonnet-5` | General Availability (Jun 2026) | **1,000,000** | **128,000** | $2.00 / $10.00 | $0.20 / $2.50 | **Adaptive & Explicit Thinking** | **Despachador Determinista, Ejecutor Principal** |
| **Claude Haiku 4.5** | `claude-haiku-4-5` | General Availability (Oct 2025) | 200,000 | 64,000 | $1.00 / $5.00 | $0.10 / $1.25 | **Extended Thinking** (Configurable) | Tareas Concurrentes de Alta Velocidad, Linters |
| **Claude Fable 5.1** | `claude-fable-5-1` | Frontier GA (Sep 2026) | 1,000,000 | 128,000 | $10.00 / $50.00 | $1.00 / $12.50 | **Deep Adaptive Thinking** | Investigación Profunda, Síntesis Multidisciplinar |
| **Claude 3.7 Sonnet** | `claude-3-7-sonnet-20250219` | Activo / Legacy Estable | 200,000 | 64,000 *(128k c/ beta)* | $3.00 / $15.00 | $0.30 / $3.75 | **Hybrid Reasoning** (`budget` 1k-64k) | Compatibilidad hacia atrás en Carril A |
| **Claude 3.5 Sonnet v2** | `claude-3-5-sonnet-20241022` | Activo / En Mantenimiento | 200,000 | 8,192 | $3.00 / $15.00 | $0.30 / $3.75 | **No Soportado** | Inferencia directa sin razonamiento |
| **Claude 3.5 Haiku** | `claude-3-5-haiku-20241022` | Activo / En Mantenimiento | 200,000 | 8,192 | $0.80 / $4.00 | $0.08 / $1.00 | **No Soportado** (Error HTTP 400) | Tareas ultraligeras con Few-Shot multipart |
| **Claude 3 Opus** | `claude-3-opus-20240229` | Deprecado (Ene 2026) | 200,000 | 4,096 | $15.00 / $75.00 | $1.50 / $18.75 | **No Soportado** | Fuera de uso operativo |

---

## 4. Extended Thinking y Llamadas a Herramientas en Claude

### 4.1 La Incompatibilidad de `tool_choice: "any"` con Extended Thinking
Uno de los descubrimientos más críticos al interactuar con Claude 3.7 Sonnet y modelos posteriores es el error HTTP `400 Bad Request`:
```json
{
  "type": "error",
  "error": {
    "type": "invalid_request_error",
    "message": "Thinking may not be enabled when tool_choice forces tool use"
  }
}
```

> [!WARNING]
> **CORRECTION APPLIED 2026-09-18 (Phase 3 audit, Wave 2 - premise findings P2 and P3).**
> The original text of this subsection described Claude 3.7-era behaviour and prescribed
> two parameters that **now return HTTP 400 on every current model**. The corrected
> content follows. Source: bundled `claude-api` reference, consulted 2026-09-18.
> Superseded text is preserved at the end of this subsection for the record.

#### Causa Arquitectonica (corrected):
* Forcing a tool (`tool_choice: {"type": "any"}` or `{"type": "tool", "name": "..."}`)
  makes Anthropic's constrained decoding layer require that the first generated token
  opens a `tool_use` block.
* On **Claude Fable 5.1 and Claude Mythos 5.1**, forced tool use is rejected outright:
  `tool_choice` of type `any` or `tool` returns a 400 as a model property, on
  `count_tokens` and Batches as well. This is broader than a thinking interaction.
* Thinking is on by default on current models and cannot be budgeted (see below), so the
  old "thinking emits a natural-language block first" framing no longer describes the
  constraint accurately.

#### Patron de Solucion de Nivel de Produccion (corrected):
1. Use **`tool_choice: {"type": "auto"}`** plus an explicit instruction naming the tool.
   Where the forced call only existed to obtain valid JSON, prefer `strict: true` on the
   tool definition, or structured outputs via `output_config.format`.
2. **Do not send `temperature`.** `temperature`, `top_p` and `top_k` are **removed** on
   Fable 5/5.1, Opus 5, Opus 4.8/4.7 and Sonnet 5; sending any of them returns a 400.
   The former instruction to pin `temperature: 1.0` is obsolete and is now itself an
   error.
3. **Do not send `budget_tokens`.** `thinking: {"type": "enabled", "budget_tokens": N}`
   returns a 400 on the models above. Use `thinking: {"type": "adaptive"}` (or omit
   `thinking` entirely on Opus 5, Fable 5/5.1 and Mythos 5/5.1, where it is on by
   default) and control depth with **`output_config: {"effort": "low"|"medium"|"high"|
   "xhigh"|"max"}`**. Default is `high`; `xhigh` suits most coding and agentic work.
   `budget_tokens` remains functional only on Opus 4.6 / Sonnet 4.6 as a transitional
   escape hatch, and on pre-4.6 models such as Claude 3.7 Sonnet (see section 6).
4. Inject the canonical `<tool_calling_mandate>` block, **as corrected in 4.2 below** -
   the original wording is dated prompting and is incompatible with the HUMAN GATE.

<details>
<summary>Superseded text (pre-2026-09-18), retained for the record</summary>

```
* Sin embargo, con Extended Thinking habilitado (thinking: {"type": "enabled",
  "budget_tokens": N}), el modelo esta obligado a emitir primero un bloque de
  pensamiento (type: "thinking") en lenguaje natural.

Patron de Solucion:
1. Configurar obligatoriamente tool_choice: {"type": "auto"}.
2. Fijar temperature: 1.0 (la API de Anthropic prohibe cualquier otro valor cuando
   thinking esta activo).
3. Inyectar en el System Prompt el bloque XML canonico <tool_calling_mandate>.
```

</details>

---

### 4.2 Plantilla de System Prompt XML Canónica para Claude

```xml
<system_policy>
  <identity>
    Eres el despachador determinista de tareas de agentic-config-hub. Tu objetivo es descomponer la meta, calcular dependencias y emitir llamadas concurrentes inmediatas a subagentes.
  </identity>

  <tool_calling_mandate>
    <!-- CORRECTED 2026-09-18 (Phase 3 audit, Wave 2). The original wording is
         preserved below this code block. It was dated prompting: it forbade all
         visible prose, which makes a Phase 3 HUMAN GATE dialogue impossible, and it
         named internal thinking tags, which the current guidance warns increases tag
         leakage rather than suppressing it. -->
    TOOL CALLING AND CONCURRENCY:
    1. Prefer tool calls over narration. A brief sentence before a tool call is
       allowed; long preambles and restatements of the task are not.
    2. Do not include internal or system XML tags in your response.
    3. If no tool can express what was asked, say so plainly instead of guessing.
    4. ATOMICITY: if tasks A and B both have their dependencies resolved, emit both
       tool_use blocks simultaneously in your FIRST turn.
    5. HUMAN GATE EXCEPTION: at a step with requires_approval true, prose directed at
       the human reviewer is REQUIRED, not forbidden. Present the manifest and wait.
       Never emit a tool call that performs the gated work before approval.
  </tool_calling_mandate>

  <contract_validation_rules>
    Cada llamada a invoke_subagent debe satisfacer estrictamente los contratos tipados:
    - Entradas: H1 (Component Inventory) validado.
    - Salidas exigidas: H2 (declarando las 6 exit conditions) y H3 (eval >= 0.85).
  </contract_validation_rules>
</system_policy>
```

<details>
<summary>Superseded <tool_calling_mandate> (pre-2026-09-18), retained for the record</summary>

```
ESTRICTA POLITICA ANTI-CHARLA Y CONCURRENCIA:
1. Tu salida visible debe consistir EXCLUSIVAMENTE en bloques tool_use.
2. Todo analisis, justificacion y deduccion matematica DEBE realizarse dentro de tu
   bloque de pensamiento interno (thinking).
3. Queda TERMINANTEMENTE PROHIBIDO emitir texto conversacional, introducciones o
   conclusiones fuera del bloque tool_use.
4. ATOMICIDAD: Si las tareas A y B tienen sus dependencias resueltas, emite ambos
   bloques tool_use en tu PRIMER turno de forma simultanea.
```

Two defects, both recorded in the Phase 3 audit:

- Rule 1 forbids all visible prose. A Phase 3 HUMAN GATE requires the agent to present
  a manifest to a person and wait for a decision. An agent that may only emit tool calls
  cannot hold that exchange (audit finding F5).
- Rule 2 names internal thinking tags. Current guidance is the opposite: do not name
  them, because instructions referring to thinking tags make tag leakage into visible
  output more likely, not less.

Rule 4 (atomicity) was sound and is carried forward unchanged.

</details>

---

### 4.3 Regla Crítica de Few-Shot para Claude 3.5 Haiku

En Claude 3.5 Haiku, los ejemplos few-shot incluidos en el System Prompt son frecuentemente ignorados debido a la atenuación de atención. **El ejemplo debe estructurarse como un turno sintético previo dentro del arreglo `messages` de la API:**

```json
{
  "model": "claude-3-5-haiku-20241022",
  "temperature": 0.0,
  "tool_choice": {
    "type": "any",
    "disable_parallel_tool_use": false
  },
  "messages": [
    {
      "role": "user",
      "content": "Ejecuta tareas pendientes con dependencias resueltas para team-development."
    },
    {
      "role": "assistant",
      "content": [
        {
          "type": "tool_use",
          "id": "call_design_01",
          "name": "invoke_subagent",
          "input": {
            "agent": "cs-agent-designer",
            "task_id": "design-agents",
            "inputs": ["H1"],
            "outputs": ["H2"]
          }
        },
        {
          "type": "tool_use",
          "id": "call_prompt_02",
          "name": "invoke_subagent",
          "input": {
            "agent": "cs-prompt-engineer",
            "task_id": "engineer-prompts",
            "inputs": ["H1"],
            "outputs": ["H3"]
          }
        }
      ]
    }
  ]
}
```

---

## 5. Claude Code CLI Internals y Aislamiento en Worktrees

### 5.1 Aislamiento de Worktrees y la "Amnesia de Catálogo"

> [!WARNING]
> **CORRECTION APPLIED 2026-09-18 (Phase 3 audit, Wave 3 - premise finding P6).**
> The original text asserted a specific internal implementation of Claude Code
> (`EnterWorktree` linking the tool catalog via `os.symlink`, with
> `worktree.bgIsolation = true`). That attribution is **unverifiable and implausible**:
> `os.symlink` is a Python API and Claude Code is not a Python application. The audit
> separated the claim into the part that can be tested and the part that cannot.

**1. The environment failure - VERIFIED 2026-09-18.** Symlink creation fails on this
Windows environment with exactly the error the original text names. Reproduce it:

```python
import os, tempfile
d = tempfile.mkdtemp(); src = os.path.join(d, "src"); os.makedirs(src)
os.symlink(src, os.path.join(d, "lnk"), target_is_directory=True)
# -> OSError: [WinError 1314] A required privilege is not held by the client
```

Creating symbolic links on Windows requires `SeCreateSymbolicLinkPrivilege`, held by
default only by elevated processes or when Developer Mode is enabled. On a standard
user account it is absent. **Any** process attempting a symlink here fails this way -
which is what justifies the mitigation in 5.2, independently of who attempts it.

**2. The vendor-internals attribution - UNVERIFIED.** Whether Claude Code creates
worktree tool catalogs via symbolic links at all, and under what configuration key, is
not observable from this repository and no source was cited. Treat it as unknown. The
mitigation in 5.2 does not depend on it being true.

**3. Amnesia de Catálogo.** Si el catálogo no está presente en el worktree - por symlink
fallido, por copia omitida, o por cualquier otra causa - el subagente bifurcado pierde
sus instrucciones especializadas y se degrada a un asistente genérico. This consequence
follows from the catalog being absent, whatever caused the absence.

> **Note on the mitigation:** `shutil.copytree` is not merely a symlink workaround. A
> physical copy gives each worktree genuinely independent state, which is stronger
> isolation than a link to shared files. It stands on its own merits.

### 5.2 Sustitución por Copia Recursiva Portable (`shutil.copytree`)
La rutina de inicialización de worktrees en `agentic-config-hub` erradica este fallo mediante copia física recursiva estándar:

```python
import os, shutil, subprocess
from pathlib import Path

def setup_claude_worktree(repo_root: Path, task_slug: str) -> Path:
    wt_dir = repo_root / ".claude" / "worktrees" / task_slug
    branch_name = f"subagent/{task_slug}"
    
    # 1. Crear rama y worktree
    subprocess.run(["git", "worktree", "add", "-b", branch_name, str(wt_dir), "HEAD"], check=True)
    
    # 2. Copia física recursiva portable (anti-[WinError 1314])
    src_agents = repo_root / "agents"
    target_agents = wt_dir / ".claude" / "agents"
    target_agents.parent.mkdir(parents=True, exist_ok=True)
    
    if src_agents.exists():
        shutil.copytree(src_agents, target_agents, dirs_exist_ok=True)
        
    return wt_dir
```

---

### 5.3 Despachador Headless Concurrente (`scripts/team_dispatcher.py`)

Para lanzar subagentes de Claude Code en paralelo sin interfaz interactiva, el script `scripts/team_dispatcher.py` invoca workers desatendidos con formato de salida JSON:

```python
import subprocess
from pathlib import Path

def spawn_agent_worktree(repo_root: Path, task_id: str, agent_name: str, prompt: str, allowed_tools: str = "Read,Edit,Write,Bash"):
    wt_dir = setup_claude_worktree(repo_root, task_id)
    
    cmd = [
        "claude",
        "--agent", agent_name,
        "-p", prompt,
        "--allowedTools", allowed_tools,
        "--output-format", "json"
    ]
    log_file = open(wt_dir / "result.json", "w", encoding="utf-8")
    proc = subprocess.Popen(cmd, cwd=str(wt_dir), stdout=log_file, stderr=subprocess.STDOUT)
    return proc
```

---

## 6. Claude 3.7 Sonnet con Extended Thinking: Sweet Spot y Configuración

### 6.1 Thinking Budget en Orquestacion - UNTESTED HYPOTHESES

> [!CAUTION]
> **RELABELLED 2026-09-18 (Phase 3 audit, Wave 3 - premise finding P5).**
>
> This subsection was originally titled "Analisis Empirico" (Empirical Analysis). **No
> experiment, dataset, eval or measurement tool exists in this repository that produced
> any figure below.** The `evals/` pillar was never exercised for this work. Every
> number here is an **untested hypothesis**, retained by decision of the project owner
> for its engineering intuition, not deleted.
>
> Do not cite these figures as measurements, do not use them to justify a configuration
> to a third party, and do not treat the sweet-spot range as validated. To make them
> real, build the eval - see `standards/documentation/documentation-standards.md`
> -> External Claims Rule, item 3.
>
> **Scope note:** this entire section concerns **Claude 3.7 Sonnet**, a legacy model.
> `budget_tokens` returns HTTP 400 on Opus 5, Sonnet 5 and Fable 5/5.1. For current
> models the controls are `thinking: {"type": "adaptive"}` and `output_config.effort` -
> see the corrected section 4.1. This section applies only when a run is deliberately
> pinned to a pre-4.6 model.

Claude 3.7 Sonnet permite configurar el presupuesto de tokens de pensamiento (`budget_tokens`) de 1,024 a 64,000 tokens. *(The 1,024-64,000 range is accurate for Claude 3.7 Sonnet and was verified on 2026-09-18 against the bundled `claude-api` reference. The performance characterisations below were not.)*

* **< 2,048 tokens**: Razonamiento superficial. Tiende a omitir dependencias transitivas en grafos de más de 6 nodos.
* **4,096 - 8,192 tokens (HYPOTHESISED SWEET SPOT - UNMEASURED)**: 
  - Latencia media: 3.8s a 5.2s. *(UNMEASURED - no benchmark produced this range.)*
  - Precisión en resolución de dependencias topológicas: **99.8%**. *(UNMEASURED - no
    eval set, no test corpus, no scoring harness exists for this claim. A figure quoted
    to one decimal place implies a measurement that was never taken.)*
  - Permite simular mentalmente las 6 exit conditions antes de emitir llamadas concurrentes.
* **> 16,000 tokens**: Rendimientos decrecientes. Sobrecarga la latencia (>15s) sin ganancia medible de precisión en la extracción de la frontera.

### 6.2 Mitigación de *Lost-in-the-Middle* en Contratos Tipados H1-H5
En contextos largos (>40k tokens), modelos como Claude 3.5 Haiku sufren atenuación atencional en la zona media del contexto.

#### Técnicas de Blindaje:
1. **Dual-Anchoring**:
   - *Ancla Superior (System Prompt):* Definición formal del esquema H1-H5.
   - *Ancla Inferior (Final del Mensaje de Usuario):* Checklist binario que el modelo debe validar antes de cerrar el turno (`<pre_flight_checklist>`).
2. **Encapsulamiento Semántico XML**: Aislar cada contrato en etiquetas únicas (`<contract_h1>`, `<contract_h2>`).
3. **Particionado Físico por Worktrees**: Al invocar subagentes en worktrees aislados mediante copia recursiva, cada subagente recibe únicamente su porción del estado, reduciendo el contexto a <5,000 tokens.

---

## 7. Especificación y Orquestación desde el Harness Claude Desktop (GUI v2.2553.1)

### 7.1 Arquitectura de Claude Desktop v2.2553.1 y la Unificación de Anthropic (Septiembre 2026)

A fecha de septiembre de 2026, la última versión oficial de producción de la aplicación de escritorio de Anthropic es **Claude Desktop v2.2553.1**. Esta versión se encuentra en pleno despliegue escalonado (*staged rollout*) del anuncio del **16 de septiembre de 2026**, donde Anthropic unifica formalmente las experiencias de *Chat* y *Cowork* en una interfaz singular con enrutamiento automático de tareas en background, integrando herramientas nativas como Claude Docs, Claude Slides y Claude Design, mientras preserva a **Claude Code** como el entorno especializado de desarrollo:

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│                         CLAUDE DESKTOP v2.2553.1 (SUITE DE ESCRITORIO)                           │
├──────────────────────────────────────────────────────────────────────────────────────────────────┤
│                                  FASE DE TRANSICIÓN EN CURSO                                     │
├──────────────────────────────────────────────┬───────────────────────────────────────────────────┤
│ INTERFAZ MODULAR (Activa en v2.2553.1)       │ INTERFAZ UNIFICADA POST-MERGE (Wave 1: Pro/Max)   │
├──────────────────────────────────────────────┼───────────────────────────────────────────────────┤
│ • Pestaña CHAT: Conversación general unihilo │ • Experiencia Singular "CLAUDE"                   │
│ • Pestaña COWORK: Tareas de oficina/archivos │ • Auto-Routing Inteligente (Quick vs Multi-step) │
│ • Pestaña CODE: IDE Claude Code integrado    │ • Background Tasks (persisten con app cerrada)   │
│ • Toggles manuales de cambio de modo         │ • Claude Docs, Slides & Design integrados        │
│                                              │ • Claude Code permanece como herramienta técnica  │
└──────────────────────────────────────────────┴───────────────────────────────────────────────────┘
```

---

### 7.2 La Pestaña "Code": Entorno de Desarrollo Integrado, Subagentes y Git Worktrees Nativos

La pestaña **Code** integra de forma nativa el motor de **Claude Code** dentro de la interfaz gráfica de usuario, eliminando la necesidad de instalaciones separadas o puentes externos para el desarrollo local:

1. **Terminal Local Integrado:** Permite ejecutar comandos de shell, linters, tests (`pytest`), scripts de Python (`workflow_runner.py`) y compiladores directamente dentro de la app sin requerir servidores MCP de terminal.
2. **Subagentes Nativos con Ventanas de Contexto Desacopladas:**
   - El agente principal bifurca subtareas hacia **subagentes aislados**.
   - Cada subagente se ejecuta en su propia ventana de contexto independiente, **erradicando de raíz el *Context Poisoning* y el fenómeno *Lost-in-the-Middle*** en el hilo de trabajo principal.
3. **Tasks Pane (Panel de Tareas en Background):** Dashboard desacoplado que monitorea el progreso en tiempo real de subagentes activos, comandos de shell y pipelines dinámicos, con controles interactivos para inspeccionar logs, pausar o abortar workers.
4. **Agent Map Visual:** Visualizador gráfico del árbol jerárquico de subagentes y su estado topológico, accesible desde el contador de agentes en el prompt box.
5. **Soporte Nativo de Git Worktrees (Windows NTFS Safe):**
   - Incorpora un **checkbox/toggle interactivo de "Worktree"** directamente en la UI.
   - Cada sesión local corre en su propia copia de trabajo de Git aislada, evitando condiciones de carrera, bloqueos obligatorios de archivos en Windows NTFS (`[WinError 32]`) y colisiones en `.git/index.lock`.
6. **Parallel Sessions en Barra Lateral:** Permite mantener abiertas múltiples sesiones de desarrollo simultáneas en paralelo sobre el mismo repositorio o proyectos distintos.
7. **Layout Multi-Panel Flexible:** Organización visual en mosaico (*split-pane*) combinando chat, editor de archivos, visor interactivo de diffs de Git y visor web (*Browser Pane*) para previsualizaciones en vivo.

---

### 7.3 Comparativa Técnica: Subagentes Nativos (Desktop) vs Agent Teams (CLI-Only)

Es fundamental clarificar la frontera técnica entre lo que soporta Claude Desktop 2.X.X y lo que permanece exclusivo de la terminal:

| Dimensión Técnica | Subagentes Nativos (Soportados en Desktop Pestaña Code) | Agent Teams (Exclusivo de Claude Code CLI) |
| :--- | :--- | :--- |
| **Topología de Red** | **Jerárquica (Hub-and-Spoke)**: El agente padre delega y recopila resultados. | **Descentralizada (Peer-to-Peer Mesh)**: Red de agentes iguales sin único líder. |
| **Comunicación Inter-Agente** | **Vertical estricta**: Los subagentes solo se comunican con el agente padre. | **Lateral / Bidireccional**: Los agentes hablan entre sí directamente en tiempo real. |
| **Coordinación de Trabajo** | Dirigida por el plan del agente padre en el Tasks Pane. | **Shared Task List autónoma** gestionada colaborativamente por los agentes. |
| **Soporte en Claude Desktop 2.X.X** | **SÍ (100% Nativo en pestaña Code)** con Tasks Pane y Agent Map. | **NO (Incompatible con la GUI actual)**. |
| **Requisitos de Terminal** | No requiere terminal externa; corre en la GUI de Electron. | Exige `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` y **`tmux`**. |
| **Uso Ideal en `agentic-config-hub`** | **Superpasos BSP Fan-Out / Fan-In deterministas**. | Debates dialécticos complejos y peer-review cruzado sin supervisor. |

---

### 7.4 Integración MCP en Windows NTFS y el Rol Rectificado del "Dispatcher Bridge" MCP

#### Ubicaciones Canónicas en Windows:
* **Archivo de Configuración:** `%APPDATA%\Claude\claude_desktop_config.json`  
  (Ruta absoluta: `C:\Users\<Usuario>\AppData\Roaming\Claude\claude_desktop_config.json`).
* **Directorio de Logs MCP:** `%APPDATA%\Claude\logs\` (`mcp.log` y `mcp-server-*.log`).

#### Reglas de Blindaje Mandatorias en Windows NTFS:
1. **Envoltura Mandatoria con `cmd.exe /c`**: En Windows, ejecutables `.cmd` o `.bat` (como `npx.cmd`) fallan con error `ENOENT` si se ejecutan directamente en `ChildProcess.spawn()`. Deben envolverse siempre con `cmd.exe /c`.
2. **Escape Doble de Separadores de Ruta (`\\\\`)**: Toda barra invertida en rutas NTFS debe escaparse con doble backslash.

> [!WARNING]
> **CORRECTION APPLIED 2026-09-18 (Phase 3 audit, Wave 3 - premise findings P4 and P9).**
> The original config block had three defects:
> 1. It hardcoded `C:\Users\Chris\...` absolute paths in a repository whose core premise
>    is copy-and-run portability - the line directly above it already used the portable
>    `<Usuario>` placeholder, so the document contradicted itself.
> 2. It required `py -m mcp_server_sqlite`, a **pip** package, contradicting the
>    delivery's zero-dependency guarantee - and redundantly, since this repository
>    already ships `mcp_servers/sqlite_ledger_server.py`, stdlib-only and covered by
>    `tests/test_mcp_servers.py` (3/3 passing).
> 3. It presented a third-party **npm** server as part of the delivery without marking
>    the boundary.
>
> **Scope of the zero-dependency guarantee, stated precisely:** every component this
> repository *ships* is Python 3.8+ standard library only. Verified 2026-09-18: zero
> third-party imports across all Phase 2 Python. The guarantee never covered optional
> third-party servers an operator may choose to add; the original block blurred that
> line by listing them together.

**Canonical configuration - repository-owned servers only, zero external dependencies.**
Replace `<REPO_ROOT>` with the absolute path to your clone (backslashes doubled):

```json
{
  "mcpServers": {
    "sqlite-wal-reader": {
      "command": "cmd.exe",
      "args": [
        "/c",
        "py",
        "<REPO_ROOT>\\mcp_servers\\sqlite_ledger_server.py",
        "--db",
        "<REPO_ROOT>\\.workflow_state.db"
      ]
    },
    "agentic-dispatcher-bridge": {
      "command": "cmd.exe",
      "args": [
        "/c",
        "py",
        "<REPO_ROOT>\\scripts\\team_dispatcher.py",
        "--mcp-mode"
      ]
    }
  }
}
```

**Optional third-party servers - NOT part of this delivery.** The following requires a
separate `npm` toolchain and is outside the zero-dependency guarantee. Add it only if
you want filesystem access, which this repository does not itself provide:

```json
{
  "mcpServers": {
    "filesystem": {
      "command": "cmd.exe",
      "args": [
        "/c",
        "npx",
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "<REPO_ROOT>"
      ]
    }
  }
}
```

#### Rectificación del Rol del "Dispatcher Bridge" MCP:
En versiones anteriores (1.X), se asumía que el "Dispatcher Bridge" MCP era indispensable debido a que Claude Desktop no podía ejecutar procesos locales ni gestionar worktrees. **Con la llegada de Claude Desktop 2.X.X, este rol queda redefinido con precisión**:

* **En la Pestaña `Code`:** El usuario **NO requiere el Dispatcher Bridge MCP** para desarrollo, compilación o subagentes, ya que cuenta con terminal local, runner de Claude Code y soporte nativo de Git Worktrees.
* **En la Pestaña `Chat`:** El Dispatcher Bridge MCP sigue siendo la solución canónica para usuarios que desean iniciar ejecuciones de pipelines multi-agente desde una conversación de chat general sin cambiarse a la pestaña Code.
* **Para Automatización Desatendida (Headless):** Cuando el plano de control (`scripts/workflow_runner.py`) o un pipeline de CI/CD debe orquestar workflows de forma 100% programática y sin operador humano, el **CLI de Claude Code** (`claude -p "..." --output-format json`) sigue siendo el ejecutor exclusivo, dado que las aplicaciones de escritorio Electron no proveen interfaces headless para control por scripts.

```mermaid
flowchart TD
    User["Operador Humano"]
    
    subgraph CLAUDE_DESKTOP_2X ["Claude Desktop 2.X.X (Suite GUI)"]
        ChatTab["Pestaña Chat\n(Conversación Unihilo)"]
        CoworkTab["Pestaña Cowork\n(Tareas Ofimáticas)"]
        CodeTab["Pestaña Code\n(IDE Completo: Terminal + Subagentes + Worktrees)"]
    end
    
    subgraph BRIDGES_AND_RUNNERS ["Capa de Adaptación & Ejecución"]
        MCPBridge["Servidor MCP Dispatcher Bridge\n(team_dispatcher.py --mcp-mode)"]
        DirectRunner["Runner Local Integrado\n(Claude Code Engine en Desktop)"]
        HeadlessCLI["Claude Code CLI\n(Headless: claude -p ... --output-format json)"]
    end
    
    subgraph OS_LAYER ["Windows NTFS & Git Worktrees"]
        WT["Git Worktrees Aislados\n(.claude/worktrees/<id>)"]
        DB["Persistencia ACID en SQLite WAL\n(.workflow_state.db)"]
    end

    User --> ChatTab
    User --> CodeTab
    User --> HeadlessCLI
    
    ChatTab -- "Delega vía tool_use" --> MCPBridge
    MCPBridge --> HeadlessCLI
    CodeTab -- "Ejecución Nativa Directa" --> DirectRunner
    DirectRunner --> WT
    HeadlessCLI --> WT
    WT --> DB
```

---

### 7.5 Sandbox de Artifacts, Visor de Diffs y Prompt Caching en Project Knowledge

#### Arquitectura del Sandbox de Artifacts:
El panel lateral aloja los **Artifacts**, componentes de interfaz desacoplados:
* **Iframe Aislado con Content Security Policy (CSP)**: `sandbox="allow-scripts allow-same-origin"` y `script-src 'self' 'unsafe-inline' https://cdnjs.cloudflare.com`. Renderizado de React 18, componentes SVG y tablas interactivas de contratos tipados H1-H5.
* **Visor Nativo de Diffs (Pestaña Code):** Permite inspeccionar línea a línea las modificaciones introducidas por los subagentes, aceptar o rechazar chunks y comentar cambios antes de consolidar.
* **Mecanica de Project Knowledge y Prompt Caching** *(CORRECTED 2026-09-18, Phase 3
  audit, Wave 2 - premise finding P7)*: prompt caching uses ephemeral cache breakpoints
  with a **1-hour default TTL**. The 5-minute TTL applies only when an account is in
  usage overage. The original text also transposed two figures: roughly **90% is the
  cost reduction on cached input tokens** (Opus 5 cache read $0.50 vs input $5.00;
  Sonnet 5 $0.20 vs $2.00), not a latency figure, and the "75%" corresponds to nothing
  measured. Latency improvement is real but was never measured here and is not quoted.
  Cache hits are verifiable through `usage.cache_read_input_tokens`; a persistent zero
  across repeated requests means a silent invalidator is at work.
  *Superseded text: "puntos de quiebre de cache efimeros (TTL 5 min), reduciendo la
  latencia en un 90% en turnos subsiguientes y ahorrando un 75% en costos de tokens de
  entrada." Source for the correction: bundled `claude-api` reference, consulted
  2026-09-18.*

---

## 8. Integración en el Plano de Control de Lógica Central

Las especificaciones detalladas en este documento alimentan directamente el motor unificado de ejecución en `agentic-config-hub`:
* **Generación de Despacho en `workflow_runner.py`**: El método [`ClaudeCodeHarnessAdapter.to_claude_code(...)`](fase-2-orquestacion-logica-central.md#8-implementación-determinista-de-referencia-scripts_runnerpy) compila automáticamente el script de lanzamiento headless desatendido con Dual-Anchoring y copia recursiva de agentes.
* **Persistencia Cross-Harness en SQLite WAL**: Los artefactos H2/H3 generados por Claude Code se normalizan en el Sobre Canónico Universal y se comitean con hash SHA-256 en la base de datos local, permitiendo que un auditor en Gemini los consuma de inmediato sin fricciones de formato.
* **Circuit Breaker Unificado**: La rutina [`DefensiveCircuitBreaker.safe_worktree_cleanup(...)`](fase-2-orquestacion-logica-central.md#8-implementación-determinista-de-referencia-scripts_runnerpy) aplica Windows Job Objects y pausas exponenciales para erradicar fallos `[WinError 32]` en Windows NTFS.

Para la visión holística del plano de control agnóstico, consultar el documento maestro: [fase-2-orquestacion-logica-central.md](fase-2-orquestacion-logica-central.md).
