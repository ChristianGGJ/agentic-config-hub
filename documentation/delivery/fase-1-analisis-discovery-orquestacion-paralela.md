# Fase 1: Análisis & Discovery — Diagnóstico Forense de Orquestación y Límites de Harness

**Rol:** Governed Project-Planning Orchestrator (`@agents/cs-project-planner.md`)  
**Proyecto:** `agentic-config-hub`  
**Estado:** Entregable Oficial Fase 1 Consolidado  
**Fecha:** Septiembre 2026  

---

## 1. Declaración de la Problemática y Premisa de Partida

> *"Nuestros sistemas de agentes incluido la base del repo, no ejecutan los workflows orquestando agentes en paralelo aunque lo tengan definido en ellos, los harness simplemente no funcionan así con nuestra premisa configurada (comprobado con Claude Code —solo la función Ultracode orquesta de esta manera pero ignora nuestro catálogo de agentes y configuraciones la mayor parte de las veces— y Antigravity). Debemos de encontrar configuraciones óptimas para que incluso usando modelos intermedios y a niveles de esfuerzo bajo puedan seguir al pie de la letra la orquestación de nuestras configuraciones."*

### Dimensiones del Problema
1. **La Paradoja Declarativa vs. Imperativa**: Los workflows del repositorio (`workflows/team-development.md`, `workflows/design-ecosystem.md`) definen grafos acíclicos dirigidos (DAG) con pasos concurrentes (`depends_on: ["manifest-gate"]` tanto para `design-agents` como para `engineer-prompts`). Sin embargo, estos archivos son especificaciones textuales/JSON pasivas; **no existe un motor de ejecución en el harness que traduzca automáticamente un DAG en invocaciones asíncronas concurrentes**.
2. **Falla de Orquestación en Claude Code**: Claude Code está diseñado arquitectónicamente como un bucle ReAct interactivo secuencial (Turno -> Pensamiento -> Llamada a Herramienta -> Observación -> Turno). La extensión o comando Ultracode ejecuta paralelismo mediante aislamiento en `git worktree`, pero utiliza prompts genéricos hardcodeados que omiten el catálogo de agentes (`agents/cs-*.md`), las 6 Exit Conditions canónicas y los contratos tipados de handoff (H1-H5).
3. **Falla de Orquestación en Antigravity**: Antigravity dispone de la primitiva nativa `invoke_subagent`. No obstante, el paralelismo real **sólo ocurre si el orquestador emite un único payload conteniendo una matriz con múltiples subagentes en el campo `Subagents: [...]`**. Los modelos intermedios, cuando operan a bajo esfuerzo de razonamiento, tienden a emitir llamadas singulares secuenciales, serializando la ejecución o intentando resolver la tarea ellos mismos en el hilo principal (*self-execution inertia*).
4. **Degradación Cognitiva en Modelos Intermedios a Bajo Esfuerzo**: Modelos como Gemini Flash (1.5/2.0), Claude 3.5 Haiku o equivalentes de coste medio, configurados con bajo presupuesto de razonamiento (`thinking = low / off`), carecen de la capacidad intrínseca para simultáneamente interpretar la topología del DAG, determinar los nodos con grado de entrada cero (*in-degree 0*), generar la llamada de herramienta paralela por lotes exacta y formatear el contexto de cada rol sin alucinar o simplificarlo.
5. **Causa Raíz Interna en el Repositorio**: La auditoría forense demostró que nuestras propias definiciones en `workflows/` y `agents/` impiden activamente la orquestación paralela debido a la ausencia de enlaces de agentes en los JSON ejecutables y a políticas de seguridad (*tool allowlists*) que prohíben a los orquestadores invocar subagentes.

---

## 2. Auditoría Forense de Definiciones del Repositorio

Realizamos una inspección exhaustiva de los archivos de `workflows/`, `agents/` y las herramientas de validación de `skills/`. Los hallazgos revelan 6 fallas críticas de diseño dentro del propio repositorio:

### Hallazgo 1: Cero Vínculo de Agente en el JSON Ejecutable (`workflows/*.md`)
Al inspeccionar todos los archivos en `workflows/` (`team-development.md`, `design-ecosystem.md`, `project-planning-pipeline.md`, etc.), se comprobó mediante análisis sintáctico que:
- **El 100% de los pasos definidos en los bloques JSON tienen el campo `agent` vacío o ausente (`agent = None`)**.
- En `workflows/team-development.md`, los dos pasos teóricamente paralelos son:
  ```json
  {
    "id": "design-agents", "type": "action",
    "description": "IMPLEMENTATION (parallel): cs-agent-designer produces H2 Agent Spec Packages...",
    "irreversible": false, "requires_approval": false, "rollback": null,
    "on_failure": "retry", "max_retries": 2, "depends_on": ["manifest-gate"]
  },
  {
    "id": "engineer-prompts", "type": "action",
    "description": "IMPLEMENTATION (parallel): cs-prompt-engineer produces H3 Prompt Packages...",
    "irreversible": false, "requires_approval": false, "rollback": null,
    "on_failure": "retry", "max_retries": 2, "depends_on": ["manifest-gate"]
  }
  ```
- **Consecuencia**: El actor está enterrado como texto libre dentro de la cadena `description`. Para cualquier motor de ejecución, harness automatizado o modelo intermedio, este paso es un objeto anónimo. No hay ninguna clave como `"agent": "cs-agent-designer"` ni `"agent_ref": "agents/cs-agent-designer.md"`. El harness no tiene forma programática de saber qué subagente debe instanciar ni qué prompt de sistema cargar.

### Hallazgo 2: Bloqueo de Herramientas en los Agentes Orquestadores (*Tool Allowlist Lockout*)
Al revisar el frontmatter y las secciones de límites (*Boundaries*) de todos los agentes en `agents/*.md`:
```yaml
# En cs-agentic-system-architect.md y cs-project-planner.md:
name: cs-project-planner
model: opus
tools: [Read, Write, Bash, Grep, Glob]
```
Y en su texto normativo de gobernanza (Líneas 128-130 de `cs-project-planner.md`):
> *"Allowed tools: Read, Write, Bash, Grep, Glob only. No network calls and no package installs. Any tool outside this allowlist is outside the tool allowlist and must not be invoked - the allowed tools list mirrors the frontmatter tools field exactly."*
- **Consecuencia Crítica**: Si cargamos a `cs-project-planner` o `cs-agentic-system-architect` en un harness como Antigravity (que provee la herramienta `invoke_subagent`), **el propio agente tiene terminantemente prohibido invocar `invoke_subagent` por su propia política de seguridad (Red Line)**. Si el modelo es obediente al prompt, jamás invocará subagentes; intentará resolver todo mediante `Read`, `Write` y `Bash`.

### Hallazgo 3: Cisma Interno entre Validadores del Repositorio
Existe una grave desconexión entre las herramientas de calidad del propio hub:
1. `skills/agentic-system-architect/scripts/hitl_gate_validator.py`: Valida exclusivamente las reglas de compuertas defensivas R1 a R6 (irreversibilidad, rollback, escalación, aciclicidad, self-review). Como no inspecciona ejecutabilidad, da **`result: PASS`** a workflows que carecen de agentes asignados y de semántica de paralelismo.
2. `skills/agent-workflow-designer/scripts/workflow_scaffolder.py`: Define el llamado *"Canonical Workflow Schema"*, el cual **exige** que cada paso de tipo `action` posea un campo `agent`, y que la raíz defina `pattern` y un mapa de `agents`. Sin embargo:
   - `workflow_scaffolder.py` ni siquiera puede validar los archivos de `workflows/` porque intenta parsear el archivo markdown completo como JSON plano en vez de extraer el bloque fenced (`line 1 column 1 (char 0)`).
   - Ninguno de los workflows existentes en el repositorio cumple con el esquema canónico que su propia skill hermana promueve.

### Hallazgo 4: Ausencia de Directivas de Concurrencia y Sincronización en el Grafo
- Aunque `design-agents` y `engineer-prompts` comparten `depends_on: ["manifest-gate"]`, el JSON:
  - No declara un `concurrency_group` ni una directiva `execution: "parallel"`.
  - El paso convergente (`security-audit`) no declara la semántica de unión: `join: "all"` (esperar a todos) o `join: "any"` (procesar el primero que llegue).
  - Los contratos tipados de handoff (H1 a H5) descritos en la documentación no existen como propiedades JSON en los pasos (`inputs: ["H1"]`, `outputs: ["H2"]`).

### Hallazgo 5: Sobrecarga Cognitiva y Descalibración de Modelos Intermedios
- Los agentes están configurados para `model: opus` o `model: sonnet` y sus especificaciones superan los 25.000 caracteres de prosa densa.
- No existen bloques de ejemplo (*few-shot*) que demuestren al modelo cómo estructurar la llamada de herramienta paralela para su harness específico (por ejemplo, cómo poblar la matriz `Subagents: [...]` en Antigravity).
- Cuando se sustituye Opus por un modelo intermedio (Flash, Haiku) con bajo esfuerzo de razonamiento, el modelo sufre de *atenuación de atención*, ignora las dependencias implícitas y cae en el sesgo secuencial más simple.

### Hallazgo 6: Desconexión entre `agenthub` y los Workflows Colaborativos
- El repositorio contiene `skills/agenthub/`, que implementa paralelismo en git worktrees (`scripts/session_manager.py`, `dag_analyzer.py`).
- No obstante, `agenthub` fue diseñado exclusivamente para **competición de agentes idénticos sobre la misma tarea** (torneos, optimización, A/B testing).
- Los workflows colaborativos (como `team-development.md`, donde 4 especialistas distintos colaboran bajo un supervisor) no utilizan `agenthub` ni tienen un runner equivalente; dependen enteramente de que el harness "adivine" la orquestación.

---

## 3. Radiografía Técnica de los Harnesses

```
+----------------------------------------------------------------------------------------------------+
|                                    NIVEL DE DEFINICIÓN (REPO)                                      |
|  workflows/team-development.md -> Pasos anónimos (agent=null), sin join, sin tipos de input/output  |
|  agents/cs-*.md                -> Prohibición de llamar herramientas fuera de Read/Write/Bash     |
+----------------------------------------------------------------------------------------------------+
                                                  |
                         +------------------------+------------------------+
                         |                                                 |
                         v                                                 v
+--------------------------------------------------+ +--------------------------------------------------+
|               HARNESS ANTIGRAVITY                | |               HARNESS CLAUDE CODE                |
+--------------------------------------------------+ +--------------------------------------------------+
| Primitiva: invoke_subagent                       | | Primitiva: Loop ReAct mono-hilo interactivo.    |
| Requisito: Subagents: [ {A}, {B} ] en UNA sola   | |                                                  |
| llamada de herramienta.                          | | Ultracode: Forzador de paralelismo externo en    |
|                                                  | | worktrees, pero con prompts genéricos que ignoran|
| Puntos de Ruptura:                               | | el catálogo agents/cs-*.md y contratos H1-H5.   |
| 1. El modelo tiene prohibido llamar subagentes   | |                                                  |
|    por su tool allowlist en agents/*.md.         | | Puntos de Ruptura:                               |
| 2. Si llama a uno solo por turno, el harness se  | | 1. No hay soporte nativo de orquestación DAG.   |
|    suspende y la ejecución se vuelve secuencial. | | 2. Claude Code sin Ultracode corre secuencial.   |
| 3. No inyecta el catálogo cs-* a los subagentes  | | 3. Con Ultracode, se pierde la gobernanza y los  |
|    a menos que se pase el system prompt entero.  | |    roles especializados del repositorio.         |
+--------------------------------------------------+ +--------------------------------------------------+
```

---

## 4. Psicología Cognitiva de Modelos Intermedios con Esfuerzo Bajo

Cuando configuramos modelos como Gemini Flash (1.5/2.0), Claude 3.5 Haiku o GPT-4o-mini con bajo presupuesto de razonamiento (`thinking = low / off`), sus sesgos inductivos son determinantes:

| Sesgo Cognitivo | Comportamiento en Modelos Intermedios | Impacto en la Orquestación |
|---|---|---|
| **Greedy Sequential Bias** | El modelo predice tokens resolviendo linealmente el primer ítem que encuentra en su ventana de contexto. | En lugar de emitir un lote de subagentes para los pasos paralelos, resuelve el primer paso él mismo en el hilo principal. |
| **Tool Serialization** | Dificultad para construir matrices anidadas complejas de herramientas en una sola emisión. | Si decide usar `invoke_subagent`, envía únicamente 1 subagente en el array, esperando su respuesta antes de considerar el segundo. |
| **Tool Allowlist Rigidity** | Los modelos alineados para seguridad respetan estrictamente los límites declarados. | Al ver `tools: [Read, Write, Bash, Grep, Glob]`, el modelo descarta conscientemente el uso de subagentes por considerarlo una infracción. |
| **Attention Dilution** | Prompts de más de 20KB saturan la atención de modelos intermedios a bajo esfuerzo. | El modelo olvida los contratos de handoff (H1-H5) y genera salidas desestructuradas en lenguaje natural. |

---

## 5. Arquitectura de Solución: "Algorithm Over AI" y Hardening de Esquemas

Para que incluso modelos intermedios a bajo esfuerzo ejecuten la orquestación en paralelo con precisión milimétrica, debemos aplicar el principio de `CLAUDE.md`: **"Algorithm over AI"**.

La solución se estructura en cuatro pilares:

### Pilar A: Esquema Canónico Ejecutable (*Canonical Executable Workflow Schema*)
Modificar y enriquecer los bloques JSON de `workflows/*.md` para que sean **programáticamente ejecutables**:
```json
{
  "name": "team-development",
  "version": "1.1.0",
  "pattern": "parallel-collaborative",
  "agents": {
    "architect": {"ref": "agents/cs-agentic-system-architect.md"},
    "designer": {"ref": "agents/cs-agent-designer.md"},
    "prompt-engineer": {"ref": "agents/cs-prompt-engineer.md"},
    "security-auditor": {"ref": "agents/cs-agent-security-auditor.md"}
  },
  "steps": [
    {
      "id": "design-agents",
      "type": "action",
      "agent": "designer",
      "concurrency_group": "spec-production",
      "inputs": ["H1_Component_Inventory"],
      "outputs": ["H2_Agent_Spec_Package"],
      "depends_on": ["manifest-gate"]
    },
    {
      "id": "engineer-prompts",
      "type": "action",
      "agent": "prompt-engineer",
      "concurrency_group": "spec-production",
      "inputs": ["H1_Component_Inventory"],
      "outputs": ["H3_Prompt_Package"],
      "depends_on": ["manifest-gate"]
    },
    {
      "id": "security-audit",
      "type": "action",
      "agent": "security-auditor",
      "join": "all",
      "inputs": ["H2_Agent_Spec_Package", "H3_Prompt_Package"],
      "outputs": ["H4_Audit_Verdict"],
      "depends_on": ["design-agents", "engineer-prompts"]
    }
  ]
}
```

### Pilar B: Corrección de Tool Allowlists en Agentes Orquestadores
- Actualizar `agents/cs-project-planner.md` y `agents/cs-agentic-system-architect.md` para incluir explícitamente herramientas de orquestación y subagentes:
  ```yaml
  tools: [Read, Write, Bash, Grep, Glob, invoke_subagent, define_subagent]
  ```
- O en su defecto, establecer una convención de harness-agnostic execution donde la orquestación se invoque deterministamente mediante scripts CLI vía `Bash`.

### Pilar C: El Despachador Determinista (*Deterministic Workflow Dispatcher*)
- Un script en Python stdlib (`scripts/workflow_runner.py` o integrado en `workflow_scaffolder.py`) que:
  1. Extraiga el bloque JSON del workflow `.md`.
  2. Construya el grafo de dependencias y determine la **frontera de ejecución lista** (pasos con dependencias resueltas).
  3. Si la frontera contiene 2 o más pasos con el mismo `concurrency_group`, genere **de forma determinista el payload exacto de invocación concurrente** para el harness activo (ej. la llamada `invoke_subagent` con los N agentes empaquetados).
  4. Inyecte automáticamente en el prompt de cada subagente su definición completa desde `agents/<ref>.md`.

### Pilar D: Unificación de Validadores de Calidad
- Actualizar `hitl_gate_validator.py` o crear `workflow_executable_validator.py` para asegurar que ningún workflow pase merge en CI si tiene pasos de tipo `action` sin agente asignado (`agent: null`) o uniones paralelas sin directiva `join`.

---

## 6. Conclusión de Fase 1
La Fase 1 queda formalmente consolidada demostrando que la solución no requiere modelos más costosos ni "razonamiento mágico", sino:
1. Esquemas JSON ejecutables con enlace a agentes y grupos de concurrencia.
2. Permisos de herramientas explícitos en los orquestadores.
3. Un despachador algorítmico determinista que empaquete las llamadas concurrentes según la primitiva de cada harness.
