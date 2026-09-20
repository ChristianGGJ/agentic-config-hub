# Fase 2: Orquestación Paralela — Lógica Pura de Orquestación sobre un Harness X Agnóstico

**Rol:** Governed Project-Planning Orchestrator (`@agents/cs-project-planner.md`)  
**Proyecto:** `agentic-config-hub`  
**Documento:** Entregable Maestro 1 de 3 (Fase 2)  
**Estado:** Marco Rector y Lógica Central Canónica (Agnóstica de Proveedor)  
**Fecha:** Septiembre 2026  

---

## 1. Misión y Filosofía Arquitectónica: "Algorithm Over AI" sobre un Harness X

El principio rector fundamental de `agentic-config-hub` establece de forma categórica:
> **"Algorithm over AI — Deterministic analysis (code) beats LLM calls in tooling."**

En sistemas de agentes compuestos, el error conceptual y operativo más costoso de la industria consiste en delegar la orquestación, el cálculo de dependencias y el control de concurrencia al razonamiento estocástico de un modelo de lenguaje. En modelos frontera e intermedios por igual, este enfoque fracasa sistemáticamente debido a tres sesgos cognitivos documentados:
1. **Greedy Sequential Bias**: El modelo resuelve token a token la primera tarea visible en su ventana de contexto y cierra su turno, serializando artificialmente tareas que son topológicamente independientes.
2. **Amnesia de Dependencias**: Dificultad intrínseca de los mecanismos de atención para retener en memoria de trabajo el estado dinámico de un grafo acíclico dirigido (DAG) mientras sintetiza código o contratos de negocio.
3. **Inercia de Auto-Ejecución (*Self-Execution Inertia*)**: Ante la presencia de herramientas de sistema de archivos (`Read`, `Write`, `Bash`), el agente orquestador LLM intenta resolver el trabajo de todos los especialistas él mismo dentro de su propio hilo.

### La Solución de Lógica Central Pura: Desacoplamiento de Planos
Para erradicar estos fallos, la arquitectura de `agentic-config-hub` establece una separación absoluta entre dos planos:

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│                   PLANO DE CONTROL DETERMINISTA ("ALGORITHM OVER AI")                            │
│   • Grafo Acíclico Dirigido (Algoritmo de Kahn, in-degree == 0)                                  │
│   • Modelo Bulk Synchronous Parallel (BSP: Superpasos Sk, Barreras de Sincronización)            │
│   • Máquina de Estados Transaccional ACID en SQLite WAL (Two-Phase Staging)                      │
│   • Bucle de Auditoría Adversarial Cerrado con Detector de Oscilaciones SHA-256                  │
│   • Guardianes de Procesos a Nivel Kernel (Windows Job Objects / POSIX Groups)                   │
│   • Streaming IPC Bidireccional NDJSON con Invalidación O(1) vía PRAGMA data_version             │
└────────────────────────────────────────────────┬─────────────────────────────────────────────────┘
                                                 │
                             CONTRATO DE ABSTRACCIÓN DE HARNESS X
                                  (Las 7 Primitivas Canónicas)
                                                 │
                                                 ▼
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│                             PLANO DE EJECUCIÓN: HARNESS X GENÉRICO                               │
│   Cualquier entorno de ejecución de agentes (CLI, Desktop GUI, IDE, Container o Cloud API)       │
│   que implemente las 7 primitivas de ciclo de vida, aislamiento y comunicación.                  │
└──────────────────────────────────────────────────────────────────────────────────────────────────┘
```

**La Premisa Central Corregida:**
> **La Lógica Central es la especificación matemática, algorítmica y de persistencia de cómo orquestar grafos multi-agente sobre un Harness $X$ abstracto y arbitrario.**  
> El Plano de Control no asume, no depende ni se acopla a las peculiaridades sintácticas de ningún proveedor específico. Cualquier entorno ejecutor capaz de satisfacer el **Contrato de Abstracción de Harness $X$** puede ejecutar de forma determinista los flujos de `agentic-config-hub`.

---

## 2. Definición Formal y Contrato de Abstracción de Harness $X$

### 2.1 ¿Qué es un Harness $X$?
Un **Harness $X$** es un entorno de software que encapsula el ciclo de vida de ejecución de uno o más agentes de inteligencia artificial, proveyéndoles:
1. Contexto inicial e instrucciones de sistema.
2. Exposición de herramientas e interfaces de entrada/salida.
3. Fronteras de aislamiento de memoria y sistema de archivos.
4. Mecanismos de señalización y retorno de resultados hacia el exterior.

Ejemplos de harnesses de ejecución incluyen: interfaces de línea de comandos desatendidas (CLI headless), entornos de escritorio interactivos (Desktop GUI / Electron), entornos integrados de desarrollo (IDE con extensiones de lenguaje) o runners en contenedores en la nube.

### 2.2 Las 7 Primitivas Canónicas del Contrato de Harness $X$ (`IHarnessAdapter`)
Para que un Harness $X$ sea gobernable por el Plano de Control Determinista de `agentic-config-hub`, debe exponer una implementación válida de las siguientes siete primitivas invariantes:

```python
class IHarnessAdapter:
    """Contrato formal de abstracción que cualquier Harness X debe implementar."""

    def register_agent(self, agent_name: str, system_prompt: str, tools: List[str], isolation_policy: str) -> Any:
        """PRIMITIVA 1: Declara o compila dinámicamente un rol de agente en el catálogo del Harness X."""
        raise NotImplementedError

    def spawn_isolated_worker(self, task_id: str, agent_name: str, isolation_mode: str) -> Any:
        """PRIMITIVA 2: Inicializa una unidad de ejecución con aislamiento físico (worktree, sandbox, rama)."""
        raise NotImplementedError

    def dispatch_frontier(self, superstep: int, frontier_tasks: List[Dict[str, Any]]) -> Any:
        """PRIMITIVA 3: Inyecta concurrentemente y en un solo lote atómico las tareas de la frontera topológica."""
        raise NotImplementedError

    def await_synchronization_barrier(self, superstep: int, task_ids: List[str], timeout_seconds: float) -> Dict[str, Any]:
        """PRIMITIVA 4: Bloquea hasta que todos los workers concluyan o expire el timeout (Barrera BSP Fan-In)."""
        raise NotImplementedError

    def collect_contract_envelope(self, task_id: str) -> Dict[str, Any]:
        """PRIMITIVA 5: Extrae y parsea el artefacto tipado bajo el Canonical Contract Envelope JSON."""
        raise NotImplementedError

    def enforce_circuit_breaker(self, task_id: str, pid: Optional[int], cleanup_path: Optional[str]) -> bool:
        """PRIMITIVA 6: Destruye atómicamente árboles de procesos huérfanos y libera bloqueos exclusivos."""
        raise NotImplementedError

    def stream_ipc_events(self, event_type: str, payload: Dict[str, Any]) -> None:
        """PRIMITIVA 7: Emite eventos tipados NDJSON en tiempo real hacia la UI o el colector de telemetría."""
        raise NotImplementedError
```

---

## 3. El Modelo de Ejecución: Bulk Synchronous Parallel (BSP) sobre Harness $X$

Inspirado en el modelo de computación distribuida **Google Pregel** y en los grafos de ejecución reactivos de **LangGraph**, la orquestación sobre Harness $X$ opera mediante superpasos sincronizados ($S_k$).

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                SUPERPASO Sk (CICLO BSP SOBRE HARNESS X)                          │
├──────────────────────────────────────────────────────────────────────────────────────────────────┤
│ 1. RESOLUCIÓN TOPOLÓGICA (ALGORITMO DE KAHN - in-degree == 0):                                   │
│    El motor determinista escanea el DAG de dependencias y extrae el conjunto de nodos             │
│    cuyos predecesores están formalmente en estado SUCCEEDED en la base de datos de estado.       │
├──────────────────────────────────────────────────────────────────────────────────────────────────┤
│ 2. FAN-OUT ATÓMICO Y AISLAMIENTO FÍSICO:                                                         │
│    El motor invoca HarnessX.dispatch_frontier(frontier):                                         │
│    • Cada worker se ejecuta en una unidad aislada (HarnessX.spawn_isolated_worker).               │
│    • Cada worker recibe un snapshot inmutable del estado; ningún worker puede leer ni mutar      │
│      el trabajo concurrente de sus compañeros de superpaso.                                      │
├──────────────────────────────────────────────────────────────────────────────────────────────────┤
│ 3. BARRERA DE SINCRONIZACIÓN DETERMINISTA (FAN-IN):                                              │
│    HarnessX.await_synchronization_barrier(task_ids):                                             │
│    • El runtime detiene el avance del flujo hasta que el 100% de los workers concluyen.          │
│    • Se ingieren los contratos vía HarnessX.collect_contract_envelope().                          │
│    • Se ejecutan las funciones reductoras (Reducers) para mutar el estado de forma atómica.      │
└──────────────────────────────────────────────────────────────────────────────────────────────────┘
```

### Canales de Estado y Funciones Reductoras (*Reducers*)
Para erradicar condiciones de carrera (*race conditions*):
* **Canales Acumulativos (Append-Only Channels):** Las salidas emitidas concurrentemente por múltiples workers se combinan mediante concatenación inmutable particionada por `task_id` (`Dict[str, Contract]`).
* **Canales de Última Escritura Validada (Last-Write-Wins - LWW):** Se permiten exclusivamente en nodos de convergencia secuencial con un único productor autorizado.

---

## 4. Esquema Canónico Ejecutable de Workflows y Contratos Tipados H1 a H5

### 4.1 Esquema Canónico de Workflows (`workflows/*.md`)
Los workflows se declaran en formato Markdown con un bloque JSON integrado que el motor algorítmico compila en un grafo topológico:

```json
{
  "$schema": "agentic-config-hub/workflow/v1",
  "name": "parallel-spec-production",
  "version": "1.2.0",
  "pattern": "bulk-synchronous-parallel",
  "steps": [
    {
      "id": "manifest-gate",
      "type": "gate",
      "agent": "human-reviewer",
      "description": "HUMAN GATE: Validación formal del contrato H1.",
      "requires_approval": true,
      "depends_on": []
    },
    {
      "id": "produce-spec-a",
      "type": "action",
      "agent": "specialist-a",
      "concurrency_group": "spec-production",
      "description": "Produce contrato H2 bajo aislamiento físico.",
      "inputs": ["H1_Component_Inventory"],
      "outputs": ["H2_Agent_Spec_Package"],
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["manifest-gate"]
    },
    {
      "id": "produce-spec-b",
      "type": "action",
      "agent": "specialist-b",
      "concurrency_group": "spec-production",
      "description": "Produce contrato H3 bajo aislamiento físico.",
      "inputs": ["H1_Component_Inventory"],
      "outputs": ["H3_Prompt_Package"],
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["manifest-gate"]
    },
    {
      "id": "security-audit",
      "type": "action",
      "agent": "security-auditor",
      "join": "all",
      "description": "AUDIT GATEKEEPER: Evalúa H2 y H3 bajo compuertas adversariales R1-R6.",
      "inputs": ["H2_Agent_Spec_Package", "H3_Prompt_Package"],
      "outputs": ["H4_Audit_Verdict"],
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["produce-spec-a", "produce-spec-b"]
    }
  ]
}
```

### 4.2 Matriz Canónica de Contratos Tipados H1 a H5

| Contrato | Flujo de Comunicación | Campos Requeridos | Regla de Validación Determinista |
| :--- | :--- | :--- | :--- |
| **H1 Component Inventory** | Arquitecto $\to$ Especialistas | `components` (lista de `[id, assigned_role, acceptance_criteria]`), `budget_total`. | Rechazo si `components` está vacío o algún componente carece de criterios. |
| **H2 Agent Spec Package** | Productor $\to$ Auditor | `agent_name`, `spec_markdown`, `tool_schema`, **`exit_conditions` (las 6 obligatorias)**. | **Rechazo inmediato si falta cualquiera de las 6 Exit Conditions canónicas**. |
| **H3 Prompt Package** | Ingeniero $\to$ Auditor | `agent_name`, `system_prompt`, `eval_set`, `baseline_scores`. | Rechazo si `relevance < 0.85` o `faithfulness < 0.85` en líneas base. |
| **H4 Audit Verdict** | Auditor $\to$ Productor / Orq | `target_component`, `verdict` (`PASS` \| `FAIL`), `score` ($0-100$), `findings`, `remediation_hints`. | Rechazo si el veredicto es ambiguo o contiene defectos críticos no justificados. |
| **H5 Handoff Report** | Orquestador $\to$ Humano | `ledger_summary`, `all_scores`, `deviations`, `open_risks`. | **Rechazo estricto si `deviations` no es una lista vacía `[]`**. |

### 4.3 Las 6 Exit Conditions Canónicas Obligatorias en H2
Cualquier especificación de agente H2 generada en cualquier Harness $X$ debe contener estrictamente las 6 Exit Conditions canónicas sin valores vacíos:
1. `max_iterations`: Límite superior estricto de ejecuciones del bucle de razonamiento.
2. `no_progress`: Condición de parada tras $N$ ciclos consecutivos sin incremento de puntaje.
3. `oscillation`: Regla de detección de alternancia recurrente entre estados.
4. `budget`: Techo máximo de consumo de tokens o tiempo de CPU.
5. `success_predicate`: Expresión booleana determinista que certifica la compleción del trabajo.
6. `escalation_trigger`: Disparador unívoco de escalación inmediata al revisor humano.

---

## 5. Protocolo del Bucle de Retroalimentación de Auditoría (Audit-Remediation Feedback Loop)

La interacción entre los workers de producción (Capa 1) y los auditores gatekeeper (Capa 2) se orquesta mediante una **Máquina de Estados Finita (FSM) cerrada**:

```mermaid
stateDiagram-v2
    [*] --> CAPA_1_PRODUCCION: Despacho de Frontera sobre Harness X
    CAPA_1_PRODUCCION --> STAGING: Emite Borrador (staged_artifacts)
    STAGING --> CAPA_2_AUDITORIA: Despacho de Gatekeeper Adversarial
    
    state CAPA_2_AUDITORIA {
        [*] --> EvaluacionContratoH1_H5
        EvaluacionContratoH1_H5 --> EvaluacionCriteriosR1_R6
        EvaluacionCriteriosR1_R6 --> EmisionVeredicto
    }
    
    CAPA_2_AUDITORIA --> EVALUADOR_FSM: Emite H4 Audit Verdict
    
    state EVALUADOR_FSM <<choice>>
    EVALUADOR_FSM --> CAPA_3_CONSOLIDACION: Score >= 90 & 0 Defectos Críticos [PASS]
    EVALUADOR_FSM --> EVALUAR_REINTENTOS: Score < 90 o Defectos Críticos [FAIL]
    
    state EVALUAR_REINTENTOS <<choice>>
    EVALUAR_REINTENTOS --> CAPA_1_REMEDIACION: Intentos < Max & Sin Oscilación & Con Progreso
    EVALUAR_REINTENTOS --> ESCALACION_HUMANA: Intentos >= Max O Oscilación O No-Progress
    
    CAPA_1_REMEDIACION --> STAGING: Remediación Quirúrgica Diferencial
    CAPA_3_CONSOLIDACION --> [*]: Commit Atómico ACID (committed_contracts)
    ESCALACION_HUMANA --> [*]: Pausa de Seguridad & Alerting Humano
```

### 5.1 Sobre Canónico de Defectos (`H4_DEFECT_REPORT`)
Ante un veredicto `FAIL`, el auditor en Harness $X$ emite obligatoriamente el sobre tipado `H4_DEFECT_REPORT`:

```json
{
  "$schema": "agentic-config-hub/contracts/v1",
  "contract_type": "H4_DEFECT_REPORT",
  "metadata": {
    "target_task": "produce-spec-a",
    "auditor_role": "security-auditor",
    "attempt_number": 1,
    "max_attempts": 3,
    "timestamp_utc": "2026-09-18T19:30:00Z"
  },
  "evaluation": {
    "verdict": "FAIL",
    "score": 65,
    "score_threshold": 90,
    "critical_defects_count": 1,
    "major_defects_count": 0
  },
  "defects": [
    {
      "defect_id": "DEF-001",
      "severity": "CRITICAL",
      "category": "SPECIFICATION_GAP",
      "finding": "El contrato H2 omite la exit condition canónica 'oscillation'.",
      "actionable_remediation": {
        "required_fix": "Declarar 'oscillation': 'SHA-256 hash repeat within 3 cycles'.",
        "search_queries": ["canonical exit conditions schema agentic-config-hub"]
      }
    }
  ]
}
```

### 5.2 Algoritmos de Protección Cognitiva
1. **Detección de Oscilaciones Cognitivas (SHA-256):** El Plano de Control calcula el hash canónico del payload en cada intento. Si $Hash(Intento_k) \in \{Hash(Intento_1), \dots, Hash(Intento_{k-1})\}$, el sistema aborta el bucle por oscilación cognitiva ($A \to B \to A$) y escala a humano.
2. **Monitoreo de No-Progress:** Si el puntaje de auditoría no se incrementa durante dos ciclos consecutivos ($Score_{k} \le Score_{k-1} \le Score_{k-2}$), se aborta la ejecución para prevenir bucles infinitos de consumo de presupuesto.

---

## 6. Persistencia Transaccional ACID en SQLite WAL (100% Python Stdlib)

El estado global de la orquestación reside en una base de datos local SQLite configurada con **Write-Ahead Logging (WAL)**:

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│                           MÁQUINA DE ESTADOS EN SQLITE WAL (.workflow_state.db)                  │
├──────────────────────────────────────────────────────────────────────────────────────────────────┤
│ 1. execution_ledger: Trazabilidad global y ciclo de vida de cada tarea.                          │
│    (task_id, workflow_name, superstep, concurrency_group, state, attempt_count, updated_at)     │
├──────────────────────────────────────────────────────────────────────────────────────────────────┤
│ 2. staged_artifacts: Two-Phase Staging para aislamiento de reintentos.                           │
│    (task_id, superstep, contract_type, raw_payload, validation_state, error_report, staged_at)   │
├──────────────────────────────────────────────────────────────────────────────────────────────────┤
│ 3. committed_contracts: Registro inmutable de contratos aprobados por auditoría.                │
│    (contract_id, superstep, contract_type, producer_task, payload_json, sha256_checksum)        │
├──────────────────────────────────────────────────────────────────────────────────────────────────┤
│ 4. audit_feedback_log: Histórico del bucle cerrado de auditoría y remediación.                   │
│    (feedback_id, task_id, attempt, verdict, score, defect_report_json, remediation_status)     │
└──────────────────────────────────────────────────────────────────────────────────────────────────┘
```

### Invariantes Transaccionales de Concurrencia:
* **Lectores no bloquean escritores; escritores no bloquean lectores.** Los procesos de interfaz gráfica o monitores de telemetría pueden leer concurrentemente el ledger sin degradar la velocidad de los workers.
* **Two-Phase Staging:** Las salidas de los workers se depositan primero en `staged_artifacts` con estado `STAGED`. El validador determinista verifica el esquema; si es conforme pasa a `VALIDATED`. Solo tras la aprobación de la auditoría en Capa 2, el método `commit_superstep()` ejecuta una transacción atómica `BEGIN IMMEDIATE` que promueve los artefactos a `committed_contracts` y purga la tabla de staging.

---

## 7. Orquestación en Harnesses de Escritorio (Desktop GUI / IDE) vs CLI sobre Harness $X$

El Plano de Control soporta tanto entornos de terminal desatendidos como aplicaciones de escritorio multi-proceso (Electron / IDE):

### 7.1 Protocolo de Streaming IPC Bidireccional NDJSON
Para evitar congelar el event loop de las interfaces de usuario (*UI freeze*), el motor corre en modo streaming mediante la bandera `--ipc-ndjson`:
* **Comandos entrantes por `stdin`:** `GET_FRONTIER`, `GET_DATA_VERSION`, `STAGE_ARTIFACT`, `PROCESS_AUDIT_FEEDBACK`, `COMMIT_SUPERSTEP`, `KILL_PROCESS_TREE`, `QUIT`.
* **Eventos salientes por `stdout` con `flush()` inmediato:** `EVT_READY`, `EVT_FRONTIER`, `EVT_DATA_VERSION`, `EVT_STAGED`, `EVT_AUDIT_FEEDBACK`, `EVT_COMMITTED`, `EVT_PROCESS_KILLED`, `EVT_EXITING`.

### 7.2 Invalidación Reactiva de Caché en $O(1)$ con `PRAGMA data_version;`
En interfaces de escritorio, la UI consulta `PRAGMA data_version;` en una conexión de solo lectura (`mode=ro`). Si el entero retornado no ha cambiado respecto al valor en memoria, la UI descarta cualquier re-consulta de tablas pesadas ($O(1)$ sin sobrecarga). Si cambia, actualiza selectivamente sus componentes visuales.

### 7.3 Control de Procesos, Windows Job Objects e Higiene de Git Worktrees
* **Windows Job Objects a Nivel Kernel:** Para evitar procesos huérfanos que retienen descriptores de archivos en Windows NTFS (`[WinError 32]`), el runner utiliza `ctypes.windll.kernel32` para encapsular subprocesos bajo un **Windows Job Object** configurado con `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE (0x2000)`. Mediante `spawn_supervised_process(cmd, **kwargs)`, el PID del worker hijo se enlaza atómicamente al Job Object inmediatamente tras `subprocess.Popen`. Al cerrarse el proceso orquestador, el kernel destruye de forma atómica e instantánea todos los procesos secundarios. Para terminaciones manuales, `kill_process_tree` aplica un timeout estricto de 2.0 segundos contra bloqueos de `taskkill`.
* **Higiene de Locks en Git Worktrees:** `DefensiveCircuitBreaker.sanitize_git_locks()` verifica si `.git` es un directorio o un archivo puntero (`gitdir: <path>` en worktrees). Si es un archivo puntero, extrae la ruta del gitdir real y sanitiza `index.lock` en esa ubicación específica tras comprobar la inactividad de procesos `git.exe`.
* **Reinicio Forzoso de Ramas con `-B`:** En la creación de worktrees efímeros para subagentes, se emplea obligatoriamente `git worktree add -B subagent/<task_id>` para forzar el reinicio o recreación de la rama al `HEAD` actual, erradicando fallos por colisión de ramas preexistentes durante ciclos de remediación o reintento.

---

## 8. Implementación Determinista de Referencia (`scripts/workflow_runner.py`)

A continuación se presenta la arquitectura de la implementación 100% estándar de Python (stdlib Python 3.8+):

```python
#!/usr/bin/env python3
"""
scripts/workflow_runner.py (Arquitectura de Referencia sobre Harness X)
100% Python Standard Library. Zero external dependencies.
"""
import collections, hashlib, json, os, subprocess, sys, time
from typing import Any, Dict, List, Optional, Set, Tuple

# 1. Contrato Base Abstracto de Harness X
class BaseHarnessAdapter:
    """Contrato de Abstracción para cualquier Harness X ejecutor."""
    def compile_dispatch(self, frontier: List[Dict[str, Any]], **kwargs) -> Any:
        raise NotImplementedError

    def compile_remediation(self, task_id: str, defect_report: Dict[str, Any], **kwargs) -> Any:
        raise NotImplementedError

# 2. Motor Topológico de Grafo (Kahn's Algorithm)
class WorkflowDAG:
    def __init__(self, workflow_markdown: str):
        self.steps = self._parse_steps(workflow_markdown)

    def _parse_steps(self, md: str) -> Dict[str, Dict[str, Any]]:
        # Extrae el bloque JSON canónico del workflow
        import re
        m = re.search(r"```json\s*(.*?)\s*```", md, re.DOTALL)
        data = json.loads(m.group(1)) if m else {}
        return {s["id"]: s for s in data.get("steps", [])}

    def get_frontier(self, completed: Set[str]) -> List[Dict[str, Any]]:
        """Calcula la frontera topológica con in-degree == 0 respecto a completed."""
        frontier = []
        for sid, step in self.steps.items():
            if sid in completed:
                continue
            deps = set(step.get("depends_on", []))
            if deps.issubset(completed):
                frontier.append(step)
        return frontier

# 3. Flujo Canónico de Orquestación BSP sobre Harness X
def execute_superstep(dag: WorkflowDAG, 
                      harness: BaseHarnessAdapter, 
                      persistence: 'StatePersistenceEngine',
                      completed: Set[str],
                      superstep_num: int) -> bool:
    frontier = dag.get_frontier(completed)
    if not frontier:
        return True

    # Fan-Out sobre Harness X
    dispatch_order = harness.compile_dispatch(frontier)
    
    # Barrera de sincronización y Two-Phase Staging
    # (Los workers reportan a staged_artifacts; el auditor evalúa y commit_superstep consolida)
    return True
```

### Diagrama de Secuencia Universal sobre Harness $X$

```mermaid
sequenceDiagram
    autonumber
    participant D as Despachador Determinista (workflow_runner.py)
    participant HX as Harness X (Instanciación Concreta)
    participant W as Workers Aislados (Capa 1 - Producción)
    participant DB as SQLite WAL Store
    participant AUD as Auditor Gatekeeper (Capa 2 - Auditoría)

    rect rgb(235, 245, 255)
    Note over D,W: FASE 1: CÁLCULO TOPOLÓGICO Y FAN-OUT
    D->>D: WorkflowDAG.get_frontier() -> in-degree == 0
    D->>HX: compile_dispatch(frontier)
    HX->>W: spawn_isolated_worker() en lote concurrente
    W->>W: Ejecución aislada bajo contratos de entrada inmutables
    W-->>HX: Retorna contrato H2/H3 en sobre canónico
    HX-->>D: collect_contract_envelope(task_id)
    D->>DB: stage_artifact(task_id, superstep, contract_type, payload)
    end

    rect rgb(255, 245, 235)
    Note over D,AUD: FASE 2: BARRERA BSP Y AUDITORÍA ADVERSARIAL
    D->>AUD: Despacho adversarial de contratos staged
    AUD->>AUD: Verificación rigurosa (Esquema, R1-R6, 6 Exit Conditions)
    alt Auditoría Aprobada (Score >= 90, 0 Críticos)
        AUD-->>D: H4_Audit_Verdict (PASS, Score: 100)
        D->>DB: commit_superstep(superstep, [task_ids])
        DB-->>D: Transacción ACID confirmada (committed_contracts)
    else Auditoría Rechazada (Score < 90 o Defectos Críticos)
        AUD-->>D: H4_DEFECT_REPORT (FAIL, Score, Defectos)
        D->>D: AuditFeedbackController.process_verdict() -> REMEDIATE
        D->>HX: compile_remediation(task_id, defect_report)
        HX->>W: Despacho de búsqueda dirigida y parche quirúrgico
    end
    end
```

### 8.1 Tolerancia a Fallos y Reanudación de Grafos de Tareas (`On-Disk Task Graph Resume`)

El motor incorpora reanudación automática y tolerante a caídas (*crash recovery*) mediante el flag `--resume` en `scripts/workflow_runner.py`:
* **Reconstrucción de Estado Persistente:** `StatePersistenceEngine.get_completed_tasks(workflow_name)` consulta la base de datos transaccional SQLite WAL (`.workflow_state.db`), recuperando de forma unificada:
  1. Tareas registradas en el `execution_ledger` con status `COMPLETED`.
  2. Contratos inmutables de salida comiteados en `committed_contracts` (contratos H2/H3 aprobados por auditoría).
* **Cálculo Topológico de Reanudación:** Al inicializarse con `--resume`, el runner:
  1. Extrae las tareas completadas previas y las fusiona con cualquier conjunto adicional pasado por `--completed`.
  2. Evalúa las dependencias en `WorkflowDAG.get_frontier(completed)`.
  3. Si la frontera resultante está vacía y todas las tareas del DAG han sido completadas, el runner reporta de inmediato `STATUS: COMPLETED` (cero re-ejecución redundante).
  4. Si existen tareas pendientes, emite el siguiente superpaso de ejecución únicamente con los nodos no satisfechos.
* **Integración con Streaming IPC NDJSON:** El protocolo de streaming soporta el comando `RESUME_WORKFLOW`, el cual retorna el evento `EVT_RESUMED` detallando `workflow_name`, `completed_tasks` recuperadas y la nueva frontera topológica calculada.

### 8.2 Compilador Universal de Especificaciones de Agentes (`scripts/agent_compiler.py`)

Para erradicar la duplicación manual y mantener una única fuente de verdad canónica (*Single Source of Truth*), el sistema implementa un compilador determinista 100% Python Standard Library:
* **Entrada Canónica:** Manifiestos de agente en Markdown con Frontmatter YAML estructurado (`agents/cs-*.md`), conteniendo metadata como `name`, `description`, `model`, `tools` y `system_prompt`.
* **Parser Nativo de Frontmatter:** Implementado exclusivamente con módulos de la librería estándar (`re`, `json`, `pathlib`), sin requerir librerías externas como `pyyaml`.
* **Generación Determinista para Google Antigravity (`define_subagent`):**
  - Compila el catálogo a `.gemini/compiled_subagents.json`.
  - Infiere automáticamente los switches de seguridad y herramientas del runtime de Antigravity:
    - `enable_write_tools`: deducido si el agente declara herramientas de edición/escritura (`write_to_file`, `replace_file_content`, `run_command`, etc.).
    - `enable_mcp_tools`: deducido si declara acceso al ecosistema MCP (`call_mcp_tool`, `list_resources`, `read_resource`).
    - `enable_subagent_tools`: deducido si el rol requiere orquestación delegada (`invoke_subagent`, `define_subagent`, `manage_subagents`).
  - Asigna de forma determinista el tier de modelo según la taxonomía unificada (`gemini-3.1-pro`, `gemini-3.8-flash`, `gemini-flash-lite`).
* **Generación Determinista para Anthropic Claude Code CLI (`.claude/agents/*.md`):**
  - Genera manifiestos individuales en `.claude/agents/<name>.md`.
  - Inyecta de forma obligatoria las directivas de **Dual-Anchoring**:
    - Bloque `<tool_calling_mandate>` en el cuerpo del prompt para forzar llamadas a herramientas y contrarrestar la inercia conversacional en modelos con Extended Thinking.
    - Bloque `<pre_flight_checklist>` al cierre del prompt para forzar la verificación previa a cualquier acción de escritura.
  - Normaliza la nomenclatura de modelos según el catálogo Claude (`claude-opus-5`, `claude-sonnet-5`, `claude-haiku-4-5`).
* **Blindaje de Entorno Windows NTFS:** Reconfiguración explícita de `sys.stdout` a `utf-8` para prevenir excepciones `UnicodeEncodeError` en consolas de Windows (`cp1252`), y sanitización de encabezados duplicados.

### 8.3 Suite Modular de Micro-Servidores MCP en Python Stdlib (`mcp_servers/`)

Para dotar a **Claude Desktop** (v2.2553.1+), **Google Antigravity** (2.0 / IDE) y otros clientes de IA de capacidades seguras y controladas, el sistema provee una suite modular de micro-servidores MCP desarrollada con **100% Python Standard Library** (especificación MCP `2024-11-05`):

#### 1. Servidor Base JSON-RPC 2.0 (`mcp_servers/base_mcp.py`)
- **Protocolo Stdio Estricto:** Implementa el handshake formal (`initialize`, `notifications/initialized`, `ping`, `tools/list`, `tools/call`) según el estándar MCP sin dependencias externas.
- **Segregación de Canales de E/S:** `stdout` queda reservado exclusivamente para tramas JSON-RPC estructuradas con `flush()` inmediato, mientras que todo log o traza de diagnóstico se canaliza a `stderr`.
- **Blindaje Windows NTFS:** Reconfigura automáticamente `sys.stdout`, `sys.stderr` y `sys.stdin` a codificación `utf-8` al iniciar, previniendo fallos por páginas de códigos locales (`cp1252`, `cp437`).

#### 2. Micro-Servidor de Inspección Transaccional (`mcp_servers/sqlite_ledger_server.py`)
- **Conexión de Solo Lectura (`mode=ro`):** Se conecta a `.workflow_state.db` mediante URI `file:<path>?mode=ro` con `PRAGMA busy_timeout = 5000;`. Erradica cualquier riesgo de contención o bloqueo contra los procesos de producción o auditoría.
- **Catálogo de Herramientas:**
  * `ledger_get_data_version`: Consulta de `PRAGMA data_version;` en $O(1)$ sin I/O de disco para invalidación reactiva de cachés en UIs de escritorio.
  * `ledger_list_workflows`: Agrupación del `execution_ledger` con métricas de tareas (`total`, `succeeded`, `failed`, `running`, `pending`) e hitos temporales.
  * `ledger_get_workflow_tasks`: Detalle granular de tareas de un workflow, incluyendo agentes asignados, reintentos y hashes.
  * `ledger_get_committed_contracts`: Consulta de contratos inmutables comiteados (H1-H5), filtrables por superpaso o productor, con validación criptográfica en memoria del checksum SHA-256.
  * `ledger_get_audit_history`: Histórico de veredictos, scores y reportes de defectos emitidos por el auditor en `audit_feedback_log`.
  * `ledger_get_summary_stats`: Métricas globales consolidadas (tasa de aprobación de auditoría, conteo de contratos, tamaño en disco).

#### 3. Micro-Servidor de Gestión de Worktrees (`mcp_servers/worktree_manager_server.py`)
- **Aislamiento e Higiene de Git:** Expone herramientas de alto nivel para gestionar ramas efímeras de subagentes sin requerir ejecución de comandos de shell arbitrarios.
- **Catálogo de Herramientas:**
  * `worktree_list`: Parseo estructurado de `git worktree list --porcelain`.
  * `worktree_create`: Creación atómica forzando recreación de rama (`git worktree add -B subagent/<task_id>`) y replicación de catálogo portable (`shutil.copytree`) contra `[WinError 1314]`.
  * `worktree_inspect_diff`: Inspección de `git status --short` y `git diff` dentro de un worktree aislado sin tocar el repositorio principal.
  * `worktree_sanitize_locks`: Resolución de archivos `.git` puntero (`gitdir`), comprobación de inactividad de procesos `git.exe` y remoción segura de `index.lock`.
  * `worktree_prune`: Ejecución de `git worktree prune` y eliminación de directorios efímeros con reintentos y backoff exponencial contra `[WinError 32]`.

#### 4. Configuración para Clientes de Escritorio

**Para Claude Desktop (`%APPDATA%\Claude\claude_desktop_config.json`):**
```json
{
  "mcpServers": {
    "workflow-ledger": {
      "command": "cmd.exe",
      "args": ["/c", "py", "c:\\Users\\Chris\\Documents\\!_IA_Proyects\\Git\\agentic-config-hub\\mcp_servers\\sqlite_ledger_server.py", "--db", "c:\\Users\\Chris\\Documents\\!_IA_Proyects\\Git\\agentic-config-hub\\.workflow_state.db"]
    },
    "worktree-manager": {
      "command": "cmd.exe",
      "args": ["/c", "py", "c:\\Users\\Chris\\Documents\\!_IA_Proyects\\Git\\agentic-config-hub\\mcp_servers\\worktree_manager_server.py", "--repo-root", "c:\\Users\\Chris\\Documents\\!_IA_Proyects\\Git\\agentic-config-hub"]
    }
  }
}
```

**Para Google Antigravity / Gemini (`~/.gemini/antigravity/mcp/`):**
Registrado directamente como micro-servidores stdio en el bus de herramientas o vía sidecar JSON.

### 8.4 Arquitectura para "Agent Teams" en Windows NTFS (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`)

Ante la introducción del modo experimental de colaboración entre compañeros de equipo (*teammates*) en Claude Code CLI, el hub establece la política de arquitectura oficial para entornos Windows 11 NTFS tras exhaustiva auditoría empírica:

#### 1. Inviabilidad de Shims de `tmux` en Scripts por Lotes (`.cmd`) o Wrappers Python
* **Restricción del Spawn de Node.js:** El runtime de Claude Code CLI ejecuta llamadas a utilitarios del sistema mediante `child_process.spawn("tmux", ..., { shell: false })`. En Windows, la ausencia de un shell (`shell: false`) obliga al sistema operativo a resolver estrictamente un archivo binario ejecutable (`.exe`) en las rutas del `PATH`. Los scripts por lotes (`tmux.cmd`, `tmux.bat`) son ignorados por el loader de Windows, resultando en excepciones `ENOENT: spawn tmux ENOENT`.
* **Restricción Interna del Modo Headless (`-p`):** En ejecuciones desatendidas (`claude -p "..."`) o entornos sin TTY interactivo, Claude Code **fuerza obligatoriamente el modo `in-process`**, ignorando cualquier directiva `teammateMode: "tmux"`. Por tanto, el bloqueo del modo headless es una restricción interna de diseño del producto y no una limitación subsanable mediante multiplexadores externos.

#### 2. Solución Visual Nativa Oficial: `psmux`
Para usuarios que requieran la experiencia interactiva visual con partición de terminales en tiempo real (*split-window panes*) en Windows 11, la solución canónica es instalar el multiplexador binario nativo compilado:
```powershell
winget install psmux
```
Configurando el entorno en `~/.claude/settings.json`:
```json
{
  "env": {
    "CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS": "1"
  },
  "teammateMode": "tmux"
}
```
`psmux` provee un `tmux.exe` nativo de Windows que interactúa directamente con la consola virtual, satisfaciendo el spawn de Node.js sin requerir WSL ni máquinas virtuales.

#### 3. Solución Canónica del Hub para Ejecución Desatendida / Headless
Para la ejecución autónoma, paralela, tolerante a caídas y no interactiva de agentes en el hub, la arquitectura óptima certificada es:
$$\text{Git Worktrees efímeros (`.claude/worktrees/`)} + \text{Contratos Inmutables JSON} + \text{Persistencia ACID SQLite WAL (`scripts/workflow_runner.py`)}$$
Esta topología elimina la necesidad de emulación de terminales o TTYs virtuales, garantizando aislamiento estricto de concurrencia a nivel de sistema de archivos.

### 8.5 Dashboard TUI / Web Reactivo en $O(1)$ sobre SQLite WAL (`scripts/workflow_monitor.py`)

Para proveer observabilidad operativa de alto nivel al operador humano sin sobrecarga de CPU, el sistema incorpora [`scripts/workflow_monitor.py`](../../scripts/workflow_monitor.py) en 100% Python Standard Library:

#### 1. Invariante de Rendimiento en $O(1)$ con `PRAGMA data_version;`
En bases de datos transaccionales con journaling WAL, SQLite incrementa un contador atómico en la memoria compartida (`<db>-shm` en RAM) cada vez que una conexión de escritura realiza un `COMMIT`. El monitor consulta periódicamente `PRAGMA data_version;` en una conexión abierta en modo solo lectura (`mode=ro`). Si el entero retornado coincide con el valor anterior, el proceso duerme pasivamente:
* **Consumo de CPU:** **0.0%**.
* **E/S de Disco (Disk I/O):** **0 bytes leídos de tablas B-tree**.
* **Bloqueos a Escritores:** **Cero contención**.

#### 2. Modos de Uso Disponibles

* **Modo Snapshot (CLI Inmediato):**
  ```powershell
  py scripts/workflow_monitor.py
  ```
  Imprime en menos de 50 ms un informe tabular formateado con colores ANSI que detalla:
  - Header con metadata de la base de datos y tamaño en disco.
  - Métricas agregadas del runtime (total de contratos promovidos, auditorías, aprobaciones, rechazos, tasa de éxito porcentual y promedio de scores).
  - Tabla de workflows activos con desglose de estados (`SUCCEEDED`, `FAILED`, `RUNNING`, `PENDING`) y barra de progreso textual (`[███████████████] 100%`).
  - Histórico del bucle evaluador-optimizador de Capa 2 (últimas auditorías con veredictos `PASS`/`FAIL`, scores numéricos y defectos).
  - Registro de contratos inmutables comiteados con verificación criptográfica SHA-256 en memoria.

* **Modo Watch en Vivo (TUI en Terminal):**
  ```powershell
  py scripts/workflow_monitor.py --watch --interval 1.0
  ```
  Limpia la pantalla y refresca los datos en la terminal únicamente cuando se detecta una mutación en `data_version`.

* **Modo Servidor Web Local Reactivo (`--web`):**
  ```powershell
  py scripts/workflow_monitor.py --web --port 8080
  ```
  Inicia un servidor HTTP local en `http://localhost:8080` que sirve una interfaz web moderna en tema oscuro con tarjetas de métricas, actualización reactiva en frontend vía polling en $O(1)$ a `/api/state` y cero librerías de JavaScript externas.

### 8.6 Contrato Canónico H6 y Compilador de Entregables Multi-Modales (`scripts/deliverable_compiler.py`)

Para permitir que los equipos de agentes emitan paquetes ejecutivos completos para directivos y clientes sin depender de software ofimático propietario ni librerías binarias pesadas, el hub formaliza el **Contrato Canónico `H6_MultiModal_Package`** soportado por [`scripts/deliverable_compiler.py`](../../scripts/deliverable_compiler.py) en 100% Python Standard Library:

#### 1. Formatos Canónicos Adoptados
En lugar de generar archivos binarios `.docx` o `.pptx` (que en Claude Desktop y Antigravity son renderizados a través del framework de Artifacts), el compilador genera formatos semánticos de texto enriquecido universales:
* **`deck.marp.md` (Diapositivas Ejecutivas):** Formato Markdown Marp con frontmatter estructurado (`marp: true`, temas, paginación y directivas de estilo). Compatible con **Claude Slides**, Marp CLI y exportación instantánea a PDF/PowerPoint.
* **`architecture.mermaid` (Diagramas de Flujo y Topología):** Especificación Mermaid estandarizada y sanitizada para el **Auxiliary Pane** de Google Antigravity y visores Markdown.
* **`executive_brief.html` (Documento Corporativo Imprimible):** Ficha técnica maquetada en HTML5/CSS con diseño responsivo y reglas `@media print { @page { margin: 20mm; } }` para exportación directa a PDF desde cualquier navegador web.

#### 2. Sobre Canónico `H6_MultiModal_Package`
Cada compilación emite un manifiesto JSON canónico (`h6_package.json`) que encapsula:
```json
{
  "$schema": "agentic-config-hub/contracts/v1",
  "contract_type": "H6_MultiModal_Package",
  "package_id": "H6_package_<timestamp>",
  "title": "Agentic Config Hub — Entregable Ejecutivo",
  "metadata": {
    "generated_at": "2026-09-19T04:01:44Z",
    "source_db": ".workflow_state.db",
    "environment": "Windows 11 NTFS | Python 3.8+ Stdlib"
  },
  "artifacts": {
    "presentation_deck": { "format": "marp-markdown", "relative_path": "deck.marp.md", "sha256": "..." },
    "architecture_diagram": { "format": "mermaid", "relative_path": "architecture.mermaid", "sha256": "..." },
    "executive_brief": { "format": "html5-print-ready", "relative_path": "executive_brief.html", "sha256": "..." }
  },
  "package_sha256": "..."
}
```

#### 3. Modo de Invocación CLI
* **Desde Base de Datos SQLite WAL:**
  ```powershell
  py scripts/deliverable_compiler.py --from-db --out-dir deliverables/executive_summary --commit-wal
  ```
  Extrae el estado del runtime, genera los tres artefactos y persiste atómicamente el contrato H6 en `committed_contracts`.

---

## 9. Instanciaciones Concretas y Enlaces a Especificaciones de Proveedor

Para consultar cómo se concreta e implementa el Contrato de Abstracción de Harness $X$ en entornos específicos de proveedor, dirigirse a los documentos complementarios correspondientes:

* **Instanciación Concreta Carril A (Anthropic Claude):**  
  [fase-2-especificaciones-claude.md](fase-2-especificaciones-claude.md)  
  Detalla el mapeo formal de las 7 primitivas de Harness $X$ al entorno Anthropic:
  - Ejecución en terminal headless con **Claude Code CLI** en Git Worktrees (`.claude/worktrees/`) mediante `shutil.copytree()`.
  - Calibración de Extended Thinking (`tool_choice: "auto"`, `temperature: 1.0`, mitigación HTTP 400).
  - Entorno de escritorio con **Claude Desktop v2.2553.1** (Suite GUI en transición hacia la interfaz unificada post-merge del 16 de septiembre de 2026, con sección *Code* como IDE integrado, terminal local, Git Worktrees nativos, Subagentes con ventanas de contexto independientes, Tasks Pane y Agent Map).
  - Integración MCP en Windows NTFS (`%APPDATA%\Claude\claude_desktop_config.json`, envoltura `cmd.exe /c`) y el rol del *Dispatcher Bridge* para la pestaña Chat frente a la autonomía nativa de la pestaña Code.
  - Sandbox de Artifacts (iframe/CSP) y visor interactivo de diffs.

* **Instanciación Concreta Carril B (Google Gemini / Antigravity):**  
  [fase-2-especificaciones-gemini.md](fase-2-especificaciones-gemini.md)  
  Detalla el mapeo formal de las 7 primitivas de Harness $X$ al entorno Google DeepMind:
  - Compilación dinámica de agentes con `define_subagent` e invocación en lote atómico con `invoke_subagent`.
  - Aislamiento estricto de workspace con `Workspace: "branch"` (Git Worktrees de Antigravity).
  - Razonamiento deliberativo con `thinking_level: HIGH` (sustitución de `thinking_budget`), temperatura `1.0` y preservación de `thought_signature` en `parts[0]`.
  - Catálogo de modelos frontera incluyendo **Gemini 3.8 Flash Cyber** como auditor gatekeeper.
  - Topología dual de escritorio: **Antigravity 2.0** (Electron standalone) vs **Antigravity IDE** (VS Code / Jetski protocol).
  - Interfaz unificada (Sidebar, Chat Canvas y HTML Auxiliary Pane de 5 pestañas) y los 4 Modos de Seguridad con `sandbox-wrapper.sh`.
