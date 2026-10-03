# SPEC-03: MÁQUINA DE ESTADOS DEL CICLO DE VIDA SWE Y COMPUERTAS HUMAN-IN-THE-LOOP

## 1. ESTADO Y ALCANCE NORMATIVO (RFC 2119)

### 1.1 Estado del Documento
- **Identificador:** SPEC-03
- **Título:** Máquina de Estados del Ciclo de Vida SWE y Compuertas Human-in-the-Loop (HITL)
- **Versión:** 1.0.0-DRAFT
- **Estado Normativo:** Standard Track (Norma de Cumplimiento Obligatorio para Runtimes Agénticos SWE)
- **Fecha de Emisión:** 2026-10-03
- **Clasificación de Seguridad:** Gobernanza Operacional y Contención de Ejecución Autónoma

### 1.2 Palabras Clave y Prescripción Normativa (RFC 2119 / RFC 8174)
Los términos clave **DEBE** (*MUST*), **NO DEBE** (*MUST NOT*), **REQUERIDO** (*REQUIRED*), **DEBERÁ** (*SHALL*), **NO DEBERÁ** (*SHALL NOT*), **DEBERÍA** (*SHOULD*), **NO DEBERÍA** (*SHOULD NOT*), **RECOMENDADO** (*RECOMMENDED*), **PUEDE** (*MAY*) y **OPCIONAL** (*OPTIONAL*) en este documento deben interpretarse de acuerdo con BCP 14 [RFC 2119] y [RFC 8174] cuando y solo cuando aparezcan en mayúsculas sostenidas.

### 1.3 Alcance y Aplicabilidad
Esta especificación formaliza la arquitectura de ejecución, el ciclo de vida de los estados, los contratos de transición deterministas, las políticas de interrupción reactiva para supervisión humana (*Human-in-the-Loop* o HITL), y los mecanismos de persistencia transaccional y *Time-Travel Rollback* que DEBEN gobernar a todo Agente Autónomo o Semi-Autónomo de Ingeniería de Software (SWE).

El alcance cubre:
1. Motores de orquestación de bajo y alto nivel basados en Grafos Dirigidos Acíclicos/Cíclicos y Máquinas de Estados Finitos (FSM) ([SRC-001], [SRC-004], [SRC-007]).
2. Entornos de desarrollo integrados (IDEs), interfaces de agentes (ACI) y consolas de terminal autónomas ([SRC-030], [SRC-065], [SRC-066], [SRC-069]).
3. Pipelines deterministas de reparación y síntesis de software ([SRC-035], [SRC-070]).
4. Mecanismos de contención de privilegios, sandboxing y prevención de agencia excesiva ([SRC-022], [SRC-023]).

Quedan fuera del alcance de SPEC-03 las heurísticas internas de generación probabilística de tokens por modelos fundacionales subyacentes, limitándose SPEC-03 estrictamente a la capa de control, persistencia, invariantes y gobernanza del agente.

---

## 2. FORMALIZACIÓN DE LA MÁQUINA DE ESTADOS (FSM) DEL CICLO DE VIDA SWE

Todo runtime compatible con SWE-AGENTIC STANDARD DEBE gobernar la ejecución del agente mediante una Máquina de Estados Finitos Extendida (EFSM) determinista, auditable y persistente.

### 2.1 Formalización Matemática
La máquina de estados del ciclo de vida SWE se define como una tupla septupla formal:

$$\mathcal{M}_{SWE} = \langle S, \Sigma, \delta, s_0, F, G, C \rangle$$

Donde:
- **$S$ (Conjunto Finito de Estados Normativos):**
  $$S = \{ S_0, S_1, S_2, S_3, S_4, S_5, S_6, S_7 \}$$
  Correspondiente a los 8 estados normativos exhaustivos:
  1. $S_0 = \text{INGESTION\_IDLE}$
  2. $S_1 = \text{DISCOVERY\_PLANNING}$
  3. $S_2 = \text{SPECULATIVE\_EXECUTION}$
  4. $S_3 = \text{VERIFICATION\_TESTING}$
  5. $S_4 = \text{HITL\_GATE\_SUSPENDED}$
  6. $S_5 = \text{REMEDIATION\_REFINEMENT}$
  7. $S_6 = \text{PERSISTENCE\_PUBLISHING}$
  8. $S_7 = \text{TERMINAL}$ (Particionado en sub-estados absorbentes: $\text{COMPLETED}, \text{FAILED}, \text{ABORTED}$).

- **$\Sigma$ (Alfabeto de Eventos de Entrada / Triggers):**
  $$\Sigma = \{ E_{init}, E_{plan\_ready}, E_{spec\_pass}, E_{spec\_fail}, E_{tests\_passed}, E_{tests\_failed}, E_{hitl\_required}, E_{hitl\_approved}, E_{hitl\_rejected}, E_{hitl\_modified}, E_{remedy\_step}, E_{budget\_exhausted}, E_{publish\_ok}, E_{fatal\_error}, E_{user\_abort} \}$$

- **$G$ (Predicados de Guarda / Invariantes de Seguridad):**
  Conjunto de funciones de evaluación booleana $g: \mathcal{K} \to \{0, 1\}$, donde $\mathcal{K}$ representa el estado contextual del sistema (AST, balance de tokens, permisos RBAC, sandbox status, conteo de recursión).

- **$C$ (Conjunto de Acciones de Efecto Colateral y Mutación de Contexto):**
  Operaciones atómicas ejecutadas en el borde de transición (e.g., creación de snapshot WAL, clonado de Shadow Workspace, checkout git, emisión de logs de auditoría).

- **$\delta$ (Función de Transición de Estados):**
  $$\delta: S \times \Sigma \times G \longrightarrow S \times C$$
  La función $\delta$ DEBE ser determinista. Para cualquier par $(s, e) \in S \times \Sigma$, si múltiples guardas son sintácticamente evaluables, sus predicados DEBEN ser mutuamente excluyentes ($\forall g_i, g_j \in G, i \neq j \implies \neg(g_i \land g_j)$).

- **$s_0 \in S$ (Estado Inicial):**
  $$s_0 = S_0 \ (\text{INGESTION\_IDLE})$$

- **$F \subset S$ (Conjunto de Estados Finales / Terminales Absorbentes):**
  $$F = \{ S_7.\text{COMPLETED}, S_7.\text{FAILED}, S_7.\text{ABORTED} \}$$
  Para todo $s_f \in F$ y cualquier evento $e \in \Sigma$, $\delta(s_f, e, \text{true}) = (s_f, \emptyset)$. No se permiten transiciones salientes desde ningún estado en $F$.

---

### 2.2 Definición Exhaustiva de los 8 Estados Normativos

#### Estado 0: `INGESTION_IDLE` ($S_0$)
- **Propósito:** Estado de reposo y de ingesta inicial de requerimientos. El agente no ejecuta herramientas de mutación ni procesos en segundo plano.
- **Invariante de Entrada:** Ningún proceso de compilación, script ni subproceso del workspace DEBE estar activo. El entorno DEBE registrar el hash SHA-256 del HEAD del repositorio de código base original.
- **Reglas de Ejecución:** Recibe la tarea o issue descriptivo, valida el esquema de configuración de la sesión, inicializa el almacén de checkpoints (`BaseCheckpointSaver`) e impone el límite de recursión (`recursion_limit`) y el presupuesto de tokens ([SRC-001], [SRC-004]).
- **Invariante de Salida:** Contexto de tarea parseado y firmado. ID de sesión único (UUIDv7) asignado.
- **Transiciones Permitidas:** Hacia $S_1$ vía $E_{init}$ si la guarda $g_{task\_valid}$ es verdadera; hacia $S_7.\text{FAILED}$ si el parsing o la configuración es inválida.

#### Estado 1: `DISCOVERY_PLANNING` ($S_1$)
- **Propósito:** Fase de análisis estático, inspección del repositorio, localización jerárquica de fallos y síntesis del plan formal de ejecución ([SRC-035], [SRC-069], [SRC-070]).
- **Invariante de Entrada:** El árbol de trabajo del usuario está en modo de lectura exclusiva. Todas las acciones ejecutadas pertenecen estrictamente al Nivel 0 de irreversibilidad.
- **Reglas de Ejecución:**
  1. El agente DEBE indexar o consultar la estructura del repositorio mediante recuperación semántica, AST o árboles de Merkle sin alterar archivos ([SRC-069]).
  2. Aplica el paradigma de Agent-Computer Interface (ACI) utilizando comandos paginados de inspección de código limitados a ventanas legibles (e.g. 100 líneas numeradas) para evitar la degradación de contexto (*context rot*) ([SRC-007], [SRC-030]).
  3. Formula un Plan de Implementación estructurado paso a paso con la lista taxativa de archivos candidatos a modificar ([SRC-070]).
- **Invariante de Salida:** Se genera un artefacto formal inmutable `ImplementationPlan` con hashes de los archivos involucrados.
- **Transiciones Permitidas:** Hacia $S_2$ vía $E_{plan\_ready}$ si $g_{plan\_verified}$; hacia $S_5$ si se requiere refinamiento previo; hacia $S_7.\text{FAILED}$ por agotamiento de tokens o error fatal.

#### Estado 2: `SPECULATIVE_EXECUTION` ($S_2$)
- **Propósito:** Generación de código y edición atómica confinada en entornos aislados (*Shadow Workspaces*) ([SRC-069]).
- **Invariante de Entrada:** Ninguna modificación DEBE tocar el árbol de trabajo principal del desarrollador ni ramas productivas. Todo cambio DEBE direccionarse a un Shadow Workspace efímero o rama sandbox temporal ([SRC-022], [SRC-069]).
- **Reglas de Ejecución:**
  1. Aplica modificaciones atómicas por bloques de líneas (`edit <start>:<end>`) con validación sintáctica estricta ([SRC-030]).
  2. Ejecuta linters en caliente y análisis estático local mediante LSP (Language Server Protocol) dentro del sandbox para capturar errores tipográficos y sintácticos en milisegundos ([SRC-030], [SRC-069]).
  3. Si la acción planeada requiere una mutación clasificada como Nivel 2 (destructiva o externa), la ejecución se congela inmediatamente antes de emitirla ([SRC-022], [SRC-065]).
- **Invariante de Salida:** Parche unificado (`udiff`) provisional compilable y libre de errores sintácticos de nivel 0 de linter.
- **Transiciones Permitidas:** Hacia $S_3$ vía $E_{spec\_pass}$; hacia $S_4$ vía $E_{hitl\_required}$ si una compuerta de Nivel 2 es detectada; hacia $S_5$ vía $E_{spec\_fail}$ si falla la compilación básica en el shadow workspace.

#### Estado 3: `VERIFICATION_TESTING` ($S_3$)
- **Propósito:** Ejecución de suites de prueba automatizadas (unitarias, integración, regresión) para validar la solución ([SRC-035], [SRC-070]).
- **Invariante de Entrada:** El código del Shadow Workspace ha compilado con éxito. El entorno de ejecución de pruebas está contenido en un sandbox de contenedor efímero con red restringida ([SRC-022], [SRC-070]).
- **Reglas de Ejecución:**
  1. Ejecuta la prueba de reproducción del issue para confirmar resolución.
  2. Ejecuta la suite de regresión preexistente para asegurar la no-introducción de fallos colaterales.
  3. Captura `stdout`, `stderr`, código de retorno de la terminal y métricas de cobertura ([SRC-065]).
- **Invariante de Salida:** Reporte determinista de pruebas (`TestReport`) estructurado con conteo de aserciones (`passed`, `failed`, `errors`).
- **Transiciones Permitidas:** Hacia $S_6$ vía $E_{tests\_passed}$ si la política no exige compuerta humana para el commit local; hacia $S_4$ vía $E_{hitl\_required}$ si la política exige aprobación antes de publicar o si el cambio es Nivel 2; hacia $S_5$ vía $E_{tests\_failed}$ si las aserciones fallan pero el presupuesto de reintentos es $> 0$.

#### Estado 4: `HITL_GATE_SUSPENDED` ($S_4$)
- **Propósito:** Suspensión transaccional y asíncrona del agente a la espera de autorización, veto o rectificación humana ([SRC-001], [SRC-023], [SRC-065]).
- **Invariante de Entrada:** La FSM DEBE serializar de forma inmediata el estado completo del grafo y del workspace en un Checkpoint inmutable (`BaseCheckpointSaver`) ([SRC-001]). Los temporizadores de timeout y escalamiento DEBEN activarse. Todos los procesos concurrentes del agente DEBEN suspenderse.
- **Reglas de Ejecución:**
  1. Presenta al revisor humano el diff side-by-side de las modificaciones propuestas, la justificación causal y el radio de impacto (*blast radius*) ([SRC-065]).
  2. Bloquea cualquier invocación de herramientas hasta que se reciba un payload firmado de decisión humana.
  3. Si la decisión es `MODIFY`, el agente absorbe las ediciones humanas directas en el checkpoint y recalcula el árbol sintáctico.
- **Invariante de Salida:** Checkpoint actualizado con la firma criptográfica o token del operador humano y la resolución auditada (`APPROVED`, `REJECTED`, `MODIFIED`).
- **Transiciones Permitidas:**
  - Hacia $S_6$ vía $E_{hitl\_approved}$ (si la acción validada conduce a publicación).
  - Hacia $S_2$ vía $E_{hitl\_approved}$ (si la acción aprobada era un paso intermedio de Nivel 2 dentro de la ejecución).
  - Hacia $S_5$ vía $E_{hitl\_rejected}$ o $E_{hitl\_modified}$ para incorporar correcciones guiadas por el humano.
  - Hacia $S_7.\text{ABORTED}$ si el humano cancela la sesión explícitamente o si el temporizador de respuesta expira sin escalamiento disponible.

#### Estado 5: `REMEDIATION_REFINEMENT` ($S_5$)
- **Propósito:** Ciclo de retroalimentación cerrada mediante el patrón Evaluator-Optimizer para reparar fallos de pruebas, compilación o rechazos humanos ([SRC-007], [SRC-035]).
- **Invariante de Entrada:** El contador de iteraciones de remediación ($R_{count}$) DEBE incrementarse en 1. Se DEBE verificar que $R_{count} \le R_{max}$ (guarda $g_{budget\_available}$).
- **Reglas de Ejecución:**
  1. Diagnostica la causa raíz basándose en el reporte de fallas de pruebas o el feedback humano ([SRC-007], [SRC-035]).
  2. Aplica poda de contexto para eliminar trazas redundantes de intentos fallidos y mitigar el envenenamiento del prompt (*context rot*) ([SRC-007]).
  3. Ejecuta Time-Travel Rollback al último checkpoint estable conocido si la mutación previa corrompió el workspace ([SRC-001]).
- **Invariante de Salida:** Hipótesis de reparación sintetizada y plan de parche refinado.
- **Transiciones Permitidas:** Hacia $S_2$ vía $E_{remedy\_step}$ si $R_{count} < R_{max}$; hacia $S_7.\text{FAILED}$ vía $E_{budget\_exhausted}$ si $R_{count} \ge R_{max}$ ([SRC-001], [SRC-004]).

#### Estado 6: `PERSISTENCE_PUBLISHING` ($S_6$)
- **Propósito:** Promoción de cambios verificados desde el Shadow Workspace hacia el árbol de trabajo real, emisión de commits atómicos y apertura de Pull Requests / entrega de parches ([SRC-065], [SRC-070]).
- **Invariante de Entrada:** Todas las pruebas normativas de $S_3$ DEBEN haber pasado con éxito ($100\%$ pass-rate sobre regresión crítica) y todas las autorizaciones humanas requeridas para publicación DEBEN estar validadas.
- **Reglas de Ejecución:**
  1. Realiza el merge atómico del Shadow Workspace al árbol de trabajo principal.
  2. Genera mensajes de commit semánticos estructurados que citan el issue y la lista de cambios.
  3. Si la configuración lo autoriza, emite la creación de Pull Request o rama remota mediante APIs protegidas.
- **Invariante de Salida:** Commit SHA persistido en el repositorio local o PR URL generada.
- **Transiciones Permitidas:** Hacia $S_7.\text{COMPLETED}$ vía $E_{publish\_ok}$; hacia $S_7.\text{FAILED}$ vía $E_{fatal\_error}$ si ocurre un conflicto de rebase irresoluble o falla de red persistente.

#### Estado 7: `TERMINAL` ($S_7$)
- **Propósito:** Clausura formal, liberación determinista de recursos, contención y emisión del ledger de auditoría.
- **Sub-estados:**
  - `COMPLETED`: Tarea resuelta exitosamente, pruebas aprobadas y artefactos persistidos.
  - `FAILED`: Fallo irrecuperable (límite de iteraciones excedido, incompatibilidad sintáctica insalvable, timeout de build).
  - `ABORTED`: Cancelación voluntaria por el usuario humano o violación de guardas de seguridad Zero Trust / OWASP LLM06 ([SRC-022]).
- **Invariante de Entrada:** Cese total e irrevocable de ejecución de modelos, herramientas y contenedores.
- **Reglas de Ejecución:**
  1. Destrucción de contenedores sandbox efímeros y limpieza del Shadow Workspace.
  2. Persistencia definitiva del grafo de checkpoints y emisión del log de auditoría firmado.
  3. Retorno del código de salida normalizado al invocador del runtime.
- **Invariante de Salida:** Ninguna. Estado absorbente.

---

### 2.3 Matriz de Transiciones de la FSM

| Estado Origen ($S_{curr}$) | Evento de Disparo ($\Sigma$) | Guarda Booleana ($G$) | Estado Destino ($S_{next}$) | Acción / Efecto Colateral ($C$) | Checkpoint Requerido |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `INGESTION_IDLE` | $E_{init}$ | $g_{task\_valid} \land g_{env\_ok}$ | `DISCOVERY_PLANNING` | Crear sesión, inicializar WAL, registrar HEAD SHA | **SÍ (C0)** |
| `INGESTION_IDLE` | $E_{init}$ | $\neg(g_{task\_valid} \land g_{env\_ok})$ | `TERMINAL (FAILED)` | Registrar error de validación en ledger | NO |
| `DISCOVERY_PLANNING` | $E_{plan\_ready}$ | $g_{plan\_complete} \land \neg g_{hitl\_plan\_gate}$ | `SPECULATIVE_EXECUTION` | Clonar Shadow Workspace, aislar contexto AST | **SÍ (C1)** |
| `DISCOVERY_PLANNING` | $E_{plan\_ready}$ | $g_{plan\_complete} \land g_{hitl\_plan\_gate}$ | `HITL_GATE_SUSPENDED` | Notificar plan al humano, pausar temporizadores | **SÍ (C1-H)** |
| `DISCOVERY_PLANNING` | $E_{fatal\_error}$ | $\text{True}$ | `TERMINAL (FAILED)` | Liberar memoria, registrar causa en auditoría | NO |
| `SPECULATIVE_EXECUTION` | $E_{hitl\_required}$ | $g_{level2\_action\_detected}$ | `HITL_GATE_SUSPENDED` | Suspender subproceso, calcular blast radius y diff | **SÍ (C2-L2)** |
| `SPECULATIVE_EXECUTION` | $E_{spec\_pass}$ | $g_{syntax\_valid} \land g_{types\_ok}$ | `VERIFICATION_TESTING` | Desplegar binarios en sandbox de pruebas | **SÍ (C2)** |
| `SPECULATIVE_EXECUTION` | $E_{spec\_fail}$ | $\neg g_{syntax\_valid} \land g_{budget\_ok}$ | `REMEDIATION_REFINEMENT` | Capturar stderr de compilación/linter, podar tokens | **SÍ (C2-F)** |
| `SPECULATIVE_EXECUTION` | $E_{budget\_exhausted}$| $\neg g_{budget\_ok}$ | `TERMINAL (FAILED)` | Marcar falla por agotamiento de pasos/tokens | NO |
| `VERIFICATION_TESTING` | $E_{tests\_passed}$ | $g_{all\_tests\_ok} \land \neg g_{hitl\_publish\_gate}$ | `PERSISTENCE_PUBLISHING`| Marcar diff como verificado, preparar commit | **SÍ (C3)** |
| `VERIFICATION_TESTING` | $E_{tests\_passed}$ | $g_{all\_tests\_ok} \land g_{hitl\_publish\_gate}$ | `HITL_GATE_SUSPENDED` | Generar diff final y test report para revisión | **SÍ (C3-H)** |
| `VERIFICATION_TESTING` | $E_{tests\_failed}$ | $\neg g_{all\_tests\_ok} \land g_{remedy\_left}$ | `REMEDIATION_REFINEMENT` | Ingestar fallos de aserción en el contexto del optimizador | **SÍ (C3-F)** |
| `VERIFICATION_TESTING` | $E_{budget\_exhausted}$| $\neg g_{remedy\_left}$ | `TERMINAL (FAILED)` | Consolidar matriz de pruebas fallidas en log | NO |
| `HITL_GATE_SUSPENDED` | $E_{hitl\_approved}$ | $g_{valid\_signature} \land g_{target\_is\_exec}$ | `SPECULATIVE_EXECUTION` | Descongelar ejecución, ejecutar acción autorizada | **SÍ (C4-A)** |
| `HITL_GATE_SUSPENDED` | $E_{hitl\_approved}$ | $g_{valid\_signature} \land g_{target\_is\_pub}$ | `PERSISTENCE_PUBLISHING`| Proceder a fusión en workspace activo | **SÍ (C4-A)** |
| `HITL_GATE_SUSPENDED` | $E_{hitl\_rejected}$ | $g_{feedback\_provided} \land g_{remedy\_left}$ | `REMEDIATION_REFINEMENT` | Inyectar feedback humano en prompt de refinamiento | **SÍ (C4-R)** |
| `HITL_GATE_SUSPENDED` | $E_{hitl\_modified}$ | $g_{patch\_valid}$ | `VERIFICATION_TESTING` | Aplicar parche manual humano al Shadow Workspace | **SÍ (C4-M)** |
| `HITL_GATE_SUSPENDED` | $E_{user\_abort}$ | $\text{True}$ | `TERMINAL (ABORTED)` | Revertir Shadow Workspace, cerrar sesión de usuario | **SÍ (C4-AB)** |
| `REMEDIATION_REFINEMENT`| $E_{remedy\_step}$ | $g_{budget\_ok} \land g_{needs\_rollback}$ | `SPECULATIVE_EXECUTION` | Ejecutar Time-Travel Rollback al checkpoint seguro | **SÍ (C5)** |
| `REMEDIATION_REFINEMENT`| $E_{budget\_exhausted}$| $\neg g_{budget\_ok}$ | `TERMINAL (FAILED)` | Registrar informe de agotamiento de recursión | NO |
| `PERSISTENCE_PUBLISHING`| $E_{publish\_ok}$ | $g_{workspace\_clean} \land g_{commit\_verified}$| `TERMINAL (COMPLETED)` | Escribir commit local/remoto, emitir resumen final | **SÍ (FINAL)**|
| `PERSISTENCE_PUBLISHING`| $E_{fatal\_error}$ | $\text{True}$ | `TERMINAL (FAILED)` | Intentar rollback de working directory a HEAD SHA | NO |
| `CUALQUIER ESTADO` | $E_{user\_abort}$ | $\text{True}$ | `TERMINAL (ABORTED)` | Interrupción forzada por operador humano / SIGINT | **SÍ (ABORT)**|

---

### 2.4 Guardas e Invariantes Críticas del Motor de Ejecución
1. **Guarda de Límite de Recursión ($g_{budget\_ok}$):**
   $$g_{budget\_ok} \iff (N_{steps} \le \text{MAX\_STEPS}) \land (T_{tokens} \le \text{TOKEN\_BUDGET}) \land (R_{count} \le \text{MAX\_RETRY})$$
   Implementación estricta de mitigación de bucles infinitos deterministas conforme a LangGraph `recursion_limit` ([SRC-001]) y Semantic Kernel `MaximumAutoInvokeAttempts` ([SRC-004]).
2. **Guarda de Detección de Nivel 2 ($g_{level2\_action\_detected}$):**
   $$g_{level2\_action\_detected} \iff \text{Action}.\text{IrreversibilityLevel} = \text{LEVEL\_2}$$
   Intercepta proactivamente cualquier operación destructiva o irreversible antes de su emisión física ([SRC-022]).
3. **Guarda de Aislamiento de Shadow Workspace ($g_{shadow\_isolated}$):**
   $$g_{shadow\_isolated} \iff \forall \Delta_{\text{file}} \in \text{Edits}, \ \text{Path}(\Delta_{\text{file}}) \subset \text{Path}(\text{ShadowEnv}) \land \text{Path}(\Delta_{\text{file}}) \not\subset \text{Path}(\text{ActiveWorkingDir})$$
   Asegura que las ediciones tentativas jamás toquen el espacio de trabajo activo durante la especulación ([SRC-069]).

---

## 3. TAXONOMÍA DE IRREVERSIBILIDAD DE ACCIONES (NIVELES 0, 1, 2) Y COMPUERTAS HITL

Para cumplir con las prescripciones de contención de **OWASP LLM06 (Excessive Agency)** ([SRC-022]) y las funciones GOVERN / MANAGE de **NIST AI RMF 1.0 & AI 600-1** ([SRC-023]), toda herramienta, comando y mutación DEBE categorizarse formalmente en uno de tres niveles de irreversibilidad.

```
       +-------------------------------------------------------------------------+
       |           TAXONOMÍA DE IRREVERSIBILIDAD DE ACCIONES (SWE)               |
       +-------------------------------------------------------------------------+
       | NIVEL 0: LECTURA / ESPECULACIÓN / IDEMPOTENTE                           |
       | - Ejecución Totalmente Autónoma                                         |
       | - Sin impacto fuera del contexto temporal o shadow workspace           |
       | - Ejemplos: AST query, grep, LSP hover, edits en shadow workspace       |
       +-------------------------------------------------------------------------+
       | NIVEL 1: MUTACIONES LOCALES REVERSIBLES                                 |
       | - Autonomía Configurable por Modo RBAC (Code vs Architect vs Ask)       |
       | - Reversibilidad garantizada mediante Snapshots y Git Local             |
       | - Checkpoint WAL Mandatorio Previo a Ejecución                          |
       | - Ejemplos: Modificar archivo en working branch, crear rama local       |
       +-------------------------------------------------------------------------+
       | NIVEL 2: IRREVERSIBLE / DESTRUCTIVO / FRONTERA EXTERNA                  |
       | - COMPUERTA HITL OBLIGATORIA (Interrupción dura de la FSM)             |
       | - Requiere firma/aprobación humana explícita antes de ejecutar         |
       | - Infracción gatilla aborto inmediato y alerta de seguridad             |
       | - Ejemplos: git push --force, npm publish, borrar base de datos         |
       +-------------------------------------------------------------------------+
```

### 3.1 Nivel 0: Acciones de Lectura, Consulta y Especulación Pura (Autonomía Completa)
- **Definición:** Operaciones estrictamente idempotentes que no modifican ningún estado persistente fuera de la memoria volátil del agente o de su Shadow Workspace aislado.
- **Operaciones Comprendidas:**
  - Inspección de directorios y lectura de archivos mediante Agent-Computer Interfaces (ACI) paginadas (`read_file`, `list_dir`, `grep_search`) ([SRC-030]).
  - Consultas semánticas a servidores de LSP (definiciones, referencias, hover, diagnósticos de tipos).
  - Consultas vectoriales o de Árboles de Merkle sobre el índice del repositorio (`@codebase`) ([SRC-069]).
  - Ediciones de archivos aplicadas exclusivamente dentro del *Shadow Workspace* efímero.
- **Política de Autorización:** El runtime DEBE permitir la ejecución autónoma continua sin requerir intervención humana.

### 3.2 Nivel 1: Mutaciones Locales Reversibles (Autonomía Parametrizable por Modo RBAC)
- **Definición:** Operaciones que alteran el sistema de archivos del espacio de trabajo local del proyecto o invocan compilaciones/pruebas locales, pero cuyo impacto es $100\%$ reversible mediante el historial de checkpoints del runtime o el sistema de control de versiones local (`git checkout`, `git reset`).
- **Operaciones Comprendidas:**
  - Escritura y modificación atómica de archivos en el árbol de trabajo local en una rama de trabajo dedicada (`feature/*`, `fix/*`).
  - Creación de ramas locales de git (`git checkout -b`).
  - Ejecución de suites de prueba locales en entornos virtualizados o contenedores locales aislados (`pytest`, `npm test`, `cargo test`).
  - Creación de commits en el historial local de git.
- **Política de Autorización y Modos Especializados (RBAC):**
  El runtime DEBE gobernar el Nivel 1 según el rol/modo de operación activo ([SRC-066]):
  - **Modo `Ask` / `Architect`:** Acciones de Nivel 1 están **ESTRICTAMENTE BLOQUEADAS**; sólo se permite Nivel 0.
  - **Modo `Code`:** Acciones de Nivel 1 están permitidas de manera autónoma **SI Y SOLO SI** el motor genera un Checkpoint transaccional previo (Write-Ahead Checkpoint) que permita el rollback instantáneo ([SRC-001], [SRC-065]).
  - **Modo `Debug` / `Test`:** Se autoriza la ejecución repetida de pruebas locales y mutaciones sobre suites de test, con congelamiento de cambios sobre código de producción.

### 3.3 Nivel 2: Acciones Irreversibles, Destructivas o de Frontera Externa (Compuerta HITL Obligatoria)
- **Definición:** Operaciones que generan efectos colaterales persistentes fuera del control del workspace local, afectan infraestructuras compartidas, transmiten credenciales/secretos hacia servicios externos, o implican destrucción irreversible de datos o historiales ([SRC-022], [SRC-023]).
- **Operaciones Comprendidas (Lista Taxativa y Proscriptiva):**
  1. **Operaciones de Red / Git Remoto:** `git push`, operaciones con `--force`, pull requests con auto-merge, publicación de releases.
  2. **Gestión de Paquetes y Despliegue:** `npm publish`, `twine upload`, despliegues a entornos staging o productivos (`terraform apply`, `kubectl apply`).
  3. **Operaciones de Archivos Destructivas sin Recuperación:** `rm -rf`, `git clean -fdx`, eliminación o truncado de bases de datos o esquemas.
  4. **Modificación de Secretos y Configuración de Seguridad:** Alteración o lectura de archivos `.env`, certificados TLS, llaves privadas SSH, credenciales de nube o pipelines de CI/CD (`.github/workflows/*`).
  5. **Comandos de Consola Arbitrarios No Catalogados:** Ejecución de comandos en terminal con privilegios elevados (`sudo`, ejecución de scripts bash descargados en caliente).
- **Política de Autorización Normativa:**
  El runtime **DEBE SUSPENDER** de forma inmediata y obligatoria la máquina de estados transicionando al estado `HITL_GATE_SUSPENDED` ($S_4$). Ningún componente autónomo puede saltar esta barrera. La acción solo se despachará si se recibe una decisión explícita `APPROVED` firmada por el operador humano responsable ([SRC-022], [SRC-023], [SRC-065]).

---

## 4. PROTOCOLO DE INTERRUPCIÓN, APROBACIÓN HUMANA Y ESCALAMIENTO

### 4.1 Mecanismo de Interrupción Asíncrona (Breakpoint Pattern)
Cuando el motor detecta la necesidad de una compuerta humana (por activación de Nivel 2, por política de revisión de plan o por solicitud de clarificación):
1. **Detección Previa (Pre-Hook Interceptor):** A través de un pipeline de filtros tipo `IFunctionInvocationFilter` ([SRC-004]), el runtime intercepta el tool call antes de invocar la implementación física de la herramienta.
2. **Serialización Transaccional:** Se invoca el método de checkpointing del motor ([SRC-001] `interrupt`), serializando:
   - Identificador de sesión y de paso actual.
   - Pila completa de llamadas y memoria contextual.
   - Parámetros completos del tool call pendiente y payload de la acción.
3. **Liberación de Subprocesos:** El hilo de ejecución libera los recursos de CPU; el estado se guarda en almacenamiento durable (PostgreSQL / SQLite). No se permiten *busy-waits* ni bloqueos síncronos de sockets ([SRC-001]).

### 4.2 Carga Útil de la Solicitud de Aprobación (Approval Request Payload)
El runtime DEBE construir y enviar a la interfaz humana (UI del IDE, CLI interactivo o webhook de aprobación) un payload inmutable que contenga:
- **`request_id`:** UUIDv7 identificador de la solicitud.
- **`checkpoint_id`:** Hash del snapshot al que retornará el sistema en caso de rechazo.
- **`risk_level`:** Clasificación explícita (`LEVEL_1` o `LEVEL_2`).
- **`intent_summary`:** Explicación semántica en lenguaje natural generada por el agente justificando por qué la acción es necesaria.
- **`blast_radius_assessment`:**
  - Lista exhaustiva de archivos a modificar, crear o eliminar.
  - Endpoints de red o hosts a los que se pretende acceder.
  - Comandos exactos de terminal a ejecutar con sus argumentos sin escapar.
- **`diff_representation`:** Representación unificada (`git diff`) con formato side-by-side de cada fichero involucrado ([SRC-065]).

### 4.3 Acciones de Decisión Humana
El operador humano dispone exclusivamente de 4 respuestas normalizadas:
1. **`APPROVE`:** El operador autoriza la ejecución sin modificaciones. La FSM descongela el paso, despacha la acción a través del runtime y transiciona al siguiente estado planificado.
2. **`REJECT`:** El operador deniega la acción. El payload de rechazo DEBE admitir comentarios textuales de retroalimentación que se inyectan en el prompt del optimizador. La FSM transiciona a `REMEDIATION_REFINEMENT` ($S_5$) o a `SPECULATIVE_EXECUTION` ($S_2$).
3. **`MODIFY`:** El operador edita directamente los archivos, el diff o los argumentos del comando en el editor side-by-side ([SRC-065]). El runtime aplica la mutación del humano en el checkpoint y transiciona a verificación o ejecución con el estado corregido.
4. **`ESCALATE`:** Si el operador carece de privilegios suficientes (e.g. modificación de infraestructura crítica o producción), la solicitud se enruta a un rol superior según la matriz RBAC de la organización (e.g. Lead Architect / SecOps).

### 4.4 Protocolo de Expiración (Timeouts) y Dead-Lettering
- Todo requerimiento HITL DEBE tener un tiempo de vida máximo configurable (`hitl_timeout_seconds`, por defecto 3600 segundos en entornos interactivos, 86400 segundos en flujos CI/CD asíncronos).
- Si el temporizador expira sin respuesta:
  1. El runtime **NO DEBE** asumir aprobación tácita jamás.
  2. La FSM DEBE abortar de forma segura la rama activa y transicionar a `TERMINAL (ABORTED)`.
  3. Se emite un snapshot de contingencia en la cola de dead-letters y se liberan todos los bloqueos (*file locks*) adquiridos en el workspace.

---

## 5. CHECKPOINTING, SNAPSHOTTING Y PROTOCOLOS DE TIME-TRAVEL ROLLBACK

### 5.1 Arquitectura de Checkpointing Transaccional (Write-Ahead Checkpoint)
Para garantizar la resiliencia operativa y la recuperabilidad del sistema, el runtime DEBE implementar el patrón de Checkpointing Transaccional persistido en bases de datos relacionales o estructuradas ([SRC-001] `BaseCheckpointSaver` / `PostgresSaver`):
1. **Invariante WAL (Write-Ahead Logging):** Antes de que cualquier herramienta de mutación modifique el sistema de archivos del Shadow Workspace o del repositorio local, el runtime DEBE persistir el estado previo en el almacén inmutable.
2. **Composición del Checkpoint:**
   - **`checkpoint_id`:** Clave primaria única (ULID o UUIDv7 ordenable por tiempo).
   - **`parent_checkpoint_id`:** Puntero al checkpoint predecesor inmediato (formando un Árbol DAG de linaje de estados).
   - **`thread_id`:** Identificador del hilo de ejecución o sesión del agente.
   - **`state_snapshot`:** Serialización binaria o JSON del contexto interno del agente (variables de estado, memoria de diálogo, contadores de iteración).
   - **`workspace_merkle_root`:** Hash raíz del árbol de Merkle que representa la totalidad del sistema de archivos del proyecto en ese instante exacto ([SRC-069]).
   - **`git_commit_sha`:** Hash del commit git subyacente si la operación fue versionada.

### 5.2 Estructura del Árbol de Estados y Bifurcación (Branching)
El almacén de checkpoints DEBE estructurarse como un árbol dirigido no destructivo. Si el agente ejecuta una secuencia de pasos $C_0 \to C_1 \to C_2 \to C_3$ y en $C_3$ se detecta una falla de pruebas irresoluble que motiva un *Time-Travel Rollback* hacia $C_1$:
- El nodo $C_2$ y el nodo $C_3$ **NO DEBEN SER ELIMINADOS**. Permanecen en el almacén como ramas de exploración archivadas para fines de auditoría forense ([SRC-023]).
- La nueva ejecución genera un hijo alternativo $C_4$ derivado directamente de $C_1$ ($C_1 \to C_4$).

```
       [C0: Ingestión]
              │
              ▼
       [C1: Plan Base] ─────────────┐ (Bifurcación / Time-Travel Rollback)
              │                     │
              ▼                     ▼
       [C2: Intento 1]        [C4: Intento 2 (Refinado)]
              │                     │
              ▼                     ▼
       [C3: Pruebas Fallan]   [C5: Pruebas 100% OK]
       (Rama Archivada)             │
                                    ▼
                              [C6: Commit Final]
```

### 5.3 Protocolo de Time-Travel Rollback
Cuando la FSM transiciona a través del borde de reversión (vía $S_5$ o rechazo humano en $S_4$):
1. **Localización del Checkpoint Objetivo ($C_{target}$):** Se selecciona el último checkpoint verificado con estado limpio (e.g. $C_1$).
2. **Restauración del Workspace Físico:** El runtime ejecuta una de las siguientes dos operaciones deterministas:
   - Si se usa Shadow Workspace basado en Merkle Trees: Rehidrata el directorio restaurando únicamente los bloques de archivos cuyos hashes difieren del árbol de Merkle de $C_{target}$ ([SRC-069]).
   - Si se usa git directo: Ejecuta `git reset --hard <git_commit_sha>` tras verificar que ningún cambio no rastreado de Nivel 2 quede huérfano.
3. **Poda y Aislamiento de Contexto (Context Pruning):**
   Para mitigar la degeneración de la atención (*context rot*) documentada en [SRC-007], el runtime DEBE truncar o resumir semánticamente el historial de conversación:
   - Se eliminan las trazas de tool calls y stack traces fallidos generados entre $C_{target}$ y el punto de fallo.
   - Se inyecta una síntesis atómica de la lección aprendida (e.g., *"El parche X falló en la prueba Y con el error Z. No repita este patrón"*).
   - Se restaura el contador de tokens a su valor en $C_{target}$ más el coste del nuevo resumen inyectado.

---

## 6. ESQUEMAS DE DATOS TYPESCRIPT / PYDANTIC V2

Todo runtime y subsistema que implemente SPEC-03 DEBE adherirse a los siguientes contratos fuertemente tipados.

### 6.1 Contratos TypeScript (Tipado Estricto para Clientes, IDEs y Runtimes)

```typescript
/**
 * SPEC-03: Esquemas de Datos del Ciclo de Vida SWE y Compuertas HITL
 * Estándar Universal para Runtimes Agénticos
 */

export type UUIDv7 = string;
export type ISODateTime = string;
export type GitSHA = string;
export type MerkleHash = string;

/**
 * 8 Estados Normativos Exhaustivos de la FSM SWE
 */
export enum SWELifecycleState {
  INGESTION_IDLE = "INGESTION_IDLE",
  DISCOVERY_PLANNING = "DISCOVERY_PLANNING",
  SPECULATIVE_EXECUTION = "SPECULATIVE_EXECUTION",
  VERIFICATION_TESTING = "VERIFICATION_TESTING",
  HITL_GATE_SUSPENDED = "HITL_GATE_SUSPENDED",
  REMEDIATION_REFINEMENT = "REMEDIATION_REFINEMENT",
  PERSISTENCE_PUBLISHING = "PERSISTENCE_PUBLISHING",
  TERMINAL_COMPLETED = "TERMINAL_COMPLETED",
  TERMINAL_FAILED = "TERMINAL_FAILED",
  TERMINAL_ABORTED = "TERMINAL_ABORTED",
}

/**
 * Taxonomía de Irreversibilidad de Acciones
 */
export enum ActionIrreversibilityLevel {
  LEVEL_0_READ_ONLY_SPECULATIVE = 0,
  LEVEL_1_REVERSIBLE_MUTATION = 1,
  LEVEL_2_IRREVERSIBLE_DESTRUCTIVE = 2,
}

/**
 * Modos de Operación con RBAC (Roo Code / Cline Alignment)
 */
export enum AgentOperationalMode {
  ASK = "ASK",
  ARCHITECT = "ARCHITECT",
  CODE = "CODE",
  DEBUG = "DEBUG",
  TEST = "TEST",
}

/**
 * Evaluación de Predicados de Guarda
 */
export interface GuardPredicateResult {
  passed: boolean;
  guardName: string;
  evaluatedCondition: string;
  failureReason?: string;
  metadata?: Record<string, unknown>;
}

/**
 * Representación Atómica de una Acción de Herramienta
 */
export interface ProposedToolAction {
  actionId: UUIDv7;
  toolName: string;
  irreversibilityLevel: ActionIrreversibilityLevel;
  parameters: Record<string, unknown>;
  commandLine?: string;
  targetedFilePaths: string[];
  requiresNetworkAccess: boolean;
  externalHosts: string[];
}

/**
 * Evaluación del Radio de Impacto (Blast Radius)
 */
export interface BlastRadiusAssessment {
  riskScore: number; // Escala 0.0 a 10.0 (CVSS-like para operaciones SWE)
  filesCreated: string[];
  filesModified: string[];
  filesDeleted: string[];
  estimatedAffectedLines: number;
  externalAPIsInvolved: string[];
  securityImplications: string[];
}

/**
 * Payload para la Suspensión y Solicitud de Aprobación HITL
 */
export interface HITLApprovalRequest {
  requestId: UUIDv7;
  sessionId: UUIDv7;
  checkpointId: UUIDv7;
  createdAt: ISODateTime;
  timeoutSeconds: number;
  operationalMode: AgentOperationalMode;
  proposedAction: ProposedToolAction;
  blastRadius: BlastRadiusAssessment;
  diffUnified?: string;
  justificationReasoning: string;
}

/**
 * Decisiones Posibles del Operador Humano
 */
export enum HumanDecisionType {
  APPROVE = "APPROVE",
  REJECT = "REJECT",
  MODIFY = "MODIFY",
  ESCALATE = "ESCALATE",
}

/**
 * Respuesta Auditada del Operador Humano
 */
export interface HITLApprovalResponse {
  responseId: UUIDv7;
  requestId: UUIDv7;
  decidedAt: ISODateTime;
  operatorId: string;
  operatorRole: string;
  decision: HumanDecisionType;
  feedbackComments?: string;
  modifiedActionParameters?: Record<string, unknown>;
  modifiedDiffUnified?: string;
  escalationTargetRole?: string;
  cryptographicSignature?: string;
}

/**
 * Snapshot Inmutable de Checkpoint para Time-Travel
 */
export interface WorkspaceCheckpoint {
  checkpointId: UUIDv7;
  parentCheckpointId: UUIDv7 | null;
  threadId: UUIDv7;
  stepSequence: number;
  state: SWELifecycleState;
  createdAt: ISODateTime;
  workspaceMerkleRoot: MerkleHash;
  gitCommitSha: GitSHA;
  memoryStateHash: string;
  iterationCounters: {
    totalSteps: number;
    tokensConsumed: number;
    remediationRetries: number;
  };
  isArchivedBranch: boolean;
}

/**
 * Configuración del Runtime y Guardarraíles de la FSM
 */
export interface FSMRuntimeConfig {
  maxExecutionSteps: number;
  tokenBudgetLimit: number;
  maxRemediationRetries: number;
  defaultOperationalMode: AgentOperationalMode;
  enforceStrictHitlForLevel2: boolean;
  hitlTimeoutSeconds: number;
  checkpointPersistenceEngine: "postgres" | "sqlite" | "memory";
}
```

---

### 6.2 Modelos Pydantic v2 (Validación Estricta de Runtime y Serialización)

```python
"""
SPEC-03: Modelos Pydantic v2 para el Motor de Estados SWE y Compuertas HITL
Validación determinista en tiempo de ejecución.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum, IntEnum
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class SWELifecycleState(str, Enum):
    INGESTION_IDLE = "INGESTION_IDLE"
    DISCOVERY_PLANNING = "DISCOVERY_PLANNING"
    SPECULATIVE_EXECUTION = "SPECULATIVE_EXECUTION"
    VERIFICATION_TESTING = "VERIFICATION_TESTING"
    HITL_GATE_SUSPENDED = "HITL_GATE_SUSPENDED"
    REMEDIATION_REFINEMENT = "REMEDIATION_REFINEMENT"
    PERSISTENCE_PUBLISHING = "PERSISTENCE_PUBLISHING"
    TERMINAL_COMPLETED = "TERMINAL_COMPLETED"
    TERMINAL_FAILED = "TERMINAL_FAILED"
    TERMINAL_ABORTED = "TERMINAL_ABORTED"


class ActionIrreversibilityLevel(IntEnum):
    LEVEL_0_READ_ONLY_SPECULATIVE = 0
    LEVEL_1_REVERSIBLE_MUTATION = 1
    LEVEL_2_IRREVERSIBLE_DESTRUCTIVE = 2


class AgentOperationalMode(str, Enum):
    ASK = "ASK"
    ARCHITECT = "ARCHITECT"
    CODE = "CODE"
    DEBUG = "DEBUG"
    TEST = "TEST"


class HumanDecisionType(str, Enum):
    APPROVE = "APPROVE"
    REJECT = "REJECT"
    MODIFY = "MODIFY"
    ESCALATE = "ESCALATE"


class ProposedToolAction(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    action_id: UUID = Field(..., description="Identificador único de la acción")
    tool_name: str = Field(..., min_length=1, max_length=128)
    irreversibility_level: ActionIrreversibilityLevel = Field(...)
    parameters: Dict[str, Any] = Field(default_factory=dict)
    command_line: Optional[str] = Field(None, max_length=4096)
    targeted_file_paths: List[str] = Field(default_factory=list)
    requires_network_access: bool = Field(default=False)
    external_hosts: List[str] = Field(default_factory=list)


class BlastRadiusAssessment(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    risk_score: float = Field(..., ge=0.0, le=10.0, description="Métrica de riesgo operacional")
    files_created: List[str] = Field(default_factory=list)
    files_modified: List[str] = Field(default_factory=list)
    files_deleted: List[str] = Field(default_factory=list)
    estimated_affected_lines: int = Field(default=0, ge=0)
    external_apis_involved: List[str] = Field(default_factory=list)
    security_implications: List[str] = Field(default_factory=list)


class HITLApprovalRequest(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    request_id: UUID = Field(...)
    session_id: UUID = Field(...)
    checkpoint_id: UUID = Field(...)
    created_at: datetime = Field(...)
    timeout_seconds: int = Field(default=3600, gt=0)
    operational_mode: AgentOperationalMode = Field(...)
    proposed_action: ProposedToolAction = Field(...)
    blast_radius: BlastRadiusAssessment = Field(...)
    diff_unified: Optional[str] = Field(None, description="Parche unificado git diff")
    justification_reasoning: str = Field(..., min_length=10)

    @model_validator(mode="after")
    def verify_level2_consistency(self) -> HITLApprovalRequest:
        if self.proposed_action.irreversibility_level == ActionIrreversibilityLevel.LEVEL_2_IRREVERSIBLE_DESTRUCTIVE:
            if not self.justification_reasoning.strip():
                raise ValueError("Acciones de Nivel 2 exigen una justificación detallada y no vacía.")
        return self


class HITLApprovalResponse(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    response_id: UUID = Field(...)
    request_id: UUID = Field(...)
    decided_at: datetime = Field(...)
    operator_id: str = Field(..., min_length=1)
    operator_role: str = Field(..., min_length=1)
    decision: HumanDecisionType = Field(...)
    feedback_comments: Optional[str] = Field(None)
    modified_action_parameters: Optional[Dict[str, Any]] = Field(None)
    modified_diff_unified: Optional[str] = Field(None)
    escalation_target_role: Optional[str] = Field(None)
    cryptographic_signature: Optional[str] = Field(None)

    @model_validator(mode="after")
    def validate_decision_coherence(self) -> HITLApprovalResponse:
        if self.decision == HumanDecisionType.REJECT and not self.feedback_comments:
            raise ValueError("Rechazar una solicitud requiere obligatoriamente comentarios de retroalimentación.")
        if self.decision == HumanDecisionType.MODIFY and not (self.modified_action_parameters or self.modified_diff_unified):
            raise ValueError("La decisión MODIFY requiere parámetros o diff modificado.")
        if self.decision == HumanDecisionType.ESCALATE and not self.escalation_target_role:
            raise ValueError("La decisión ESCALATE requiere especificar el rol objetivo de escalamiento.")
        return self


class IterationCounters(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    total_steps: int = Field(default=0, ge=0)
    tokens_consumed: int = Field(default=0, ge=0)
    remediation_retries: int = Field(default=0, ge=0)


class WorkspaceCheckpoint(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    checkpoint_id: UUID = Field(...)
    parent_checkpoint_id: Optional[UUID] = Field(None)
    thread_id: UUID = Field(...)
    step_sequence: int = Field(..., ge=0)
    state: SWELifecycleState = Field(...)
    created_at: datetime = Field(...)
    workspace_merkle_root: str = Field(..., min_length=64, max_length=64, description="SHA-256 Merkle root")
    git_commit_sha: str = Field(..., min_length=40, max_length=40, description="SHA-1 Git commit format")
    memory_state_hash: str = Field(..., min_length=64, max_length=64)
    iteration_counters: IterationCounters = Field(...)
    is_archived_branch: bool = Field(default=False)


class FSMRuntimeConfig(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    max_execution_steps: int = Field(default=100, gt=0)
    token_budget_limit: int = Field(default=500_000, gt=1000)
    max_remediation_retries: int = Field(default=5, ge=0)
    default_operational_mode: AgentOperationalMode = Field(default=AgentOperationalMode.CODE)
    enforce_strict_hitl_for_level2: bool = Field(default=True)
    hitl_timeout_seconds: int = Field(default=3600, gt=0)
    checkpoint_persistence_engine: str = Field(default="postgres", pattern="^(postgres|sqlite|memory)$")
```

---

## 7. DIAGRAMAS MERMAID

### 7.1 FSM Lifecycle: Diagrama de Transición de Estados Completo
El siguiente diagrama modela exhaustivamente los 8 estados normativos, sus compuertas condicionales, ciclos de remediación y transiciones terminales.

```mermaid
stateDiagram-v2
    [*] --> INGESTION_IDLE: E_init
    
    INGESTION_IDLE --> DISCOVERY_PLANNING: g_task_valid & g_env_ok
    INGESTION_IDLE --> TERMINAL_FAILED: Invalid Task / Error

    DISCOVERY_PLANNING --> SPECULATIVE_EXECUTION: E_plan_ready [Sin Compuerta Plan]
    DISCOVERY_PLANNING --> HITL_GATE_SUSPENDED: E_plan_ready [g_hitl_plan_gate = True]
    DISCOVERY_PLANNING --> TERMINAL_FAILED: Fatal Error / Abort

    state SPECULATIVE_EXECUTION {
        [*] --> ShadowWorkspace_Isolated
        ShadowWorkspace_Isolated --> Atomic_Edits_LSP_Check
        Atomic_Edits_LSP_Check --> Level2_Intercept: Accion Nivel 2 Detectada
        Atomic_Edits_LSP_Check --> Spec_Pass: Compilacion y Linters OK
        Atomic_Edits_LSP_Check --> Spec_Fail: Errores Sintacticos
    }

    SPECULATIVE_EXECUTION --> HITL_GATE_SUSPENDED: Level2_Intercept (E_hitl_required)
    SPECULATIVE_EXECUTION --> VERIFICATION_TESTING: Spec_Pass (E_spec_pass)
    SPECULATIVE_EXECUTION --> REMEDIATION_REFINEMENT: Spec_Fail (E_spec_fail)

    state VERIFICATION_TESTING {
        [*] --> Run_Regression_Tests
        Run_Regression_Tests --> Assertions_Passed: Tests 100% OK
        Run_Regression_Tests --> Assertions_Failed: Tests Fallan
    }

    VERIFICATION_TESTING --> PERSISTENCE_PUBLISHING: Assertions_Passed [Sin HITL Gate]
    VERIFICATION_TESTING --> HITL_GATE_SUSPENDED: Assertions_Passed [g_hitl_publish_gate = True]
    VERIFICATION_TESTING --> REMEDIATION_REFINEMENT: Assertions_Failed (E_tests_failed & R_count < R_max)
    VERIFICATION_TESTING --> TERMINAL_FAILED: R_count >= R_max (E_budget_exhausted)

    state HITL_GATE_SUSPENDED {
        [*] --> Persist_Checkpoint_WAL
        Persist_Checkpoint_WAL --> Await_Human_Decision
        Await_Human_Decision --> Approved: E_hitl_approved
        Await_Human_Decision --> Rejected: E_hitl_rejected
        Await_Human_Decision --> Modified: E_hitl_modified
        Await_Human_Decision --> Aborted: E_user_abort / Timeout
    }

    HITL_GATE_SUSPENDED --> PERSISTENCE_PUBLISHING: Approved [Destino = Publicacion]
    HITL_GATE_SUSPENDED --> SPECULATIVE_EXECUTION: Approved [Destino = Ejecucion Nivel 2]
    HITL_GATE_SUSPENDED --> REMEDIATION_REFINEMENT: Rejected / Modified
    HITL_GATE_SUSPENDED --> TERMINAL_ABORTED: Aborted

    state REMEDIATION_REFINEMENT {
        [*] --> Evaluate_Failure_Feedback
        Evaluate_Failure_Feedback --> Prune_Context_Tokens
        Prune_Context_Tokens --> Plan_Remedy_Step
    }

    REMEDIATION_REFINEMENT --> SPECULATIVE_EXECUTION: E_remedy_step (R_count < R_max)
    REMEDIATION_REFINEMENT --> TERMINAL_FAILED: E_budget_exhausted (R_count >= R_max)

    PERSISTENCE_PUBLISHING --> TERMINAL_COMPLETED: E_publish_ok (Commit Exitoso)
    PERSISTENCE_PUBLISHING --> TERMINAL_FAILED: E_fatal_error (Git Conflict / Network Fail)

    TERMINAL_COMPLETED --> [*]
    TERMINAL_FAILED --> [*]
    TERMINAL_ABORTED --> [*]
```

---

### 7.2 HITL Gate Approval Workflow: Diagrama de Secuencia de Aprobación
El siguiente diagrama detalla la interacción entre el Agente, el Motor FSM, el Almacén de Checkpoints, el Analizador de Blast Radius y el Operador Humano.

```mermaid
sequenceDiagram
    autonumber
    participant Agent as SWE Agent (Worker)
    participant Engine as FSM Runtime Engine
    participant Store as Checkpoint Store (WAL)
    participant Analyzer as Blast Radius Analyzer
    participant UI as Human Reviewer (IDE/CLI)

    Agent->>Engine: emit_tool_action(action="git push", level=2)
    Engine->>Engine: evaluate_guard(g_level2_action_detected)
    Note over Engine: Condición de Nivel 2 detectada.<br/>¡Ejecución Confinada!
    Engine->>Store: create_checkpoint(state="HITL_GATE_SUSPENDED", WAL=True)
    Store-->>Engine: checkpoint_persisted(checkpoint_id="C_104")
    
    Engine->>Analyzer: compute_blast_radius(action, shadow_workspace)
    Analyzer-->>Engine: blast_radius_report(risk_score=8.5, files, endpoints)
    
    Engine->>UI: dispatch_approval_request(HITLApprovalRequest)
    Note over Agent,Engine: Subproceso Suspendido.<br/>Sin consumo de CPU ni busy-wait.
    
    alt Operador aprueba sin cambios (APPROVE)
        UI->>Engine: submit_decision(decision="APPROVE", signature="sig_valid")
        Engine->>Store: update_checkpoint(status="APPROVED")
        Engine->>Agent: resume_execution(authorized=True)
        Agent->>Engine: execute_physical_action()
    else Operador rechaza con retroalimentación (REJECT)
        UI->>Engine: submit_decision(decision="REJECT", feedback="No usar force push")
        Engine->>Engine: transition(to="REMEDIATION_REFINEMENT")
        Engine->>Agent: resume_with_feedback(feedback_text)
    else Operador edita en caliente (MODIFY)
        UI->>Engine: submit_decision(decision="MODIFY", patch="diff_edited")
        Engine->>Store: apply_patch_to_checkpoint(checkpoint_id="C_104")
        Engine->>Engine: transition(to="VERIFICATION_TESTING")
        Engine->>Agent: resume_with_modified_state()
    else Timeout de Espera Expirado
        Engine->>Engine: handle_timeout(hitl_timeout_seconds)
        Engine->>Store: mark_checkpoint(status="ABORTED_TIMEOUT")
        Engine->>Engine: transition(to="TERMINAL_ABORTED")
        Engine->>Agent: terminate_subprocesses()
    end
```

---

### 7.3 Time-Travel Rollback & Branching: Diagrama de Reversión y Poda de Contexto
El siguiente diagrama ilustra cómo el sistema gestiona los checkpoints en un árbol DAG inmutable, retrocede a un estado estable previo y bifurca la nueva ejecución podando tokens degradados.

```mermaid
flowchart TD
    subgraph Execution_History ["Historial Inmutable de Checkpoints (DAG)"]
        C0["C0: Ingestión & Head SHA"] --> C1["C1: Plan de Trabajo Base"]
        C1 --> C2["C2: Edición Especulativa (Shadow)"]
        C2 --> C3["C3: Suite de Pruebas Fallida (Error Regresión)"]
        
        %% Rollback Path
        C3 -.->|"Time-Travel Rollback Triggered (g_remedy_left = True)"| C1
        
        %% Forking Alternative Branch
        C1 ==>|"Bifurcación: Nueva Ruta Refinada"| C4["C4: Re-Planificación con Contexto Podado"]
        C4 --> C5["C5: Edición Especulativa 2"]
        C5 --> C6["C6: Pruebas 100% Passed"]
        C6 --> C7["C7: Publicación & Commit Atomic"]
    end

    subgraph State_Restoration ["Acciones Físicas de Restauración en Rollback"]
        R1["1. Git Working Tree Reset / Merkle Rehydration a Hash de C1"]
        R2["2. Poda de Tokens: Invalida logs y trazas intermedias de C2 y C3"]
        R3["3. Inyección de Síntesis Causal: Lección aprendida de fallo"]
        R4["4. Preservación Auditada: C2 y C3 se marcan 'is_archived_branch=True'"]
    end

    C3 -.-> R1
    R1 --> R2
    R2 --> R3
    R3 --> R4
    R4 ==> C4

    classDef normal fill:#f9f9f9,stroke:#333,stroke-width:2px;
    classDef failed fill:#ffcccc,stroke:#cc0000,stroke-width:2px;
    classDef success fill:#d4edda,stroke:#28a745,stroke-width:2px;
    classDef action fill:#e2e3e5,stroke:#383d41,stroke-width:1px;

    class C0,C1,C2,C4,C5 normal;
    class C3 failed;
    class C6,C7 success;
    class R1,R2,R3,R4 action;
```

---

## 8. TRAZABILIDAD Y MATRIZ DE EVIDENCIAS ([SRC-ID])

La siguiente matriz certifica el mapeo exhaustivo entre cada sección normativa de SPEC-03 y las fuentes primarias del catálogo de Oleada 1 (`wave1_sources_catalog.md`).

| Sección / Componente de SPEC-03 | ID Fuente | Nivel de Autoridad | Mecanismo Arquitectónico Incorporado |
| :--- | :--- | :--- | :--- |
| **FSM, Checkpointing & Breakpoints** (§2.1, §4.1, §5.1) | `[SRC-001]` | Tier 1 (LangChain AI) | Arquitectura de FSM determinista, interfaces `BaseCheckpointSaver`, interrupción asíncrona mediante `interrupt()`, límite de recursión (`recursion_limit`) y bifurcación time-travel. |
| **Pipeline Interceptor & Control de Bucles** (§2.4, §4.1) | `[SRC-004]` | Tier 1 (Microsoft) | Pipeline de interceptores `IFunctionInvocationFilter` para evaluación Zero Trust de tool calls y tope duro de invocaciones con `MaximumAutoInvokeAttempts`. |
| **Patrón Evaluator-Optimizer & Poda de Contexto** (§2.2, §5.3) | `[SRC-007]` | Tier 1 (Anthropic Research) | Formalización de bucles evaluador-optimizador en remediación de código y mitigación de degradación de atención (*context rot*) mediante poda agresiva de historial en rollbacks. |
| **Prevención de Exceso de Agencia (OWASP LLM06)** (§3.3, §4.2) | `[SRC-022]` | Tier 1 (OWASP Foundation) | Clasificación de acciones destructivas de Nivel 2, principio de menor privilegio (PoLP), sandboxing de terminales y veto obligatorio HITL para mitigar LLM06. |
| **Gobernanza de Autonomía y Supervisión Humana** (§1.3, §3.3, §4.3) | `[SRC-023]` | Tier 1 (NIST) | Marcos NIST AI RMF 1.0 y NIST AI 600-1 (Generative AI Profile): funciones GOVERN y MANAGE, definición formal de fronteras de autonomía y retención del control humano antes de desplegar código. |
| **Agent-Computer Interface (ACI) & Edición Atómica** (§2.2, §3.1) | `[SRC-030]` | Tier 1 (Princeton / NeurIPS) | Sustitución de consolas libres por interfaces ACI ergonómicas: visor paginado (100 líneas) para mitigar sobrecarga de tokens, comandos de edición atómica por líneas y linters en caliente. |
| **Pipeline de Fases Rígidas & Bounded Remediations** (§2.2, §2.4) | `[SRC-035]` | Tier 1 (UIUC / Agentless) | Enfoque determinista modular: separación rígida entre localización jerárquica de fallos, generación de parches y verificación sintáctica/regresión, eliminando loops caóticos. |
| **Aprobación Granular HITL & Diff Viewer Side-by-Side** (§2.2, §4.2) | `[SRC-065]` | Tier 1 (Cline Bot Team) | Bucle Plan-and-Act con permisos HITL granulares para lecturas/escrituras/comandos, visor de diffs lado a lado antes de persistir, captura de return codes y stderr de terminal. |
| **RBAC Contextual y Modos Especializados** (§3.2, §6.1) | `[SRC-066]` | Tier 2 (Roo Code Core Team) | Arquitectura de modos (`Code`, `Architect`, `Ask`, `Debug`, `Test`) que restringen dinámicamente el conjunto de herramientas disponibles según la fase operativa del agente. |
| **Shadow Workspaces & Speculative Execution** (§2.2, §3.1, §5.1) | `[SRC-069]` | Tier 1 (Cursor / Anysphere) | Infraestructura de Shadow Workspaces para aislar ediciones tentativas del espacio de trabajo del usuario, validación con LSP en segundo plano e indexación incremental por Árboles de Merkle. |

---
**FIN DE LA ESPECIFICACIÓN TÉCNICA SPEC-03**