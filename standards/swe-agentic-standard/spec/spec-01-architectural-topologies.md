# SPEC-01: INVARIANTES ARQUITECTÓNICOS Y TOPOLOGÍAS DE EJECUCIÓN EN SISTEMAS AGÉNTICOS SWE

**Documento:** `standards/swe-agentic-standard/spec/spec-01-architectural-topologies.md`  
**Estado:** Proposed Standard (Normativo)  
**Versión:** 1.0.0-DRAFT  
**Fecha:** 2026-10-03  
**Dominio:** SWE Agentic Standard - Arquitectura de Sistemas y Topologías de Ejecución  
**Mapeo de Evidencias:** `[SRC-001]`, `[SRC-002]`, `[SRC-003]`, `[SRC-004]`, `[SRC-005]`, `[SRC-006]`, `[SRC-007]`, `[SRC-009]`, `[SRC-035]`, `[SRC-038]`, `[SRC-052]`, `[SRC-053]`, `[SRC-067]`, `[SRC-068]`

---

## 1. ESTADO Y ALCANCE NORMATIVO (RFC 2119)

### 1.1 Naturaleza y Propósito
El presente documento constituye la especificación prescriptiva obligatoria para el diseño, instanciación, acoplamiento y gobierno del plano de control en sistemas agénticos orientados a la Ingeniería de Software (SWE). Define los cinco invariantes arquitectónicos fundamentales, la taxonomía formal de las cinco topologías de ejecución admitidas, la matriz de derivación algorítmica para la selección topológica y los contratos tipados de traspaso inter-agente (*handoffs*).

### 1.2 Conformidad de Términos Normativos
Las palabras clave **DEBE** (*MUST*), **NO DEBE** (*MUST NOT*), **REQUERIDO** (*REQUIRED*), **DEBERÁ** (*SHALL*), **NO DEBERÁ** (*SHALL NOT*), **DEBERÍA** (*SHOULD*), **NO DEBERÍA** (*SHOULD NOT*), **RECOMENDADO** (*RECOMMENDED*), **PUEDE** (*MAY*) y **OPCIONAL** (*OPTIONAL*) en este documento deben interpretarse según lo estipulado en [RFC 2119] e [RFC 8174].

### 1.3 Los Cinco Invariantes Arquitectónicos Fundamentales

Todo sistema agéntico SWE que reclame conformidad con este estándar DEBE satisfacer incondicionalmente los siguientes cinco invariantes:

#### [INV-01] Invariante de Terminación Acotada (Bounded Execution Invariant)
1. Todo grafo, bucle de razonamiento, pipeline o cadena conversacional DEBE definir de forma estricta y determinista un límite superior de iteración ($N_{max} \in \mathbb{N}^+$), denominado `recursion_limit` o `max_auto_invoke_attempts`.
2. El agotamiento del presupuesto $N_{max}$ DEBE provocar una excepción tipada `ExecutionBudgetExceededException` y la transición forzada a un estado terminal seguro o a una compuerta de escalado humano.
3. Se PROHÍBE terminantemente la existencia de transiciones cíclicas libres de guardas semánticas o temporales (`timeout`).

#### [INV-02] Invariante de Aislamiento de Estado y Canales Tipados (State Isolation & Scoping Invariant)
1. El estado compartido entre agentes DEBE estar particionado en canales fuertemente tipados definidos mediante esquemas inmutables (JSON Schema 2020-12, Zod o Pydantic v2).
2. Ningún agente secundario PODRÁ mutar de forma directa el contexto global del orquestador; toda mutación DEBE canalizarse mediante operadores de reducción puros (*reducers*) o emisiones explícitas de eventos tipados.
3. Se PROHÍBE la inyección de contexto desestructurado o cadenas de texto libre para transferir el estado operativo y las variables del sistema entre agentes.

#### [INV-03] Invariante de Persistencia Transaccional y Reanudabilidad (Durability & Time-Travel Invariant)
1. Cada transición de estado entre nodos o pasos de ejecución DEBE registrarse atómicamente en un almacenamiento persistente duradero (*Checkpointer*).
2. El sistema DEBE permitir la reconstrucción determinista del estado (*Time Travel Debugging*) y la bifurcación (*forking*) de la ejecución a partir de cualquier snapshot de checkpoint previamente persistido.
3. El motor de persistencia DEBE implementar almacenamiento diferencial de canales (*delta channels*) para prevenir la sobrecarga cuadrática $O(N^2)$ en el almacenamiento y transmisión de trazas conversacionales.

#### [INV-04] Invariante de Contención y Aislamiento de Ejecución (Sandboxing & Execution Isolation Invariant)
1. Toda invocación de herramientas que involucre ejecución de comandos shell, compilación, transpilación, formateo de código o ejecución de pruebas unitarias DEBE realizarse dentro de un sandbox estricto (contenedor OCI aislado, microVM o entorno de ejecución ephemeral sin privilegios de red no autorizados).
2. El orquestador DEBE desacoplar la capa de inteligencia (LLM) del ejecutor físico, prohibiendo la ejecución de comandos arbitrarios en el host del motor agéntico.

#### [INV-05] Invariante de Conservación de Contexto y Anti-Rot (Context Preservation & Anti-Rot Invariant)
1. El flujo de mensajes inter-agente DEBE estructurarse para mitigar la degradación de atención (*context rot*).
2. Las tareas compuestas DEBEN descomponerse de forma que los agentes subordinados operen con ventanas de contexto podadas y restringidas al alcance mínimo necesario para su rol (Principio de Mínimo Privilegio Cognitivo).
3. Los artefactos de ingeniería (diffs unificados, AST, logs de prueba) DEBEN transferirse como referencias duraderas a recursos estructurados o archivos en disco, nunca duplicando la totalidad del contenido en bruto en cada turno del prompt.

---

## 2. TAXONOMÍA FORMAL DE TOPOLOGÍAS DE EJECUCIÓN

Se definen formalmente las cinco topologías admitidas en sistemas de ingeniería de software agéntica.

```
                           +----------------------------------------+
                           |  TAXONOMÍA FORMAL DE TOPOLOGÍAS SWE    |
                           +----------------------------------------+
                               |        |         |        |        |
         +---------------------+        |         |        |        +---------------------+
         |                              |         |        |                              |
         v                              v         v        v                              v
+------------------+         +------------+ +-------+ +------------------+     +--------------------+
| A. FSM / Graph   |         | B. EDA     | | C. AM | | D. Det. Pipeline |     | E. SOP Org. / Comm |
| Cíclico Dirigido |         | Workflows  | | Actor | | (Agentless)      |     | (MetaGPT/ChatDev)  |
+------------------+         +------------+ +-------+ +------------------+     +--------------------+
```

---

### 2.1 Topología A: Máquinas de Estado Finito y Grafos Cíclicos Dirigidos (FSM / Directed Cyclic Graphs)
*Evidencias primarias:* `[SRC-001]`, `[SRC-009]`, `[SRC-052]`, `[SRC-053]`.

#### 2.1.1 Formalización Matemática
Un Grafo Agéntico Cíclico se define como una 6-tupla:
$$\mathcal{G}_{FSM} = \langle V, E, \mathcal{S}, \Delta, v_0, V_{term} \rangle$$
- $V = \{v_1, v_2, \dots, v_n\}$: Conjunto finito de nodos de cómputo (agentes especializados o invocadores de herramientas).
- $\mathcal{S}$: Espacio de estados fuertemente tipado, descompuesto en canales discretos $\{c_1, c_2, \dots, c_m\}$.
- $E \subseteq V \times V$: Conjunto de aristas dirigidas que representan transiciones viables.
- $\Delta: V \times \mathcal{S} \to V \times \mathcal{S}$: Función de transición de estado determinista o condicional:
  $$\Delta(v_i, s) = (v_j, s')$$
  donde $s' = \bigoplus_{k=1}^m \text{reducer}_k(s.c_k, \delta.c_k)$, siendo $\bigoplus$ la aplicación atómica de reductores de canal.
- $v_0 \in V$: Nodo inicial de entrada.
- $V_{term} \subset V$: Conjunto de estados terminales normativos (`END`).

#### 2.1.2 Primitivas Operativas Obligatorias
1. **Canales Delta Fuertemente Tipados:** Los canales de estado DEBEN declarar operadores de agregación asociativos (e.g., `operator.add` para listas de mensajes, `lambda x, y: y` para sobrescritura de valores escalares).
2. **Checkpointer Transaccional:** Cada evaluación de un nodo $v_i$ DEBE persistir un snapshot atómico $Snap_t = \langle t, v_i, s', \text{checkpoint\_id}, \text{parent\_id} \rangle$ antes de despachar el siguiente nodo.
3. **Compuerta de Interrupción (HITL Breakpoint):** El motor DEBE permitir declarar aristas estáticas o condicionales con la primitiva `interrupt(payload)`. La ejecución DEBE suspenderse, liberar los recursos computacionales y esperar una señal externa autenticada que provea la resolución del estado para reanudar el ciclo.
4. **Guarda de Recursión Acotada:** El planificador DEBE decrementar un contador monótono en cada paso de transición, abortando la ejecución si $\text{step\_count} > \text{recursion\_limit}$.

#### 2.1.3 Contrato Operativo
- **Precondiciones:**
  1. El estado inicial $s_0 \in \mathcal{S}$ DEBE validar contra el esquema formal del grafo sin campos indefinidos en canales requeridos.
  2. El parámetro `recursion_limit` DEBE estar explícitamente fijado ($1 \le \text{recursion\_limit} \le 100$).
  3. El motor de persistencia (*Checkpointer*) DEBE encontrarse conectado y en estado transaccional verificado.
- **Postcondiciones:**
  1. El grafo finaliza en $v \in V_{term}$ garantizando la invariancia de estado final persistido.
  2. Todas las operaciones de escritura en disco o en el repositorio realizadas durante los nodos intermedios quedan registradas en el árbol de checkpoints.
- **Modos de Fallo & Mitigación:**
  - *Bucle Infinito de Reparación:* Ocurre cuando dos nodos alternan la detección y corrección sin converger. *Mitigación:* Contador de visitas por arista; si una arista dirigida se transita más de $K$ veces consecutivas sin reducción en el delta de errores, se fuerza la transición a un nodo de escalado.

---

### 2.2 Topología B: Arquitectura Dirigida por Eventos (EDA - Event-Driven Architecture)
*Evidencias primarias:* `[SRC-002]`, `[SRC-005]`.

#### 2.2.1 Formalización Matemática
Un flujo reactivo agéntico se modela como un sistema reactivo asíncrono:
$$\mathcal{G}_{EDA} = \langle \mathcal{E}, \mathcal{H}, \mathcal{Q}, \mathcal{C} \rangle$$
- $\mathcal{E}$: Álgebra de eventos tipados $\{e \mid e: \text{Type}_e(D)\}$, donde $D$ es el payload inmutable del evento.
- $\mathcal{H}$: Conjunto de funciones controladoras (*Steps*) desacopladas $\{h_1, h_2, \dots, h_p\}$ asociadas a decoradores de suscripción ($\text{Trigger}: \mathcal{E} \to \mathcal{H}$).
- $\mathcal{Q}$: Cola de eventos asíncrona priorizada y distribuida.
- $\mathcal{C}$: Contexto de ejecución transaccional compartido provisto de primitivas de aislamiento.

#### 2.2.2 Primitivas Operativas Obligatorias
1. **Emisión y Consumo Tipado:** Todo paso (`@step`) DEBE recibir exactamente una instancia de evento tipado $e_{in} \in \mathcal{E}$ y retornar $0, 1$ o $N$ eventos tipados $e_{out} \in \mathcal{E}$.
2. **Patrón Fan-Out (Despacho Concurrente):** La emisión de un evento $e_{broadcast}$ suscribe y activa concurrentemente múltiples manejadores independientes $h_a, h_b, \dots, h_k$ ejecutándose en tareas asíncronas no bloqueantes.
3. **Patrón Fan-In y Sincronización de Barrera (Multi-Event Join):** Para coordinar tareas asíncronas paralelas (e.g., ejecución paralela de linter, suite de pruebas unitarias y análisis estático de seguridad), el controlador receptor DEBE implementar una primitiva de agregación determinista (`ctx.collect_events(ev, [EventA, EventB, EventC])`). La ejecución del paso receptor QUEDA BLOQUEADA hasta que la totalidad de los eventos esperados hayan sido recolectados en el contexto.
4. **Evento Terminal Canónico:** La terminación del flujo DEBE producirse exclusivamente mediante la emisión de una instancia formal de `StopEvent(result)`.

#### 2.2.3 Contrato Operativo
- **Precondiciones:**
  1. Todos los tipos de eventos emitidos DEBEN estar registrados en el registro de tipos del bus de eventos.
  2. Los manejadores concurrentes DEBEN ser idempotentes respecto al estado del contexto compartido.
- **Postcondiciones:**
  1. No DEBEN quedar eventos huérfanos sin procesar en la cola $\mathcal{Q}$ tras la emisión de `StopEvent`.
  2. Todos los streams de eventos emitidos durante el procesamiento DEBEN cerrarse ordenadamente.
- **Modos de Fallo & Mitigación:**
  - *Deadlock en Fan-In:* Uno de los eventos requeridos por la barrera de sincronización nunca se emite por fallo catastrófico en un sub-paso. *Mitigación:* Toda barrera `collect_events` DEBE incorporar un temporizador hard-deadline (`timeout_seconds`); ante el vencimiento, se emite un `TimeoutEvent` compensatorio.

---

### 2.3 Topología C: Modelo de Actores Asíncrono y Distribuido (Actor Model)
*Evidencias primarias:* `[SRC-003]`, `[SRC-052]`.

#### 2.3.1 Formalización Matemática
El sistema se compone de una constelación de agentes que satisfacen formalmente el Modelo de Actores de Hewitt/Agha:
$$\mathcal{M}_{Actor} = \{ \mathcal{A}_1, \mathcal{A}_2, \dots, \mathcal{A}_k \}$$
donde cada actor $\mathcal{A}_i = \langle \text{Id}_i, \sigma_i, \mathcal{M}box_i, \mathcal{B}_i \rangle$:
- $\text{Id}_i \in \text{AgentAddress}$: Identificador unívoco y enrutable en una red distribuida.
- $\sigma_i$: Estado privado estrictamente encapsulado. Queda prohibida la compartición de memoria o referencias directas a $\sigma_i$ con otros actores.
- $\mathcal{M}box_i$: Cola de mensajería asíncrona (FIFO con soporte de prioridades).
- $\mathcal{B}_i$: Comportamiento (*Behavior*) reactivo ante la recepción de un mensaje $m$:
  1. Enviar una cantidad finita de mensajes a direcciones conocidas.
  2. Crear una cantidad finita de actores subordinados.
  3. Designar el comportamiento que asumirá para el siguiente mensaje procesado.

#### 2.3.2 Primitivas Operativas Obligatorias
1. **Paso de Mensajes Desacoplado:** La comunicación entre actores se realiza exclusivamente por valor mediante mensajes serializables (JSON / Protobuf) a través del bus de mensajería (`autogen-core`).
2. **Canales de Suscripción Temática (Pub/Sub Topics):** Los actores DEBEN poder suscribirse a temas broadcast (e.g., `topic:code-review-feed`, `topic:build-failures`) o recibir comunicaciones punto a punto directas (*point-to-point RPC*).
3. **Agent Harness y Sandboxing:** Cada actor que requiera ejecutar herramientas de software (compilación, git, tests) DEBE residir dentro de un arnés de agente (*Agent Harness*) desacoplado que actúa como proxy seguro hacia contenedores de ejecución aislados (`DockerCommandLineCodeExecutor`).
4. **Trazabilidad Abierta (Distributed Tracing):** Cada mensaje DEBE propagar el contexto W3C TraceContext (`traceparent`, `tracestate`) para su ingestión unificada en sistemas OpenTelemetry.

#### 2.3.3 Contrato Operativo
- **Precondiciones:**
  1. El Runtime del sistema de actores DEBE registrar y verificar la alcanzabilidad de las direcciones de los actores antes del envío.
  2. Cada mensaje DEBE cumplir la especificación de esquema tipado correspondiente al canal de destino.
- **Postcondiciones:**
  1. El procesamiento de un mensaje en la casilla de correo es transaccional; los mensajes con fallos no recuperables se enrutan a una cola de mensajes no entregados (*Dead Letter Queue* - DLQ).
- **Modos de Fallo & Mitigación:**
  - *Desbordamiento de Mailbox (Backpressure Failure):* Ocurre cuando un agente crítico (e.g., Code Reviewer) procesa a menor velocidad de la que los agentes generadores emiten. *Mitigación:* Activación obligatoria de límites de cola con política de descarte reactiva o retro-presión (*Reactive Streams backpressure*).

---

### 2.4 Topología D: Pipelines Deterministas por Fases (Deterministic Phased Pipelines)
*Evidencias primarias:* `[SRC-007]`, `[SRC-035]`, `[SRC-038]`.

#### 2.4.1 Formalización Matemática
Un pipeline determinista por fases modela la resolución de ingeniería no como un agente libre en bucle iterativo, sino como un grafo acíclico dirigido rígido (DAG) en el cual los puntos de decisión y bifurcación están gobernados por código determinista, análisis estático y pruebas objetivas:
$$\mathcal{P}_{Det} = \Phi_1 \xrightarrow{\delta_1} \Phi_2 \xrightarrow{\delta_2} \dots \xrightarrow{\delta_{k-1}} \Phi_k$$
donde cada fase $\Phi_j$ es una transformación controlada:
$$\Phi_j: \mathcal{I}_j \to \mathcal{O}_j$$
y cada función de transición $\delta_j$ es una guarda lógica puramente algorítmica (código convencional sin inferencia LLM en el plano de control).

#### 2.4.2 Estructura Canónica Obligatoria (Patrón Agentless)
Para tareas de resolución de bugs (Bug Fixing) y mantenimiento, el pipeline DEBE estructurarse en tres fases discretas:

1. **Fase 1: Localización Jerárquica de Fallos (Hierarchical Fault Localization):**
   - *Sub-paso 1.1 (Nivel Repositorio / Archivos):* Selección algorítmica de archivos candidatos combinando recuperación semántica (BM25 + Dense Retrieval) y extracción de símbolos del árbol de sintaxis abstracta (AST).
   - *Sub-paso 1.2 (Nivel Estructural / Clase y Función):* Extracción de esqueletos de código (*Skeleton Retrieval* eliminando cuerpos de funciones no relevantes) para aislar la región candidata exacta.
   - *Sub-paso 1.3 (Nivel Línea de Código):* Identificación de los rangos de edición mediante modelos de inferencia acotados.

2. **Fase 2: Generación de Parches con Muestreo Paralelo (Parallel Patch Sampling):**
   - El sistema NO realiza edición interactiva multi-turno sobre el archivo.
   - Invoca $M$ generaciones paralelas independientes del parche con temperaturas discretas ($T \in [0.2, 0.8]$), produciendo un conjunto de parches candidatos $\Pi = \{\pi_1, \pi_2, \dots, \pi_M\}$.

3. **Fase 3: Validación y Filtrado Determinista (Syntactic & Regression Gating):**
   - *Filtro 3.1:* Validación sintáctica estricta (AST parsing). Si el parche rompe la sintaxis, se descarta inmediatamente.
   - *Filtro 3.2:* Ejecución aislada de la suite de pruebas unitarias existentes (regresión). Todo parche que introduzca regresiones es purgado.
   - *Filtro 3.3:* Ejecución de pruebas de reproducción del bug.
   - *Selección Final:* Selección determinista del parche óptimo que minimice la complejidad ciclomática y el número de líneas alteradas ($L_0$-norm del diff).

#### 2.4.3 Contrato Operativo
- **Precondiciones:**
  1. El repositorio base DEBE compilar limpiamente y la suite de pruebas base DEBE pasar al 100% previo al inicio del pipeline.
  2. La descripción del problema o issue DEBE estar tipada y disponible en el contexto inicial.
- **Postcondiciones:**
  1. El parche de salida DEBE estar formateado en Unified Diff (`udiff`) estricto.
  2. El coste total de tokens y dólares DEBE estar acotado por un factor constante $O(1)$ proporcional a $M$ (número de muestras), eliminando el riesgo de explosión presupuestaria de los bucles interactivos.
- **Modos de Fallo & Mitigación:**
  - *Cuello de Botella de Localización:* Fallo en identificar el archivo defectuoso en la Fase 1 condena irremediablemente las Fases 2 y 3. *Mitigación:* Si la confianza de localización calculada cae bajo un umbral empírico $\theta_{loc} < 0.65$, el pipeline DEBE abortar inmediatamente antes de consumir tokens de muestreo en la Fase 2.

---

### 2.5 Topología E: Topologías Organizacionales SOP y Diálogo Comunicativo (SOP Organizational & Communicative Topologies)
*Evidencias primarias:* `[SRC-004]`, `[SRC-067]`, `[SRC-068]`.

#### 2.5.1 Formalización Matemática
Se fundamenta en el principio axiomático **"Code = SOP(Team)"** ([SRC-067]). El proceso de ingeniería se modela como una organización formal dividida en roles especializados guiados por Procedimientos Operativos Estándar (SOPs):
$$\mathcal{SOP}_{Org} = \langle \mathcal{R}, \mathcal{P}ool, \Sigma_{Artifacts}, \Psi_{ChatChain} \rangle$$
- $\mathcal{R} = \{R_{PM}, R_{Architect}, R_{ProjectManager}, R_{Engineer}, R_{QA}\}$: Conjunto de perfiles agénticos funcionalmente diferenciados.
- $\mathcal{P}ool$: Pool de mensajes global asíncrono basado en un bus Pub/Sub donde los mensajes se publican con metadatos de rol y temas.
- $\Sigma_{Artifacts}$: Conjunto de especificaciones y artefactos formales estructurados (Documento de Requisitos PRD, Diagramas Mermaid de clases/secuencia, Interfaces OpenAPI/TypeScript, Diffs, Informes de Prueba).
- $\Psi_{ChatChain}$: Secuencia de sub-conversaciones estructuradas bajo un modelo en cascada (*Waterfall* o iterativo): $\text{Designing} \to \text{Coding} \to \text{Testing} \to \text{Documenting}$.

#### 2.5.2 Primitivas Operativas Obligatorias
1. **Desalucinación Comunicativa (Communicative Dehallucination):** En cada nodo del Chat-Chain, la producción del artefacto NO se realiza de manera unilateral. Se DEBE instanciar un diálogo multi-turno simétrico entre dos agentes pares (e.g., `Programmer` $\leftrightarrow$ `Code Reviewer`, o `Architect` $\leftrightarrow$ `Engineer`). El agente revisor desafía activamente supuestos, coherencia de interfaces, dependencias inexistentes y faltantes lógicos, mitigando la tasa de alucinación antes de tocar el entorno físico.
2. **Filtrado de Mensajes por Rol:** Para erradicar el ruido en la ventana de contexto, cada rol $R_i$ DEBE tener un filtro de suscripción estricto que determine qué artefactos del `MessagePool` son incorporados a su memoria de trabajo, impidiendo la lectura de conversaciones internas entre otros pares que no conciernan a su interfaz de entrega.
3. **Formalización de Salidas en Artefactos Rigurosos:** Queda terminantemente PROHIBIDO el paso de instrucciones informales entre fases; las salidas de una fase DEBEN ser artefactos estructurados parseables (e.g., esquemas JSON, especificaciones de arquitectura validadas o diffs atómicos).

#### 2.5.3 Contrato Operativo
- **Precondiciones:**
  1. Cada agente del equipo DEBE disponer de una descripción formal de responsabilidades, restricciones y esquemas de entrada/salida (*Role Binding*).
  2. Los contratos de interfaz entre fases (e.g., Arquitectura a Código) DEBEN estar formalizados en esquemas de validación previa.
- **Postcondiciones:**
  1. Al finalizar el Chat-Chain, el artefacto resultante cuenta con la aprobación explícita firmada de los agentes revisores involucrados en el diálogo.
- **Modos de Fallo & Mitigación:**
  - *Bucle de Cumplidos Estériles / Adulación Mutua:* Los agentes en diálogo entran en un bucle conversacional sin aportar valor sustantivo ("Estoy de acuerdo", "Gracias, excelente observación"). *Mitigación:* Se DEBE fijar un límite determinista de turnos de diálogo ($K \le 3$) y aplicar analizadores deterministas de contenido; si un turno no introduce cambios en el artefacto propuesto, el debate se declara convergente de forma automática.

---

## 3. MATRIZ DE DECISIÓN ARQUITECTÓNICA

### 3.1 Criterios de Evaluación y Espacio de Variables

La selección de la topología de ejecución DEBE realizarse mediante la cuantificación del vector de características de la tarea:
$$\mathbf{X}_{task} = \langle \mathcal{U}, \mathcal{S}_{repo}, \mathcal{B}_{cost}, \mathcal{V}_{tests}, \mathcal{L}_{lat}, \mathcal{H}_{hitl} \rangle$$

1. **Incertidumbre de Requisitos ($\mathcal{U} \in [0, 1]$):** Grado de ambigüedad en el requerimiento. $\mathcal{U} \to 0$ indica incidencia aislada con función objetivo explícita y test de fallo; $\mathcal{U} \to 1$ indica desarrollo greenfield sin restricciones cerradas.
2. **Escala y Complejidad del Repositorio ($\mathcal{S}_{repo}$):** Medido en KLOC y densidad de dependencias cruzadas (Archivos afectados: $\le 2$ [Baja], $3-10$ [Media], $> 10$ [Alta]).
3. **Presupuesto Máximo de Cómputo ($\mathcal{B}_{cost}$):** Presupuesto financiero asignado a la tarea (Bajo: $\le \$1.00$ USD; Medio: $\$1.00 - \$5.00$ USD; Alto: $> \$5.00$ USD).
4. **Disponibilidad de Oráculos de Verificación ($\mathcal{V}_{tests} \in \{0, 1\}$):** $1$ si el proyecto cuenta con infraestructura de pruebas automatizadas funcionales y estables; $0$ en caso contrario.
5. **Restricción de Latencia ($\mathcal{L}_{lat}$):** `Interactive` (asistente en IDE en tiempo real, $< 30$s) vs `Batch/Asynchronous` (pipeline en CI/CD o tarea nocturna).
6. **Requisito de Intervención Humana ($\mathcal{H}_{hitl} \in \{0, 1\}$):** $1$ si la acción puede implicar efectos colaterales irreversibles (producción, base de datos, dependencias externas).

---

### 3.2 Matriz Cuantitativa Comparativa de Topologías

| Dimensión de Evaluación | A. FSM / Directed Graph | B. Event-Driven (EDA) | C. Actor Model | D. Deterministic Pipeline | E. SOP Organizational |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Determinismo en el Flujo** | Alto | Medio-Alto | Medio | **Extremo (100%)** | Medio-Bajo |
| **Coste Medio por Tarea** | Medio-Alto ($2.00-$5.00) | Medio ($1.50-$3.50) | Alto ($3.00-$8.00) | **Mínimo ($\le \$0.70$)** | Elevado ($5.00-$15.00) |
| **Tolerancia a Escala / Concurrencia** | Media | **Extrema** | **Extrema** | Media | Baja-Media |
| **Resiliencia ante Bucles Infinitos** | Alta (Recursion Limit) | Alta (Timeout / Join) | Media (Mailbox/DLQ) | **Inmune por Diseño** | Media (Turn Limit) |
| **Capacidad de Time Travel / Replay** | **Nativa (Checkpointer)** | Compleja (Event Log) | Compleja (Event Store)| Trivial (Por Fases) | Media (Audit Log) |
| **Aptitud para Human-in-the-Loop** | **Nativa (`interrupt`)** | Alta (Gate Events) | Media (Async RPC) | Baja | Alta (Review Phase) |
| **Eficiencia de Contexto (Anti-Rot)** | Alta (Delta Channels) | Alta (Payload Event) | Alta (Isol. Memory) | **Máxima (Skeleton Ref)**| Media (SOP Filtering) |
| **Idoneidad SWE Principal** | Refactorización guiada y CI/CD | Validaciones concurrentes | Plataformas multi-agente distribuidas | **Bug Fixing aislado en repositorios (SWE-bench)** | Desarrollo de módulos greenfield de punta a punta |

---

### 3.3 Reglas de Derivación Algorítmica

El orquestador del sistema DEBE ejecutar el siguiente árbol de derivación algorítmica para determinar la topología obligatoria:

```
SI (Tarea == "Bug Fixing" O Tarea == "Aislamiento de Incidencia") Y (V_tests == 1) Y (B_cost <= $1.00 USD)
    --> DERIVAR: [Topología D: Deterministic Phased Pipeline (Patrón Agentless)]
    FUNDAMENTO: Maximiza tasa de resolución por dólar ([SRC-035]) erradicando desvíos de razonamiento.

SI (Tarea == "Validación Multidimensional Concurrente" [Linting + SAST + Pruebas de Carga + Tests Unitarios])
    --> DERIVAR: [Topología B: Event-Driven Architecture (EDA)]
    FUNDAMENTO: El patrón Fan-Out / Fan-In garantiza ejecución paralela no bloqueante con barrera de sincronización ([SRC-005]).

SI (H_hitl == 1) O (Requiere "Time Travel Debugging" / Reanudabilidad Transaccional tras Aprobación Humana)
    --> DERIVAR: [Topología A: FSM / Directed Graph con Checkpointing Duradero]
    FUNDAMENTO: BaseCheckpointSaver e interrupt() proveen garantías ACID de preservación de estado ([SRC-001], [SRC-053]).

SI (U >= 0.7) Y (S_repo == "Alta" O Tarea == "Desarrollo Greenfield Integral / Feature Completa")
    --> DERIVAR: [Topología E: SOP Organizational & Communicative Chat-Chain]
    FUNDAMENTO: La descomposición por roles y la desalucinación comunicativa mitigan omisiones arquitectónicas ([SRC-067], [SRC-068]).

SI (Sistema == "Plataforma Distribuida de Microservicios Agénticos" Concurrente y Heterogénea)
    --> DERIVAR: [Topología C: Actor Model con Mailboxes y Sandboxing Aislado]
    FUNDAMENTO: Desacopla la infraestructura física, habilita direccionamiento unívoco y contención estricta ([SRC-003]).
```

---

## 4. CONTRATOS DE HANDOFF Y PROTOCOLOS DE COMUNICACIÓN INTER-AGENTE

Todo intercambio de control, delegación o transferencia de artefactos entre agentes DEBE efectuarse mediante contratos estructurados tipados en TypeScript, bajo el protocolo estándar de *Handoff Envelope*.

### 4.1 Definición del Handoff Envelope y Modelos de Datos

```typescript
/**
 * SPEC-01: Esquemas Canónicos de Contratos Inter-Agente y Handoffs.
 * Obligatorio para todo sistema agéntico compatible con el estándar SWE.
 */

export type AgentId = string;
export type TraceId = string;
export type CheckpointId = string;

export enum ExecutionTopologyType {
  FSM_GRAPH = "FSM_GRAPH",
  EVENT_DRIVEN = "EVENT_DRIVEN",
  ACTOR_MODEL = "ACTOR_MODEL",
  DETERMINISTIC_PIPELINE = "DETERMINISTIC_PIPELINE",
  SOP_ORGANIZATIONAL = "SOP_ORGANIZATIONAL"
}

export enum TaskPriority {
  LOW = "LOW",
  NORMAL = "NORMAL",
  HIGH = "HIGH",
  CRITICAL_HOTFIX = "CRITICAL_HOTFIX"
}

/**
 * Metadatos de presupuesto acotado para prevenir bucles divergentes [INV-01].
 */
export interface ExecutionBudget {
  readonly maxTokens: number;
  readonly tokensConsumed: number;
  readonly maxWallClockSeconds: number;
  readonly elapsedSeconds: number;
  readonly maxIterationSteps: number;
  readonly currentIterationStep: number;
}

/**
 * Contexto de trazabilidad distribuida compatible con OpenTelemetry / W3C TraceContext.
 */
export interface DistributedTraceContext {
  readonly traceId: TraceId;
  readonly spanId: string;
  readonly parentSpanId?: string;
  readonly baggage: Record<string, string>;
}

/**
 * Especificación formal de un artefacto de ingeniería generado.
 */
export interface SWEArtifactPayload {
  readonly artifactId: string;
  readonly artifactType: "UNIFIED_DIFF" | "AST_SPEC" | "TEST_REPORT" | "REQUIREMENTS_PRD" | "OPENAPI_DEF" | "REPO_MAP" | "FAULT_LOCALIZATION" | "EPISODIC_MEMORY_LOG";
  readonly targetFiles: readonly string[];
  readonly rawContentUri?: string; // URI a disco/blob para mitigar Context Rot [INV-05]
  readonly inlineContentSnippet?: string; // Poda estricta de contexto
  readonly contentChecksumSha256: string;
  readonly verificationPassed: boolean;
}

/**
 * Sobre estándar de transferencia y delegación (Handoff Envelope).
 */
export interface HandoffEnvelope<TContext = Record<string, unknown>> {
  readonly envelopeVersion: "1.1.0";
  readonly handoffId: string;
  readonly sourceAgent: AgentId;
  readonly targetAgent: AgentId;
  readonly currentLifecycleState: SWELifecycleState;
  readonly topology: ExecutionTopologyType;
  readonly timestampUtc: string; // ISO 8601 UTC
  readonly traceContext: DistributedTraceContext;
  readonly budget: ExecutionBudget;
  readonly checkpointRef?: CheckpointId;
  readonly scopedContext: TContext;
  readonly artifacts: readonly SWEArtifactPayload[];
}

/**
 * Respuesta estructurada ante el resultado de un Handoff.
 */
export interface HandoffReceipt {
  readonly handoffId: string;
  readonly acknowledged: boolean;
  readonly targetAgent: AgentId;
  readonly executionStatus: "ACCEPTED" | "REJECTED_PRECONDITION" | "DELEGATION_ABORTED" | "ESCALATED_HUMAN";
  readonly reason?: string;
  readonly nextCheckpointRef?: CheckpointId;
}
```

---

### 4.2 Contratos de Precondición y Postcondición para Handoffs

Toda delegación de control entre dos agentes $A_1 \to A_2$ DEBE validar las siguientes aserciones formales antes y después de la invocación:

#### Contrato de Precondición: `assertPreHandoff(envelope: HandoffEnvelope)`
1. **Presupuesto Válido:**
   $$\text{budget.currentIterationStep} < \text{budget.maxIterationSteps}$$
   $$\text{budget.tokensConsumed} < \text{budget.maxTokens}$$
2. **Integridad Criptográfica de Artefactos:**
   $$\forall a \in \text{envelope.artifacts}: \text{SHA256}(a.\text{content}) == a.\text{contentChecksumSha256}$$
3. **Validación Sintáctica de Esquema:**
   El objeto `scopedContext` DEBE validar satisfactoriamente contra el esquema JSON declarado para el rol del `targetAgent`. Si la validación falla, la transición se RECHAZA con código `PRECONDITION_SCHEMA_VIOLATION`.
4. **Aislamiento de Secretos:**
   El envelope NO DEBE contener variables de entorno sensibles, tokens de API en texto plano o credenciales en ningún campo del payload.

#### Contrato de Postcondición: `assertPostHandoff(receipt: HandoffReceipt)`
1. **Compromiso de Checkpoint:**
   Si la topología es `FSM_GRAPH`, `receipt.nextCheckpointRef` DEBE ser un identificador duradero existente en el `Checkpointer`.
2. **Determinismo de Retorno:**
   Si la delegación es rechazada (`acknowledged == false`), el control DEBE retornar obligatoriamente al `sourceAgent` original o al nodo de escalado de la topología sin pérdida de estado.

---

### 4.3 Protocolo de Manejo de Excepciones y Rechazos

Se definen los códigos de error estandarizados que DEBEN retornar las recepciones de handoff fallidas:

```typescript
export enum HandoffErrorCode {
  PRECONDITION_BUDGET_EXHAUSTED = "ERR_HANDOFF_BUDGET_EXHAUSTED",
  PRECONDITION_SCHEMA_VIOLATION = "ERR_HANDOFF_SCHEMA_VIOLATION",
  PRECONDITION_CHECKSUM_MISMATCH = "ERR_HANDOFF_CHECKSUM_MISMATCH",
  EXECUTION_CYCLE_DETECTED = "ERR_HANDOFF_CYCLE_DETECTED",
  SANDBOX_VIOLATION = "ERR_HANDOFF_SANDBOX_VIOLATION",
  SECURITY_POLICY_BLOCKED = "ERR_HANDOFF_SECURITY_POLICY_BLOCKED"
}
```

---

## 5. DIAGRAMAS ARQUITECTÓNICOS MERMAID

### 5.1 Diagrama 1: FSM / Directed Graph con Checkpointing e Interrupción HITL
Topología para refactorizaciones complejas y flujos con persistencia transaccional ([SRC-001], [SRC-053]).

```mermaid
flowchart TD
    StartNode(["Inicio: Issue Recibido"]) --> InitState["Init State & Canales Tipados"]
    InitState --> Checkpoint1[("CheckpointSaver: Snap 0")]
    Checkpoint1 --> CodeAnalyzer["Node: Code Analyzer"]
    
    CodeAnalyzer --> Checkpoint2[("CheckpointSaver: Snap 1")]
    Checkpoint2 --> Planner["Node: Refactor Planner"]
    
    Planner --> Checkpoint3[("CheckpointSaver: Snap 2")]
    Checkpoint3 --> SafetyDecision{"¿Acción Crítica o Destructiva?"}
    
    SafetyDecision -- "Sí (HITL Activo)" --> InterruptNode["interrupt(approval_request)"]
    InterruptNode --> HumanApproval{"Aprobación Humana"}
    
    HumanApproval -- "Aprobado / Mutado" --> PatchApplier["Node: Patch Applier (Sandbox)"]
    HumanApproval -- "Rechazado" --> Planner
    
    SafetyDecision -- "No" --> PatchApplier
    
    PatchApplier --> Checkpoint4[("CheckpointSaver: Snap 3")]
    Checkpoint4 --> TestVerifier["Node: Test & Regression Runner"]
    
    TestVerifier --> VerificationCheck{"¿Pruebas 100% OK?"}
    VerificationCheck -- "Sí" --> EndNode(["Estado Terminal: END (Merge Ready)"])
    VerificationCheck -- "No y Pasos < Limite" --> CodeAnalyzer
    VerificationCheck -- "No y Pasos >= Limite" --> EscalationEnd(["Terminación Forzada: Budget Exceeded"])
```

---

### 5.2 Diagrama 2: Event-Driven Architecture (EDA) con Fan-Out y Fan-In
Topología de validación reactiva asíncrona concurrente ([SRC-002], [SRC-005]).

```mermaid
flowchart LR
    EventIn["PatchGeneratedEvent"] --> Dispatcher["Event Bus / Orchestrator"]
    
    subgraph FanOutParallel ["Procesamiento Concurrente (Fan-Out)"]
        Dispatcher --> StepLint["@step: Linter & Format Checker"]
        Dispatcher --> StepSec["@step: SAST Security Scanner"]
        Dispatcher --> StepUnit["@step: Unit Test Suite Runner"]
    end
    
    StepLint --> Ev1["LintCompletedEvent"]
    StepSec --> Ev2["SecurityScanCompletedEvent"]
    StepUnit --> Ev3["UnitTestCompletedEvent"]
    
    subgraph FanInBarrier ["Barrera de Sincronización (Fan-In)"]
        Ev1 --> Barrier["ctx.collect_events(...)"]
        Ev2 --> Barrier
        Ev3 --> Barrier
    end
    
    Barrier --> AggregatorStep["@step: Quality Gate Aggregator"]
    AggregatorStep --> StopEv["StopEvent(PipelineResult)"]
```

---

### 5.3 Diagrama 3: Actor Model con Mailboxes y Agent Harness
Topología desacoplada distribuida basada en actores con sandboxing físico ([SRC-003], [SRC-052]).

```mermaid
flowchart TB
    subgraph OrchestratorRuntime ["Actor Model Runtime (autogen-core)"]
        ActorA["Actor: Issue Triage\n(Address: triage-agent-01)"]
        ActorB["Actor: Software Architect\n(Address: arch-agent-01)"]
        ActorC["Actor: Code Implementer\n(Address: coder-agent-01)"]
        
        PubSubBus(("Asynchronous Pub/Sub Message Bus\n& Distributed Trace Router"))
        
        ActorA <-->|"Async Message"| PubSubBus
        ActorB <-->|"Async Message"| PubSubBus
        ActorC <-->|"Async Message"| PubSubBus
    end
    
    subgraph IsolationBoundary ["Sandboxing Boundary"]
        ActorC -->|"gRPC / RPC Command"| AgentHarness["Agent Harness Container Proxy"]
        AgentHarness --> DockerSandbox["Docker / OCI Execution Sandbox\n(DockerCommandLineCodeExecutor)"]
        DockerSandbox --> TestEngine["Git / Compilador / PyTest Engine"]
    end
```

---

### 5.4 Diagrama 4: Deterministic Phased Pipeline (Patrón Agentless)
Topología rígida para resolución de incidencias en repositorios ([SRC-035]).

```mermaid
flowchart TD
    subgraph Phase1 ["Fase 1: Localización Jerárquica de Fallos"]
        InputIssue["Issue Description + Git Head"] --> RepoSearch["Recuperación Léxica y Semántica"]
        RepoSearch --> ASTSkeleton["Skeleton Retrieval (AST Class/Def Trimming)"]
        ASTSkeleton --> CandidateLocations["Identificación de Rangos de Líneas Exactas"]
    end
    
    subgraph Phase2 ["Fase 2: Muestreo Paralelo de Parches"]
        CandidateLocations --> SamplerEngine["Parallel Candidate Patch Sampler\n(Muestras M = 10, Temp = 0.2 a 0.8)"]
        SamplerEngine --> PatchPool["Pool de Parches Candidatos [P_1 ... P_M]"]
    end
    
    subgraph Phase3 ["Fase 3: Filtrado y Validación Determinista"]
        PatchPool --> SyntaxGate{"Filtro 3.1:\nAST Parseable"}
        SyntaxGate -- "Falla" --> DropPatch["Descartar Parche"]
        SyntaxGate -- "Pasa" --> RegressGate{"Filtro 3.2:\nSuite de Regresión"}
        RegressGate -- "Regresión" --> DropPatch
        RegressGate -- "Pasa" --> ReproGate{"Filtro 3.3:\nTest de Reproducción"}
        ReproGate -- "Superado" --> OptimalSelector["Selección Óptima:\nMin Complejidad Ciclo & L0-diff"]
    end
    
    OptimalSelector --> FinalPatch["Parche Final Aprobado (Unified Diff)"]
```

---

### 5.5 Diagrama 5: SOP Organizational & Communicative Dehallucination
Topología organizacional multi-rol con debate de desalucinación ([SRC-067], [SRC-068]).

```mermaid
sequenceDiagram
    autonumber
    participant PM as Product Manager
    participant Arch as System Architect
    participant Prog as Programmer
    participant Rev as Code Reviewer
    participant QA as QA Engineer

    Note over PM, Arch: Fase: Designing & Requisitos
    PM->>Arch: Entrega de PRD Estructurado (JSON)
    loop Communicative Dehallucination (Diseño)
        Arch->>PM: Desafía Supuestos y Ambigüedades
        PM->>Arch: Refina Casos de Borde
    end
    Arch->>Prog: Entrega Diagrama de Clases + OpenAPI Spec

    Note over Prog, Rev: Fase: Coding & Peer Review
    Prog->>Rev: Propuesta Preliminar de Código (Diff)
    loop Communicative Dehallucination (Revisión Estática)
        Rev->>Prog: Detección de Falso Supuesto / Omisión Sintáctica
        Prog->>Rev: Corrección de Implementación Atómica
    end
    Rev-->>Prog: Aprobación Formal de Código

    Note over Prog, QA: Fase: Testing & Autoreparación
    Prog->>QA: Despliegue en Entorno de Pruebas
    QA->>QA: Ejecución de Test Suite Dinámica
    alt Pruebas Fallidas
        QA->>Prog: Feedback de Fallo con Stacktrace
        Prog->>QA: Parche Correctivo Refactorizado
    else Pruebas Exitosas
        QA->>PM: Aprobación y Cierre de SOP
    end
```

---

### 5.6 Diagrama 6: Árbol de Decisión para Derivación de Topología

```mermaid
flowchart TD
    Q0{"¿Tipo de Tarea Principal?"}
    
    Q0 -- "Bug Fixing / Incidencia Acotada" --> Q1{"¿Tests Unitarios Disponibles y B_cost <= $1.00?"}
    Q1 -- "Sí" --> TopD["TOPOLOGÍA D:\nDeterministic Phased Pipeline (Agentless)"]
    Q1 -- "No" --> TopA["TOPOLOGÍA A:\nFSM / Directed Cyclic Graph"]
    
    Q0 -- "Validación Concurrente / CI/CD" --> TopB["TOPOLOGÍA B:\nEvent-Driven Architecture (EDA)"]
    
    Q0 -- "Desarrollo Greenfield / Feature Completa" --> Q2{"¿Incertidumbre Alta (U >= 0.7) y Roles Separados?"}
    Q2 -- "Sí" --> TopE["TOPOLOGÍA E:\nSOP Organizational & Communicative Dehallucination"]
    Q2 -- "No" --> TopA
    
    Q0 -- "Sistema Distribuido / Multi-Agente Heterogéneo" --> TopC["TOPOLOGÍA C:\nActor Model (Asynchronous Mailboxes)"]
    
    TopA --> InvariantsCheck["Verificación de 5 Invariantes Obligatorios [INV-01 a INV-05]"]
    TopB --> InvariantsCheck
    TopC --> InvariantsCheck
    TopD --> InvariantsCheck
    TopE --> InvariantsCheck
    InvariantsCheck --> SystemDeployed(["Sistema Agéntico Validado"])
```

---

## 6. TRAZABILIDAD Y MATRIZ DE EVIDENCIAS ([SRC-ID])

### 6.1 Matriz de Trazabilidad Cruzada

A continuación se indexa cada requerimiento normativo, invariante y topología contra las fuentes primarias autorizadas del catálogo de la Oleada 1:

| Componente de la Especificación | Fuente Primaria | Aportación Técnica Concreta Integrada en SPEC-01 |
| :--- | :--- | :--- |
| **Topología A (FSM / Graph), [INV-01], [INV-03]** | `[SRC-001]` LangGraph Core | Modelo de StateGraph, canales tipados, `recursion_limit` como guarda anti-bucle y checkpoints transaccionales. |
| **Topología B (EDA), [INV-02]** | `[SRC-002]` CrewAI Runtime | Paradigma reactivo de flujos (@listen/@router) y capas de memoria desacopladas. |
| **Topología C (Actor Model), [INV-04]** | `[SRC-003]` AutoGen v0.4+ | Arquitectura asíncrona de actores con mailboxes (`autogen-core`) y `DockerCommandLineCodeExecutor`. |
| **[INV-01], Filtros Zero-Trust** | `[SRC-004]` Semantic Kernel | Middleware pipelines (`IFunctionInvocationFilter`), `MaximumAutoInvokeAttempts` y `TerminationStrategy`. |
| **Topología B (EDA), Fan-Out / Fan-In** | `[SRC-005]` LlamaIndex Workflows | Manejadores `@step`, bifurcación paralela, barrera de sincronización `ctx.collect_events` y `StopEvent`. |
| **Contratos de Handoff (Sección 4)** | `[SRC-006]` OpenAI Agents SDK | Primitivas formales de delegación (`Handoffs`) tipados, preservación de contexto y guardrails Pydantic. |
| **Topología D (Pipelines), [INV-05]** | `[SRC-007]` Anthropic Research | Distinción crítica Workflows vs Agents, 5 patrones canónicos y principio de mínima complejidad viable. |
| **Compuertas HITL, [INV-04]** | `[SRC-009]` Google ADK | Motor de grafo declarativo con puntos de interrupción HITL y especificación de seguridad Zero-Trust. |
| **Topología D (Agentless), Matriz Decisión**| `[SRC-035]` Agentless Paper | Superioridad de pipelines jerárquicos deterministas frente a agentes autónomos en SWE-bench ($0.70 vs $2.50+). |
| **Taxonomía SWE, Riesgos de Cadena de Suministro** | `[SRC-038]` Systematic Review TOSEM | Mapeo de agentes a fases del ciclo de software y mitigación de deuda técnica/CWEs en código generado. |
| **FSM Deterministas, Gobierno de Memoria** | `[SRC-052]` MSFT DevBlogs | Grafos de transición deterministas para erradicar debates infinitos y patrón de Agent Harness seguro. |
| **Time Travel Debugging, [INV-03]** | `[SRC-053]` LangChain Forum / Blog | Persistencia paso a paso duradera (PostgresSaver), delta channels $O(1)$ y replay post-mortem de bucles. |
| **Topología E (SOP), Message Pool** | `[SRC-067]` MetaGPT | Axioma "Code = SOP(Team)", pool de mensajes asíncrono con esquemas Pydantic y artefactos estructurados. |
| **Topología E, Desalucinación Comunicativa** | `[SRC-068]` ChatDev | Chat-Chain (*Designing* -> *Coding* -> *Testing*) y desalucinación comunicativa vía diálogos multi-turno en parejas. |

---

### 6.2 Registro Analítico de Compromisos de Diseño (Design Trade-Offs)

1. **Reemplazo de Agentes Autónomos Libres por Pipelines Deterministas en Bug Fixing Localizado:**
   - *Decisión:* Conforme a la evidencia empírica de `[SRC-035]` y `[SRC-037]`, se prescribe la Topología D sobre la Topología A/C para tareas de aislamiento de fallos con suites de prueba existentes. Los agentes interactivos libres incurren en una tasa de desvío (*drift*) del plan superior al 40% y triplican el coste de tokens sin incrementar el índice de resolución en benchmarks estandarizados.
2. **Eliminación de Acumulación Cuadrática de Mensajes (Anti-Context Rot):**
   - *Decisión:* Conforme a `[SRC-007]` y `[SRC-053]`, se prohíbe el reenvío completo de la historia conversacional en el estado del grafo; se impone el uso de canales delta y referencias a URIs en disco para el traspaso de código y diffs masivos (`[INV-05]`).
3. **Imposición de Sandboxing Físico Fuera del Proceso Orquestador:**
   - *Decisión:* Conforme a `[SRC-003]` y `[SRC-009]`, todo ejecutor de comandos DEBE residir en un contenedor o sandbox independiente del proceso Python/Node.js del orquestador, mitigando vulnerabilidades de ejecución remota de código arbitrario (*RCE*) causadas por inyecciones en dependencias de prueba (`[INV-04]`).

---
*Fin de la Especificación Normativa SPEC-01.*