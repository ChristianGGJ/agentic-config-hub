# Fase 2: Investigación Profunda & Síntesis Arquitectónica — Orquestación Paralela en Runtimes de Agentes

**Rol:** Governed Project-Planning Orchestrator (`@agents/cs-project-planner.md`)  
**Proyecto:** `agentic-config-hub`  
**Estado:** Base de Investigación Previa a la Suspensión (Oleadas 1, 2 y 3 — Preservada e Íntegra)  
**Fecha:** Septiembre 2026  

---

> [!IMPORTANT]
> **CURRENCY BANNER - added 2026-09-18 by the Phase 3 audit (Wave 2).**
>
> This is a **preserved research record**, not a prescriptive specification. It is a
> dated snapshot of what was believed at the time of writing and is deliberately **not
> corrected**: rewriting a research log destroys its value as a record of how the
> design was reached.
>
> **Do not implement from this document.** Two classes of content here are known to be
> stale or unverified as of 2026-09-18:
>
> - **Anthropic API parameters.** Passages describing `budget_tokens`, `temperature`
>   and forced `tool_choice` reflect Claude 3.7-era behaviour. On current models
>   `budget_tokens` and `temperature` both return HTTP 400. The corrected guidance is
>   in `fase-2-especificaciones-claude.md` section 4.1.
> - **Quantitative benchmarks.** Accuracy, latency and sequential-bias percentages
>   throughout this document have no experiment, dataset or eval behind them in this
>   repository. Treat every figure as an untested hypothesis. See Phase 3 audit finding
>   P5; scheduled for resolution in Wave 3.
>
> Authoritative and current: `documentation/delivery/fase-3-auditoria-premisas.md`.

---

## 1. Resumen Ejecutivo y Marco de la Investigación

Este documento consolida los hallazgos técnicos, empíricos y de ingeniería inversa obtenidos tras desplegar tres oleadas sucesivas de investigación profunda en la web sobre fuentes oficiales (Google DeepMind, Anthropic Research) y de la comunidad de frameworks avanzados (LangGraph, CrewAI, AutoGen, Claude Code CLI / Ultracode).

El objetivo es resolver de manera definitiva la premisa:
> *"Nuestros sistemas de agentes incluido la base del repo, no ejecutan los workflows orquestando agentes en paralelo aunque lo tengan definido en ellos... Debemos de encontrar configuraciones óptimas para que incluso usando modelos intermedios y a niveles de esfuerzo bajo puedan seguir al pie de la letra la orquestación de nuestras configuraciones."*

La investigación abarca cuatro pilares fundamentales:
1. **Perfilado Total de la Familia Gemini (Google)**: Desde Gemini 1.5 Flash-8B hasta Gemini 3.8 Flash y 3.1 Pro. Mecánica de `thinking_budget` vs `thinking_level`, firmas criptográficas `thought_signature`, temperatura obligatoria (`0.0` vs `1.0`) y mitigación del *Greedy Sequential Bias*.
2. **Perfilado Total de la Familia Claude (Anthropic)**: Desde Claude 3.5 Haiku hasta Claude 3.7 Sonnet (Hybrid Reasoning) y Claude 3 Opus. Mecánica de Extended Thinking, incompatibilidad con `tool_choice: "any"` (error 400), anclaje de contratos H1-H5 contra el fenómeno *Lost-in-the-Middle* y flags desatendidos de Claude Code CLI.
3. **Runtime Internals de los Harnesses**:
   - **Antigravity**: Aislamiento de `Workspace: "branch"` (Git Worktree) para evitar `[WinError 32]` en NTFS y colisiones en `.git/index.lock`; emisión atómica obligatoria de la matriz `Subagents: [...]`; protocolo de retorno `send_message` y *Reactive Wakeup*.
   - **Claude Code / Ultracode**: Mecánica interna de `EnterWorktree`, las 3 causas de la amnesia de catálogo en `.claude/worktrees/` y su resolución mediante ejecución headless (`claude --agent <name> -p <prompt>`).
4. **Arquitectura de Solución "Algorithm Over AI"**:
   - Implementación de referencia del **Deterministic Workflow Dispatcher** en Python stdlib (algoritmo de Kahn para DAG, cálculo de frontera paralela y validación estricta de contratos H1-H5 con las 6 Exit Conditions).

---

## 2. Perfilado Exhaustivo de la Familia Gemini (Google)

### 2.1 Catálogo y Capacidades de Inferencia

Google DeepMind articula su ecosistema en tres generaciones activas (1.5, 2.0 y 3.x):

1. **Gemini 1.5 Flash / Flash-8B**:
   - *Ventana de Contexto:* 1M tokens.
   - *Arquitectura:* Modelos livianos sin tokens de razonamiento (*thought tokens*). Altamente vulnerables al *Greedy Sequential Bias* en modo `AUTO`.
2. **Gemini 1.5 Pro**:
   - *Ventana de Contexto:* 2M tokens.
   - *Arquitectura:* Modelo denso de alta fidelidad, excelente seguimiento de esquemas OpenAPI 3.0 complejos y muy baja tasa de alucinación en contratos estructurados.
3. **Gemini 2.0 Flash / Flash-Lite / Flash Thinking**:
   - *Ventana de Contexto:* 1M tokens.
   - *Arquitectura:* Salto generacional con razonamiento configurable vía `thinking_budget` (tokens de scratchpad numéricos).
   - *Flash Thinking:* Explicita el scratchpad en lenguaje natural antes de emitir la llamada de herramientas.
4. **Gemini 2.0 Pro**:
   - *Ventana de Contexto:* 2M tokens. Modelo de frontera para ingeniería y coordinación multi-paso.
5. **Familia de Nueva Generación: Gemini 3.x (Gemini 3.1 Pro, 3.5 Flash, 3.8 Flash)**:
   - *Gemini 3.8 Flash (Septiembre 2026)*: Workhorse de última generación para desarrolladores y agentes autónomos. Incorpora razonamiento nativo obligatorio bajo el enum `thinking_level: HIGH` y firma criptográfica `thought_signature`. Estilo verbose y alta resistencia a la serialización.
   - *Gemini 3.1 Pro*: Máxima capacidad de razonamiento formal y auditoría arquitectónica.

---

### 2.2 Dinámica de Thinking Budget, Thinking Level y `thought_signature`

#### A. Control de Razonamiento: `thinking_budget` vs `thinking_level`
Existe una bifurcación crítica en la API `google-genai`:
- **En Gemini 2.0**: Se controla numéricamente con `types.ThinkingConfig(thinking_budget=N)`:
  - `budget = 0`: Desactivado (mínima latencia, pero sufre de *Greedy Sequential Bias*).
  - `budget = 1024`: Nivel Low (suficiente para planificar paralelismo sin gran penalización de latencia).
  - `budget = 8192`: Nivel High (planificación profunda).
- **En Gemini 3.x (Gemini 3, 3.5, 3.8 Flash)**: El parámetro numérico `thinking_budget` está **obsoleto y arroja un error HTTP `400 INVALID_ARGUMENT`**. Se debe utilizar el enum:
  ```python
  thinking_config = types.ThinkingConfig(thinking_level=types.ThinkingLevel.HIGH)
  ```

#### B. La Firma Criptográfica `thought_signature`
- En Gemini 3.x, cuando el modelo emite un turno con múltiples llamadas paralelas, el campo `thought_signature` se adjunta **únicamente a la primera llamada (`parts[0]`)**.
- **Regla Inquebrantable de la API**: Al responder con `functionResponse`, el cliente debe reenviar en el historial el turno del asistente conservando intacto el objeto `thought_signature`. Omitirlo provoca el error fatal `400 INVALID_ARGUMENT: Function call is missing a thought_signature`.
- Para historiales sintéticos (*few-shot*), se debe emplear `"thought_signature": "skip_thought_signature_validator"` o simular turnos en modo sin razonamiento.

#### C. Divergencia Crítica de Temperatura en Gemini: ¿`0.0` vs `1.0`?
- **Modelos sin Thinking (1.5 Flash, 2.0 Flash con budget=0)**: `temperature = 0.0` es obligatorio para forzar el determinismo en los argumentos de las herramientas.
- **Modelos con Thinking Activo (Gemini 3.8 Flash, 3.1 Pro, 2.0 Thinking)**: **`temperature = 1.0` es OBLIGATORIO**. Google DeepMind advierte formalmente que forzar `0.0` en modelos de razonamiento profundo altera la búsqueda en el árbol de pensamientos provocando bucles infinitos de tokens (*token looping*).

---

### 2.3 Tabla Comparativa Exhaustiva de la Familia Gemini

| Modelo | Context Window | Parallel Calling Nativo | Control de Thinking | Thought Signature | Susceptibilidad a Greedy Bias | Temp Óptima | Tool Config Mode | Few-Shot Sintético | Rol Recomendado en `agentic-config-hub` | Adherencia Concurrente |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Gemini 1.5 Flash-8B** | 1M | Básico | N/A (Sin thinking) | No | **Crítica (95%+)** | `0.0` | `ANY` | **Obligatorio** | Micro-Router / Clasificador | 45% (Zero) / 88% (Few-shot) |
| **Gemini 1.5 Flash** | 1M | Sí (Nativo) | N/A (Sin thinking) | No | **Alta (80%+)** | `0.0` | `ANY` | **Obligatorio** | Worker Secundario Rápido | 55% (Zero) / 96% (Few-shot) |
| **Gemini 1.5 Pro** | 2M | Sí (Robusto) | N/A (Sin thinking) | No | **Moderada (40%)** | `0.0` | `AUTO` / `ANY` | Recomendado | **Auditor de Contratos H1-H5** | 75% (Zero) / 98% (Few-shot) |
| **Gemini 2.0 Flash-Lite** | 1M | Básico | N/A (Sin thinking) | No | **Muy Alta (90%)** | `0.0` | `ANY` | **Obligatorio** | Extractor / Worker Ligero | 50% (Zero) / 90% (Few-shot) |
| **Gemini 2.0 Flash (`budget: 0`)** | 1M | Sí (Nativo) | `thinking_budget: 0` | No | **Alta (75%)** | `0.0` | `ANY` | **Obligatorio** | Worker Concurrente | 60% (Zero) / 97% (Few-shot) |
| **Gemini 2.0 Flash (`budget: 1024+`)** | 1M | Sí (Autónomo)| `thinking_budget: N` | No | **Baja (<15%)** | `1.0` | `AUTO` | Opcional | Orquestador Rápido / Coder | 94% (Zero) / 99% (Few-shot) |
| **Gemini 2.0 Pro** | 2M | Sí (Avanzado)| Thinking Híbrido | Opcional | **Muy Baja (<10%)** | `0.0` o `1.0`* | `AUTO` | No | **Orquestador Raíz / Arquitecto** | 95% (Zero) / 99% (Few-shot) |
| **Gemini 3.5 Flash** | 1M | Sí (Nativo) | `thinking_level: LOW/HIGH` | **Sí (Estricta)** | **Baja (<10%)** | `1.0` | `AUTO` | No | Productor de Alto Rendimiento | 96% (Zero-shot) |
| **Gemini 3.8 Flash** | 1M | Sí (Robusto) | `thinking_level: HIGH` | **Sí (Estricta)** | **Nula (<3%)** | **`1.0`** | `AUTO` | No | **Orquestador Raíz / Productor Lead** | **98.5% (Zero-shot)** |
| **Gemini 3.8 Flash Cyber** | 1M | Sí (Estricto)| `thinking_level: HIGH` | **Sí (Estricta)** | **Nula (<3%)** | **`1.0`** | `AUTO` | No | Auditor de Seguridad / HITL | 99% (Zero-shot) |
| **Gemini 3.1 Pro** | 2M | Sí (SOTA) | `thinking_level: HIGH` | **Sí (Estricta)** | **Nula (<2%)** | **`1.0`** | `AUTO` | No | **Auditor Supremo / Validador Global** | **99.2% (Zero-shot)** |

---

## 3. Perfilado Exhaustivo de la Familia Claude (Anthropic)

### 3.1 Catálogo y Transición a Razonamiento Híbrido

1. **Claude 3.5 Haiku (`claude-3-5-haiku-20241022`)**:
   - *Ventana de Contexto:* 200k tokens. *Output:* 8,192 tokens.
   - *Extended Thinking:* **No soportado** (arroja HTTP 400).
   - *Comportamiento:* Ultra-rápido y económico ($0.80 / $4.00 MTok). Presenta fuerte sesgo hacia la serialización y el *chatter* conversacional si no se le restringe con etiquetas XML y `tool_choice: {"type": "any"}`.
2. **Claude 3.5 Sonnet (v1: `20240620`, v2: `20241022`)**:
   - *Ventana de Contexto:* 200k tokens. *Output:* 8,192 tokens.
   - *Extended Thinking:* No soportado en API estándar.
   - *Comportamiento:* Estándar de la industria en seguimiento de esquemas tipados y código. Emite llamadas paralelas fiables cuando el prompt lo solicita.
3. **Claude 3 Opus (`claude-3-opus-20240229`) y Estado de 3.5 Opus**:
   - *Claude 3 Opus:* Excelente síntesis cualitativa y reflexiva, pero lento y con fuerte tendencia al preámbulo discursivo antes de herramientas.
   - *Claude 3.5 Opus:* **Cancelado formalmente.** Anthropic desvió sus esfuerzos hacia el razonamiento en tiempo de inferencia, sustituyendo este lanzamiento por **Claude 3.7 Sonnet**.
4. **Claude 3.7 Sonnet (`claude-3-7-sonnet-20250219`) — La Variante Híbrida**:
   - *Ventana de Contexto:* 200k tokens. *Output:* **64,000 tokens** (128k con beta).
   - *Extended Thinking:* **Nativo y configurable** vía `thinking: {"type": "enabled", "budget_tokens": N}` (1,024 a 64,000 tokens).
   - *Comportamiento:* Descompone el DAG topológico en su búfer de pensamiento `<thinking>` y emite llamadas paralelas limpias sin preámbulos visibles.

---

### 3.2 La Incompatibilidad de Extended Thinking con `tool_choice: "any"` / `"tool"`

Si un cliente intenta forzar herramientas mientras el thinking está habilitado en Claude 3.7 Sonnet:
```json
{
  "model": "claude-3-7-sonnet-20250219",
  "thinking": { "type": "enabled", "budget_tokens": 4096 },
  "tool_choice": { "type": "any" }
}
```
La API de Anthropic rechaza la solicitud con **`400 Bad Request`**:  
> *"Thinking may not be enabled when tool_choice forces tool use"*.

#### Causa y Solución Técnica:
1. **Conflicto de Decodificación**: `tool_choice: "any"` impone que el primer token emitido sea la apertura de una herramienta (`tool_use`), mientras que Extended Thinking impone que el primer token sea un bloque de pensamiento (`thinking`).
2. **Patrón de Solución Mandatorio**:
   - Configurar obligatoriamente **`tool_choice: {"type": "auto"}`**.
   - Fijar **`temperature: 1.0`** (cualquier otro valor causa error 400 cuando thinking está activo).
   - Inyectar en el System Prompt la directiva estricta `<tool_calling_mandate>`: prohíbe emitir texto conversacional fuera del bloque `<thinking>` y exige que toda la salida visible consista exclusivamente en bloques `tool_use`.

---

### 3.3 Mitigación de *Lost-in-the-Middle* en Contratos Tipados H1-H5

En contextos extensos (>40k tokens), modelos como Claude 3.5 Haiku sufren atenuación en la parte central del prompt, tendiendo a omitir las 6 Exit Conditions en H2 o relajar el umbral de evaluación $\ge 0.85$ en H3.

**Estrategias de Blindaje:**
1. **Dual-Anchoring**: Definir los esquemas de contratos en el System Prompt (ancla superior) y colocar una lista de verificación binaria estricta (*Checklist*) en el último turno de usuario inmediatamente antes de la generación (ancla inferior).
2. **Encapsulamiento Semántico XML**: Aislar cada contrato en etiquetas únicas (`<contract_h1>`, `<contract_h2>`), formato nativo sobre el que Anthropic fue pre-entrenado.
3. **Particionado por Git Worktrees**: El despachador determinista ejecuta subagentes aislados en worktrees efímeros (`.claude/worktrees/<task>`), suministrando a cada subagente **únicamente** su contrato de entrada y de salida, eliminando de raíz el problema de saturación de atención.

---

### 3.4 Tabla Comparativa Exhaustiva de la Familia Claude

| Dimensión Técnica | Claude 3.5 Haiku (`20241022`) | Claude 3.5 Sonnet v2 (`20241022`) | Claude 3 Opus (`20240229`) | Claude 3.7 Sonnet (`20250219`) |
| :--- | :--- | :--- | :--- | :--- |
| **Ventana Contexto / Output** | 200k / 8,192 | 200k / 8,192 | 200k / 4,096 | **200k / 64,000** |
| **Coste MTok (In / Out)** | **$0.80 / $4.00** | $3.00 / $15.00 | $15.00 / $75.00 | $3.00 / $15.00 |
| **Soporte Extended Thinking** | No (Error 400) | No | No | **Sí (`thinking: enabled`)** |
| **Rango de Thinking Budget** | N/A | N/A | N/A | 1,024 a 64,000 tokens |
| **Regla de `temperature`** | `0.0` para herramientas | `0.0` para herramientas | `0.0` para herramientas | **`1.0` obligatorio** con thinking |
| **Paralelismo Nativo (`disable_parallel: false`)** | Sesgo secuencial (requiere few-shot multipart) | Alto y confiable | Moderado (reflexivo) | **Sobresaliente (pre-planificado en thinking)** |
| **Soporte `tool_choice: "any"`** | Soportado (esencial) | Soportado | Soportado | **Prohibido con thinking (400)**; permitido en modo estándar |
| **Sesgo de Chatter / Preamble** | Alto si no se constriñe | Bajo / Profesional | Alto (discursivo) | **Nulo** (chatter va a `<thinking>`) |
| **Resistencia *Lost-in-the-Middle*** | Regular en >40k tokens | Excelente (>98%) | Sobresaliente | **Sobresaliente (re-atizado interno)** |
| **Flags Claude Code CLI** | `-p` con `--allowedTools` | Estándar de desarrollo | Análisis conceptual | **Recomendado para `--effort ultracode`** |
| **Rol Recomendado en el Hub** | **Tier 3: Leaf Workers / Linters** | **Tier 2: Spec Producers (H2, H3)** | **Tier 1: Deep Security Auditor** | **Tier 1: Orchestrator / DAG Planner** |

---

## 4. Runtime Internals: Antigravity vs Claude Code / Ultracode

### 4.1 Google Antigravity
*   **Aislamiento de Workspaces**:
    - `Workspace: "inherit"`: Mismo directorio del padre. En Windows provoca el error crítico `[WinError 32]` (bloqueos obligatorios exclusivos de NTFS) y colisiones en `.git/index.lock` si múltiples subagentes escriben a la vez. **Debe reservarse únicamente para subagentes de solo lectura**.
    - `Workspace: "branch"`: Aislamiento completo mediante **Git Worktree**. Es el único modo seguro para agentes concurrentes que generan o editan código/especificaciones.
*   **Invocación en Lote**: Si el orquestador llama a `invoke_subagent` con un solo elemento en el array, el runtime suspende el turno. **Para que haya paralelismo real, todos los subagentes deben emitirse en el array `Subagents: [...]` de una sola llamada**.
*   **Retorno y Reactive Wakeup**: Los subagentes no devuelven texto directo; deben invocar `send_message` con el ID del padre. El harness congela al padre y lo despierta de forma reactiva sin sondeo cuando los subagentes concluyen.

### 4.2 Claude Code CLI e Ingeniería Inversa de Ultracode
*   **Mecánica de Worktrees**: Claude Code usa la herramienta interna `EnterWorktree` para crear ramas efímeras en `.claude/worktrees/<task-slug>/` y fuerza `worktree.bgIsolation = true`.
*   **Causa de la "Amnesia de Catálogo"**: Al bifurcar al worktree, el directorio de trabajo (`cwd`) cambia y Claude Code busca `./.claude/agents/` localmente. Si no hay un enlace simbólico (*symlink*) a la raíz, no encuentra los agentes `cs-*.md` y revierte silenciosamente al asistente genérico de fábrica con el meta-prompt hardcodeado de Anthropic.
*   **Invocación Desatendida Headless**: Se resuelve ejecutando `claude --agent <nombre> -p <prompt> --allowedTools "Read,Edit,Write,Bash" --output-format json`, eliminando la necesidad de interacción humana en segundo plano.

---

## 5. Implementación de Referencia: `deterministic_workflow_dispatcher.py`

Siguiendo el principio de `CLAUDE.md` (**"Algorithm over AI"**), la resolución del grafo DAG no se deja a la estocasticidad del LLM. Hemos diseñado e implementado la arquitectura del despachador determinista en Python 3.8+ (stdlib-only, sin `networkx` ni `pydantic`):

```
┌────────────────────────────────────────────────────────────────────────┐
│               DETERMINISTIC WORKFLOW DISPATCHER (STDLIB)               │
├────────────────────────────────────────────────────────────────────────┤
│ 1. WorkflowDAG:                                                        │
│    - Extrae el bloque JSON del workflow Markdown.                      │
│    - Detecta ciclos mediante el Algoritmo de Kahn (orden topológico).  │
│    - Computa la "Frontera Paralela": Nodos con in-degree == 0.         │
├────────────────────────────────────────────────────────────────────────┤
│ 2. ContractValidator:                                                  │
│    - Valida contratos tipados H1 a H5.                                 │
│    - Verifica la presencia obligatoria de las 6 Exit Conditions en H2. │
│    - Verifica baseline scores >= 0.85 en H3 y desviaciones vacías en H5│
├────────────────────────────────────────────────────────────────────────┤
│ 3. HarnessEmitter:                                                     │
│    - Modo Antigravity: Genera el payload atómico invoke_subagent con   │
│      el array Subagents: [...] completo.                               │
│    - Modo Claude Code: Genera script shell para worktrees aislados     │
│      en .claude/worktrees/ con symlinks y claude --agent headless.     │
└────────────────────────────────────────────────────────────────────────┘
```

El script extrae atómicamente la frontera paralela (`design-agents` y `engineer-prompts` en `team-development.md`), calcula que ambas tienen `in-degree == 0` tras aprobar `manifest-gate`, e inyecta la llamada multi-agente por lotes sin ninguna incertidumbre estocástica.

---

## 6. Plan de Acción Técnico para `agentic-config-hub`

1. **Desbloqueo de Herramientas en Orquestadores (`agents/*.md`)**:
   Actualizar el frontmatter de `cs-project-planner.md` y `cs-agentic-system-architect.md` autorizando formalmente `[invoke_subagent, define_subagent]`.
2. **Esquema Canónico en Workflows (`workflows/*.md`)**:
   Completar los bloques JSON de `team-development.md` y demás flujos con campos `agent`, `agent_ref`, `concurrency_group`, `join: "all"`, `inputs` y `outputs`.
3. **Despliegue del Despachador Determinista**:
   Incorporar `scripts/workflow_runner.py` (basado en `deterministic_workflow_dispatcher.py`) para que ningún harness dependa de la interpretación estocástica de un LLM para calcular la concurrencia.
4. **Hardening de Configuración por Familia de Modelos**:
   - **Para Gemini 3.8 Flash / 3.1 Pro**: `thinking_level: HIGH`, `temperature: 1.0`, preservación estricta de `thought_signature` en `parts[0]`.
   - **Para Gemini Flash 1.5 / 2.0 (budget=0)**: `temperature: 0.0`, `mode="ANY"`, `automatic_function_calling=False` y few-shot multipart in-context.
   - **Para Claude 3.7 Sonnet con Thinking**: `tool_choice: "auto"`, `temperature: 1.0`, `<tool_calling_mandate>` estricto.
   - **Para Claude 3.5 Haiku**: `temperature: 0.0`, `tool_choice: {"type": "any", "disable_parallel_tool_use": false}`, few-shot en mensajes sintéticos y aislamiento por git worktrees.
