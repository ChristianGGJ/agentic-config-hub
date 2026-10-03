# SPEC-04: PATRONES COGNITIVOS Y RECUPERACIÓN CONTEXTUAL DE CÓDIGO EN SISTEMAS SWE

## 1. ESTADO Y ALCANCE NORMATIVO (RFC 2119)

### 1.1 Estado del Documento, Versión y Vigencia
- **Identificador Único:** `SPEC-SWE-04-COG-RETRIEVAL`
- **Versión:** 1.0.0 (Normative Wave 1 Baseline)
- **Fecha de Emisión:** 2026-10-02
- **Área Temática:** Patrones de Razonamiento, Bucles de Decisión, Recuperación Estructural y Auto-Reparación de Código
- **Estado Normativo:** Estándar Prescriptivo Obligatorio

### 1.2 Convenciones de Palabras Clave RFC 2119 / RFC 8174
Los términos normativos **DEBE** (*MUST*), **NO DEBE** (*MUST NOT*), **REQUERIDO** (*REQUIRED*), **DEBERÁ** (*SHALL*), **NO DEBERÁ** (*SHALL NOT*), **DEBERÍA** (*SHOULD*), **NO DEBERÍA** (*SHOULD NOT*), **RECOMENDADO** (*RECOMMENDED*), **PUEDE** (*MAY*) y **OPCIONAL** (*OPTIONAL*) en este documento deben interpretarse según lo estipulado en BCP 14 ([RFC 2119], [RFC 8174]) cuando aparezcan en mayúsculas sostenidas.

### 1.3 Alcance Operativo y Delimitación de Fronteras
Esta especificación define los requisitos arquitectónicos, algorítmicos y de contratos de datos para la implementación de:
1. Bucles cognitivos y motores de inferencia en agentes de software (ReAct, Reflexion, Self-Debugging, Self-Refine, Plan-and-Solve y CodeAct).
2. Motores de recuperación de contexto estático y relacional de repositorios basados en Concrete Syntax Trees (CST) mediante Tree-sitter y PageRank personalizado (Repo-Map).
3. Algoritmos de fragmentación semántica estructural (cAST) y recuperación iterativa entre archivos (RepoCoder).
4. Procedimientos deterministas de localización jerárquica de fallos (*Hierarchical Fault Localization*) y pipelines de autocorrección asistida por ejecución en sandbox.

Esta norma **NO DEBE** aplicarse a herramientas interactivas de chat de uso general que carezcan de capacidades de lectura, mutación o ejecución de código en repositorios estructurados.

### 1.4 Requisitos de Conformidad del Sistema y Runtimes
Cualquier sistema SWE agéntico que reclame conformidad con `SPEC-04` **DEBE**:
1. Implementar al menos un bucle cognitivo formalizado en la Sección 2, garantizando mitigación determinista de ciclos infinitos mediante límites de recursión ($N_{max}$) y detección de hashes de estado.
2. Contar con un subsistema de indexación y empaquetamiento de contexto guiado por sintaxis concreta (Tree-sitter) y compresión por presupuesto de tokens conforme a la Sección 3.
3. Incorporar un protocolo de localización jerárquica de anomalías y validación en dos etapas (estática y dinámica) antes de emitir cualquier parche a control de versiones conforme a la Sección 4.
4. Serializar e intercambiar el estado y memoria del agente utilizando estrictamente los contratos de datos de la Sección 5.

---

## 2. TAXONOMÍA Y FORMALIZACIÓN DE BUCLES COGNITIVOS SWE

### 2.1 Bucle ReAct (Reasoning and Acting) para Ingeniería de Software
El bucle ReAct en ingeniería de software **DEBE** operar como una máquina de estados discretos donde el agente intercala recursivamente pasos de razonamiento interno (*Thought*), emisión de comandos (*Action*) y captura de retroalimentación del entorno (*Observation*) ([SRC-025], [SRC-030]).

```
  ┌────────────────────────────────────────────────────────┐
  │                        Context c_t                     │
  └───────────────────────────┬────────────────────────────┘
                              ▼
  ┌────────────────────────────────────────────────────────┐
  │                 Thought Generator (th_t)               │
  │            th_t = f_LLM(c_t, H_{t-1})                  │
  └───────────────────────────┬────────────────────────────┘
                              ▼
  ┌────────────────────────────────────────────────────────┐
  │                 Action Dispatcher (a_t)                │
  │              a_t = g_LLM(th_t, c_t, A)                 │
  └───────────────────────────┬────────────────────────────┘
                              ▼
  ┌────────────────────────────────────────────────────────┐
  │                Environment Sandbox / OS                │
  │            o_t = Execute(a_t) in Runtime               │
  └───────────────────────────┬────────────────────────────┘
                              ▼
  ┌────────────────────────────────────────────────────────┐
  │              Observation Sanitizer & Pruner            │
  │           o_t^pruned = Truncate(o_t, M_tokens)         │
  └───────────────────────────┬────────────────────────────┘
                              │
                              └───────► c_{t+1} = Update(c_t, th_t, a_t, o_t^pruned)
```

#### 2.1.1 Formalización Matemática del Espacio de Estados
Sea $\mathcal{T}_t = (c_1, th_1, a_1, o_1, \dots, c_t, th_t, a_t, o_t)$ la trayectoria operativa hasta el turno $t$.
1. **Contexto Inicial:** $c_1 \in \mathcal{C}$ comprende la descripción de la incidencia (Issue/Task), el mapa del repositorio (Repo-Map) y las directrices del sistema.
2. **Pensamiento Interno:** $th_t \sim P_{\theta}(th \mid c_t, \mathcal{T}_{t-1})$ formula una hipótesis deductiva o inductiva sobre la localización del defecto o el plan de modificación.
3. **Acción Operativa:** $a_t \sim P_{\theta}(a \mid th_t, c_t, \mathcal{T}_{t-1})$ emite una llamada a herramienta tipada $a_t \in \mathcal{A}$.
4. **Observación del Entorno:** $o_t = \text{Env}(a_t)$ captura la salida del sistema operativo, compilador o harness de tests.
5. **Transición de Contexto:** $c_{t+1} = \Gamma(c_t, th_t, a_t, \text{Prune}(o_t))$.

#### 2.1.2 Restricciones Normativas y Mitigación de Bucles
1. **Límite de Recursión ($N_{max}$):** El sistema **DEBE** imponer un límite estricto $N_{max} \in [15, 50]$ iteraciones por tarea. Al alcanzar $N_{max}$, el agente **DEBE** abortar la trayectoria y reportar estado de fallo o solicitar intervención humana.
2. **Detección de Ciclos Idénticos:** El sistema **DEBE** computar un hash criptográfico SHA-256 de la tupla de acción y parámetros:
   $$H_t = \text{SHA256}(a_t.\text{name} \mathbin{\Vert} \text{CanonicalJSON}(a_t.\text{arguments}))$$
   Si $H_t = H_{t-1} = H_{t-2}$, el sistema **DEBE** interceptar la ejecución, inyectar una advertencia determinista de estancamiento (*Deadlock Warning*) en $o_t$ y forzar una bifurcación de razonamiento.
3. **Compresión y Poda de Observaciones (*Context Rot Mitigation*):** La salida estándar (`stdout`/`stderr`) de cualquier comando $a_t$ que supere un umbral $L_{max}$ (fijado por defecto en 100 líneas o 2,000 tokens) **DEBE** ser podada deterministamente preservando los primeros 25 renglones, un marcador explícito `[... N líneas omitidas por exceder presupuesto ...]` y los últimos 75 renglones ([SRC-030]).

---

### 2.2 Bucle Reflexion (Aprendizaje por Refuerzo Verbal)
El bucle Reflexion **DEBE** implementarse en entornos donde el espacio de acciones requiere memoria episódica a través de múltiples intentos de resolución sin mutación de pesos neuronales ([SRC-026]).

```
                       ┌─────────────────────────┐
                       │  Episodic Memory M_ep   │
                       └────────────┬────────────┘
                                    │ (r_1, ..., r_{k-1})
                                    ▼
┌──────────────┐   Trial k    ┌───────────┐  Trajectory \tau_k   ┌─────────────┐
│ Problem Spec ├─────────────►│   Actor   ├─────────────────────►│  Evaluator  │
└──────────────┘              │   (LLM)   │                      │ (Compiler / │
                              └─────▲─────┘                      │  Test Suite)│
                                    │                            └──────┬──────┘
                                    │                                   │ Binary/Scalar
                                    │                                   │ Score & Logs
                                    │   Reflection r_k                  ▼
                              ┌─────┴───────────┐    Fail        ┌─────────────┐
                              │  Self-Reflector │◄───────────────┤  Pass / Fail│
                              │      (LLM)      │                │  Threshold  │
                              └─────────────────┘                └──────┬──────┘
                                                                        │ Success
                                                                        ▼
                                                                 ┌─────────────┐
                                                                 │ Commit / PR │
                                                                 └─────────────┘
```

#### 2.2.1 Componentes de la Tríada
1. **Actor ($\mathcal{A}$):** Genera la trayectoria de resolución $\tau_k = (a_1^k, o_1^k, \dots, a_m^k, o_m^k)$ condicionado por la memoria episódica $M_{ep}$.
2. **Evaluador ($\mathcal{E}$):** Función determinista $\mathcal{E}(\tau_k) \to (S_k, \Omega_k)$ que ejecuta la suite de pruebas o análisis estático, donde $S_k \in \{0, 1\}$ denota el éxito binario y $\Omega_k$ captura el vector de diagnósticos de error.
3. **Auto-Reflexión ($\mathcal{R}$):** Modelo de lenguaje que procesa la trayectoria fallida $\tau_k$, la señal $\Omega_k$ y la memoria previa para sintetizar una lección verbal abstracta:
   $$r_k = \mathcal{R}(\text{Prompt}_{\text{reflect}}, \text{Task}, \tau_k, \Omega_k)$$

#### 2.2.2 Gestión de Memoria Episódica y Criterios de Parada
1. **Capacidad de Buffer ($K_{reflexion}$):** La memoria episódica $M_{ep} = [r_1, r_2, \dots, r_k]$ **DEBE** limitarse a una capacidad estricta $K_{reflexion} \le 4$ reflexiones. Si $k > K_{reflexion}$, se **DEBE** expulsar la reflexión más antigua mediante una cola FIFO o consolidar mediante resumen semántico.
2. **Prevención de Complacencia (*Sycophancy Mitigation*):** La señal de evaluación $\mathcal{E}$ **NO DEBE** provenir de un evaluador verbal autogenerado sin oráculo externo. La evaluación **DEBE** fundamentarse exclusivamente en oráculos duros (códigos de retorno del intérprete, fallos de aserción en `pytest`/`jest`, o violaciones de tipos del compilador).
3. **Criterio de Parada Temprana:** Si $\mathcal{E}(\tau_k) = (1, \emptyset)$, el bucle termina con éxito. Si $k = K_{reflexion}$ y $S_k = 0$, el bucle **DEBE** terminar con estado `EXHAUSTED_UNRESOLVED`.

---

### 2.3 Bucle Self-Debugging (Depuración Guiada por Retroalimentación de Entorno)
El bucle Self-Debugging **DEBE** operar sobre la traza de ejecución del entorno ([SRC-027]), clasificando y suministrando la retroalimentación en tres niveles jerárquicos:

#### 2.3.1 Taxonomía de Niveles de Feedback
| Nivel | Denominación | Carga de Información | Caso de Uso Normativo |
| :--- | :--- | :--- | :--- |
| **Nivel 1** | *Simple Feedback* | Señal binaria (`PASS` / `FAIL`), código de salida y nombres de pruebas fallidas. | Fallos triviales de sintaxis o pruebas unitarias atómicas simples. |
| **Nivel 2** | *Execution Traceback* | Stack trace estructurado, archivo, número de línea, tipo de excepción y valor de aserción. | Errores en tiempo de ejecución, excepciones no capturadas y regresiones. |
| **Nivel 3** | *Explanatory Debugging* | Traza de ejecución explicada (*Rubber-Duck*), impresión de variables de estado y análisis de discrepancia de pre/post-condiciones. | Fallos lógicos complejos donde la salida difiere del valor esperado sin excepción explícita. |

#### 2.3.2 Protocolo de Inyección y Sanitización de Stack Traces
Cuando se inyecte un *Execution Traceback* (Nivel 2):
1. El sistema **DEBE** aislar el marco de llamada (*stack frame*) relevante, podando marcos pertenecientes al harness de pruebas o librerías del sistema externo.
2. Se **DEBE** extraer el segmento de código fuente circundante al punto de fallo ($[-5, +5]$ líneas respecto al punto de interrupción).
3. El prompt de auto-depuración **DEBE** estructurarse obligatoriamente bajo el esquema:
   - **Diagnóstico del Error:** Tipo exacto y mensaje emitido por el runtime.
   - **Código Ejecutado:** Fragmento del parche que indujo el fallo.
   - **Línea de Fallo Identificada:** Referencia 1-indexed exacta en el archivo bajo análisis.
   - **Instrucción de Corrección:** Requerimiento imperativo de resolver el fallo sin generar efectos secundarios en módulos vecinos.

---

### 2.4 Bucle Self-Refine (Refinamiento Iterativo Multicriterio)
El patrón Self-Refine **DEBE** emplearse para optimizaciones no funcionales (complejidad ciclomática, legibilidad, seguridad estática y adherencia a convenciones de estilo) sin alterar la semántica funcional externa ([SRC-029]).

```
                       ┌────────────────────────────┐
                       │  Initial Code Draft x_0    │
                       └─────────────┬──────────────┘
                                     ▼
                      ┌──────────────────────────────┐
                      │    Generation / Refinement   │◄────────┐
                      │    x_{t+1} = Refine(x_t, fb) │         │
                      └──────────────┬───────────────┘         │
                                     │                         │
                                     ▼                         │
                      ┌──────────────────────────────┐         │
                      │     Multi-Criteria Critic    │         │
                      │ fb = Critic(x_t, Criteria)   │         │
                      └──────────────┬───────────────┘         │
                                     │                         │
                                     ▼                         │
                      ┌──────────────────────────────┐         │
                      │    All Criteria Satisfied?   │── No ───┘
                      └──────────────┬───────────────┘
                                     │ Yes (or t >= MAX_REFINE)
                                     ▼
                      ┌──────────────────────────────┐
                      │    Final Refined Code x*     │
                      └──────────────────────────────┘
```

1. **Protocolo del Crítico:** El Crítico **DEBE** evaluar la solución contra una rúbrica determinista que incluya:
   - Complejidad asintótica temporal y espacial ($O(n)$ frente a $O(n^2)$).
   - Ausencia de olores de código (*code smells*) y duplicación sintáctica.
   - Conformidad con estándares de seguridad (ej. reglas OWASP/CWE sobre validación de entradas).
2. **Mitigación de Parada Prematura:** El Crítico **DEBE** asignar puntajes escalares objetivos $[1, 5]$ por criterio. El refinador solo **DEBERÁ** proceder a la siguiente iteración si la sumatoria de puntajes se encuentra por debajo del umbral de aprobación preestablecido ($Score < Threshold_{accept}$).

---

### 2.5 Patrón Plan-and-Solve (PS+) y Espacio de Acciones CodeAct

#### 2.5.1 Plan-and-Solve Prompting (PS+)
Para tareas de ingeniería de software que abarquen modificaciones multi-archivo o refactorizaciones arquitectónicas, el sistema **DEBE** desacoplar la planificación de la ejecución ([SRC-028]):
1. **Fase Planificadora (*Planner*):** Recibe el requerimiento y genera un Grafo Acíclico Dirigido (DAG) de subtareas $\mathcal{G} = (\mathcal{V}, \mathcal{E})$, donde cada nodo $v_i \in \mathcal{V}$ define:
   - Archivo y símbolo objetivo.
   - Precondiciones requeridas y dependencias de otros nodos ($u \to v$).
   - Pruebas de aceptación específicas para el nodo.
2. **Fase Resolutora (*Solver*):** Ejecuta secuencialmente los nodos según su ordenamiento topológico. Si un nodo falla su validación, el planificador **DEBE** ser reinvocado para replanificar únicamente el subgrafo afectado.

#### 2.5.2 CodeAct: Código Ejecutable como Espacio de Acción Universal
En sistemas configurados para el estándar CodeAct ([SRC-036]), el agente **NO DEBE** depender de herramientas monolíticas con esquemas JSON rígidos para flujos de control complejos.
1. El agente **DEBE** generar bloques de código ejecutable (preferentemente Python 3 o Bash en sandboxes aislados) para interactuar con el entorno.
2. Cada acción CodeAct **PUEDE** contener bifurcaciones condicionales, bucles y transformaciones en memoria de salidas intermedias dentro de un único turno de ejecución.
3. El runtime **DEBE** capturar la salida estándar combinada (`stdout`, `stderr`) y el valor de retorno final, inyectándolos en el contexto como observación unificada.

---

## 3. ARQUITECTURA DE RECUPERACIÓN CONTEXTUAL Y REPOSITORY MAPPING

### 3.1 Extracción de Árboles de Sintaxis Concreta (CST) mediante Tree-sitter
Para garantizar una extracción de símbolos precisa, estática y tolerante a fallos sintácticos en código en desarrollo, el sistema **DEBE** emplear Tree-sitter como motor de análisis de sintaxis concreta ([SRC-032]).

```
  ┌─────────────────────────┐
  │  Source Code on Disk    │
  └────────────┬────────────┘
               │ Incremental Parse
               ▼
  ┌─────────────────────────┐
  │ Concrete Syntax Tree    │◄─── Tolerant to syntax errors / incomplete tokens
  │      (Tree-sitter)      │
  └────────────┬────────────┘
               │ S-expression Queries
               ▼
  ┌─────────────────────────┐
  │ S-expression Matcher    │───► Extracts: @symbol.def, @class.def,
  │  (Query Engine)         │               @function.def, @import.path
  └────────────┬────────────┘
               │ Coordinate Translation
               ▼
  ┌─────────────────────────┐
  │  Normalized 1-Indexed   │───► Line Spans [start_line, end_line]
  │   Symbols & Spans       │     compatible with ACI edit tools
  └─────────────────────────┘
```

#### 3.1.1 Tolerancia a Errores y Parseo Incremental
1. Si un archivo contiene errores de sintaxis debidos a modificaciones incompletas, el parser **NO DEBE** lanzar excepciones bloqueantes. **DEBE** recuperar el CST utilizando los nodos de error de Tree-sitter (`ERROR` o `MISSING`), aislando la sección corrupta y extrayendo las definiciones válidas adyacentes.
2. Las consultas **DEBEN** formularse mediante S-expressions deterministas para cada lenguaje soportado. A continuación se define el estándar normativo de consulta para Python:

```scheme
;; Definición normativa de consulta Tree-sitter para Python (symbols.scm)
(class_definition
  name: (identifier) @symbol.class.name
  body: (_) @symbol.class.body) @symbol.class.def

(function_definition
  name: (identifier) @symbol.function.name
  parameters: (parameters) @symbol.function.params
  return_type: (type)? @symbol.function.return_type
  body: (_) @symbol.function.body) @symbol.function.def

(import_from_statement
  module_name: (dotted_name) @import.source
  name: (dotted_name) @import.name) @import.def

(import_statement
  name: (dotted_name) @import.name) @import.def

(call
  function: [
    (identifier) @call.ident
    (attribute attribute: (identifier) @call.attr)
  ]) @call.site
```

#### 3.1.2 Mapeo Bidireccional de Coordenadas
El sistema **DEBE** transformar las posiciones de bytes devueltas por Tree-sitter (`point.row`, `point.column`) en rangos de líneas 1-indexed inclusivos `[start_line, end_line]`, permitiendo el consumo directo por parte de herramientas ACI (Agent-Computer Interface) como `edit <start>:<end>` o visores de ventana móvil ([SRC-030]).

---

### 3.2 Compresión de Contexto de Repositorio mediante PageRank Ponderado (Repo-Map)
El sistema **DEBE** implementar la arquitectura de mapa de repositorio (Repo-Map) ([SRC-033]) para proyectar la topología global del código fuente dentro de un presupuesto de tokens acotado ($B_{tokens}$).

#### 3.2.1 Construcción del Grafo Multidirigido de Dependencias
Sea $G = (V, E, W)$ un grafo dirigido donde:
1. **Vértices ($V$):** $V = V_{file} \cup V_{sym}$, donde $V_{file}$ representa los archivos del repositorio y $V_{sym}$ representa los símbolos declarados (clases, interfaces, funciones, variables globales).
2. **Aristas ($E$):** Se establecen aristas dirigidas $(u, v) \in E$ cuando:
   - Un archivo $u \in V_{file}$ define un símbolo $v \in V_{sym}$ (arista de pertenencia).
   - Un símbolo $u \in V_{sym}$ referencia, invoca, hereda o importa a un símbolo $v \in V_{sym}$ (arista de referencia).
   - Un archivo $u$ importa un módulo o archivo $v$ (arista de importación).
3. **Pesos ($W$):** $W(u, v)$ pondera la intensidad de acoplamiento. Las dependencias directas de tipos e invocaciones **DEBEN** recibir un peso $W_{call} = 1.0$, mientras que las referencias en comentarios o cadenas recibirán $W_{text} = 0.1$.

#### 3.2.2 Algoritmo de PageRank Personalizado Ponderado
La relevancia de cada entidad se calcula mediante PageRank con vector de teletransporte sesgado hacia los archivos en foco del agente ([SRC-033]):
$$\mathbf{p} = (1 - d) \mathbf{v}_{focus} + d \mathbf{M} \mathbf{p}$$
Donde:
- $d \in [0.85, 0.90]$ es el factor de amortiguamiento (*damping factor*).
- $\mathbf{M}$ es la matriz de transición normalizada por columnas calculada a partir de los pesos $W(u, v)$.
- $\mathbf{v}_{focus}$ es el vector de personalización:
  $$v_{focus}(i) = \begin{cases} \frac{1}{|F|}, & \text{si el nodo } i \text{ pertenece al conjunto de archivos en foco } F \\ 0, & \text{en caso contrario} \end{cases}$$
  Si $F = \emptyset$, $\mathbf{v}_{focus}$ se distribuye uniformemente entre todos los nodos de $V$.

#### 3.2.3 Empaquetamiento Bajo Presupuesto Estricto de Tokens
El generador del Repo-Map **DEBE** aplicar una poda codiciosa (*greedy packing*) para ajustarse al presupuesto $B_{tokens}$ (típicamente 1,024 o 2,048 tokens):
1. Ordenar todos los nodos según su puntuación descendente $p_i$.
2. Para cada archivo presente en los nodos seleccionados:
   - Extraer la firma de las clases y métodos principales omitiendo el cuerpo de la implementación (`pass` o `...`).
   - Tokenizar la estructura resultante utilizando el tokenizer exacto del modelo destino.
   - Insertar elementos en orden de relevancia hasta que la adición del siguiente bloque exceda $B_{tokens}$.

```python
# Algoritmo normativo de serialización de firmas para Repo-Map
def serialize_skeleton(node: CSTNode) -> str:
    if node.type == "function_definition":
        return f"{node.signature}:\n    ..."
    elif node.type == "class_definition":
        methods = [serialize_skeleton(m) for m in node.methods]
        return f"class {node.name}:\n" + indent("\n".join(methods), spaces=4)
```

#### 3.2.4 Invalidación Incremental de Caché
El sistema **DEBE** mantener una caché local de grafos de sintaxis indexados. Tras cualquier mutación de archivo en disco, el sistema **NO DEBE** reindexar el repositorio completo; únicamente **DEBE** recalcular el CST del archivo modificado, actualizar las aristas salientes/entrantes asociadas en $G$ y reejecutar las iteraciones de PageRank.

---

### 3.3 Fragmentación Sintáctica Estructural (cAST Chunking)
La indexación vectorial y de texto plano de código fuente **NO DEBE** realizarse mediante fragmentación ingenua basada en conteo de líneas o caracteres. El sistema **DEBE** implementar el algoritmo de particionamiento sintáctico cAST (*AST-guided split-then-merge*) ([SRC-034]).

#### 3.3.1 Algoritmo Split-then-Merge
1. **Fase Split (Descomposición):** Se recorre recursivamente el AST desde la raíz del módulo. Si un nodo sintáctico excede el tamaño máximo de token $S_{max}$ (ej. 512 tokens), se divide en sus nodos hijos (métodos, subclases o bloques lógicos). Los límites de división **DEBEN** coincidir con nodos válidos del AST; **NUNCA** deben partirse firmas de funciones o expresiones atómicas.
2. **Fase Merge (Fusión Coherente):** Se recombinan nodos hermanos adyacentes pertenecientes al mismo padre si su tamaño sumado no excede $S_{max}$.
3. **Preservación Jerárquica de Encabezados:** Cada fragmento emitido **DEBE** incluir el contexto del nodo ancestro (por ejemplo, la firma de la clase a la que pertenece un método fragmentado), evitando la pérdida de ámbito léxico durante la recuperación semántica.

---

### 3.4 Recuperación Iterativa Cruzada de Código (RepoCoder)
Para mitigar la dispersión de dependencias no resueltas entre módulos remotos, el sistema **DEBE** soportar el bucle de RAG iterativo RepoCoder ([SRC-034]):
1. **Recuperación Inicial:** A partir de la consulta del usuario y el archivo local en edición, se recupera el conjunto de contexto inicial $C_0$.
2. **Generación Preliminar:** El LLM genera un borrador tentativo de código $Y_0 \sim P_{\theta}(Y \mid C_0)$.
3. **Enriquecimiento de Consulta:** El sistema extrae identificadores, tipos importados y firmas invocadas en el borrador $Y_0$ que no tengan definición local en el archivo actual.
4. **Recuperación Refinada:** Se genera una consulta expandida $Q_1 = \text{Query}(Y_0, C_0)$ para buscar las definiciones dispersas en todo el repositorio.
5. **Generación Final:** Se recompone el contexto $C_1 = C_0 \cup \text{TopK}(Q_1)$ y se genera el código definitivo $Y_1 \sim P_{\theta}(Y \mid C_1)$.

---

## 4. ALGORITMOS DE AUTOCORRECCIÓN Y LOCALIZACIÓN JERÁRQUICA DE FALLOS

### 4.1 Algoritmo de Localización Jerárquica de Fallos (Patrón Agentless)
Para minimizar el consumo de tokens y prevenir trayectorias descontroladas de agentes interactivos en tareas de corrección de bugs, el sistema **DEBE** implementar una arquitectura determinista de localización jerárquica en tres niveles ([SRC-035], [SRC-037]):

```
  ┌─────────────────────────────────────────────────────────┐
  │                 Problem Specification / Issue           │
  └────────────────────────────┬────────────────────────────┘
                               ▼
  ┌─────────────────────────────────────────────────────────┐
  │       Level 1: Repo-to-File Localization (Top-K)        │
  │    BM25 + Semantic Embeddings + Repo-Map PageRank       │
  └────────────────────────────┬────────────────────────────┘
                               │ Filtered Candidates: [F_1, ..., F_K] (K <= 5)
                               ▼
  ┌─────────────────────────────────────────────────────────┐
  │       Level 2: File-to-Symbol Skeleton Localization     │
  │       CST Skeleton Inspection (Class/Function Spans)    │
  └────────────────────────────┬────────────────────────────┘
                               │ Candidate Symbols: [S_1, ..., S_m] (m <= 3)
                               ▼
  ┌─────────────────────────────────────────────────────────┐
  │       Level 3: Symbol-to-Line Range Localization        │
  │       Context Window Extraction [-N, +N] lines          │
  └────────────────────────────┬────────────────────────────┘
                               │ Precise Edit Spans [start_line, end_line]
                               ▼
  ┌─────────────────────────────────────────────────────────┐
  │           Targeted Edit Scope for Patch Generator       │
  └─────────────────────────────────────────────────────────┘
```

#### 4.1.1 Especificación Algorítmica Normativa
A continuación se presenta el pseudocódigo normativo para el proceso de localización:

```python
def hierarchical_fault_localization(
    issue_description: str,
    repo_graph: RepoGraph,
    token_budget: int = 4096
) -> LocalizationResult:
    """
    Localización jerárquica determinista conforme a SPEC-04 (Patrón Agentless).
    Precondiciones: repo_graph indexado y actualizado.
    Postcondiciones: Retorna archivo(s) y rangos de líneas candidatos acotados.
    """
    # -------------------------------------------------------------
    # NIVEL 1: Filtrado de Archivos Candidatos (Repo-to-File)
    # -------------------------------------------------------------
    keywords = extract_entities_and_terms(issue_description)
    bm25_scores = compute_bm25_over_repo(keywords)
    
    # Vector de foco inicial derivado de términos coincidentes
    v_seed = normalize_scores(bm25_scores)
    pagerank_scores = compute_personalized_pagerank(repo_graph, v_seed, damping=0.85)
    
    # Selección de Top-K archivos candidatos (K <= 5)
    candidate_files = select_top_k(pagerank_scores, k=5, threshold=0.05)
    
    if not candidate_files:
        raise FaultLocalizationError("No candidate files identified in Level 1.")

    # -------------------------------------------------------------
    # NIVEL 2: Filtrado de Esqueletos Sintácticos (File-to-Symbol)
    # -------------------------------------------------------------
    candidate_symbols = []
    for file_path in candidate_files:
        # Extraer únicamente firmas y esqueletos CST sin implementaciones
        skeleton = repo_graph.get_file_skeleton(file_path)
        prompt_l2 = build_symbol_localization_prompt(issue_description, file_path, skeleton)
        
        # LLM selecciona los símbolos sospechosos dentro del esqueleto
        suspicious_symbols = invoke_llm_structured(prompt_l2, response_model=SymbolSelectionList)
        candidate_symbols.extend(suspicious_symbols)

    # -------------------------------------------------------------
    # NIVEL 3: Aislamiento de Rango de Edición (Symbol-to-Line)
    # -------------------------------------------------------------
    edit_targets = []
    for sym in candidate_symbols[:3]: # Acotado a máximo 3 símbolos principales
        source_window = repo_graph.get_symbol_source(sym.file_path, sym.symbol_name, padding_lines=10)
        prompt_l3 = build_line_localization_prompt(issue_description, source_window)
        
        line_ranges = invoke_llm_structured(prompt_l3, response_model=LineRangeList)
        for lr in line_ranges.ranges:
            edit_targets.append(
                EditLocation(
                    file_path=sym.file_path,
                    start_line=lr.start_line,
                    end_line=lr.end_line,
                    symbol_name=sym.symbol_name,
                    confidence=lr.confidence
                )
            )

    return LocalizationResult(targets=edit_targets)
```

---

### 4.2 Muestreo Paralelo de Parches Candidatos y Verificación en Dos Etapas
Una vez identificados los rangos de edición, el sistema **DEBE** ejecutar el pipeline de generación y verificación en dos etapas ([SRC-035]):

```
  ┌────────────────────────────────────────────────────────┐
  │                 Edit Locations & Context               │
  └───────────────────────────┬────────────────────────────┘
                              ▼
  ┌────────────────────────────────────────────────────────┐
  │      Parallel Candidate Patch Sampling (M = 3..8)      │
  │             T in [0.2, 0.7] with diverse seeds         │
  └───────────────────────────┬────────────────────────────┘
                              ▼  Candidates: [P_1, ..., P_M]
  ┌────────────────────────────────────────────────────────┐
  │       Stage 1: Deterministic Static Verification       │
  │     Tree-sitter CST Validation + Linter + TypeCheck    │
  └───────────────────────────┬────────────────────────────┘
                              │ Filtered Syntactically Valid: [P'_1, ..., P'_j]
                              ▼
  ┌────────────────────────────────────────────────────────┐
  │       Stage 2: Deterministic Dynamic Verification      │
  │  Execute Reproducer Test + Existing Regression Suite   │
  └───────────────────────────┬────────────────────────────┘
                              │ Passing Candidates: [P''_1, ..., P''_k]
                              ▼
  ┌────────────────────────────────────────────────────────┐
  │        Rank by Minimum Diff Size & Stability           │
  │                 Select P* for Commit/PR                │
  └────────────────────────────────────────────────────────┘
```

#### 4.2.1 Etapa 1: Verificación Estática Inmediata
Todo parche generado $P_i$ **DEBE** someterse a verificación estática antes de su aplicación en el runtime:
1. **Conformidad Sintáctica:** El código resultante tras aplicar el parche en memoria **DEBE** parsearse con Tree-sitter. Si el CST resultante contiene nodos de tipo `ERROR`, el parche se descarta automáticamente.
2. **Análisis Estático y Tipado:** Se ejecuta el linter y type checker de referencia del proyecto (`mypy`, `tsc`, `ruff`). Cualquier violación de tipos nueva o error sintáctico descalifica el parche inmediatamente.

#### 4.2.2 Etapa 2: Verificación Dinámica y Criterio de Selección
1. **Ejecución en Sandbox Aislado:** Los parches que superen la Etapa 1 se aplican en contenedores epímeros independientes ([SRC-003], [SRC-030]).
2. **Prueba de Reproducción y Regresión:**
   - El parche **DEBE** hacer pasar el test que reproduce la falla inicial (`FAIL_TO_PASS`).
   - El parche **DEBE** mantener en verde el 100% de las pruebas preexistentes del módulo (`PASS_TO_PASS`).
3. **Regla de Desempate (Principio de Parsimonia):** Si múltiples parches candidatas $\{P''_1, \dots, P''_k\}$ superan ambas etapas, el sistema **DEBE** seleccionar el parche $P^*$ que minimice la cantidad total de líneas modificadas ($\Delta_{lines} = \text{added} + \text{removed}$).

---

## 5. CONTRATOS DE DATOS TYPESCRIPT / PYDANTIC V2 PARA CONTEXTO Y MEMORIA

### 5.1 Definiciones e Interfaces TypeScript
El sistema **DEBE** emplear los siguientes contratos de tipos para el intercambio de información entre capas de orquestación, indexación y memoria:

```typescript
/**
 * SPEC-04: Contratos de Datos Normativos TypeScript
 * Runtime: Node.js 20+ / Browser / Deno
 */

export type ActionType = 'view_file' | 'edit_file' | 'edit_lines' | 'str_replace' | 'run_command' | 'execute_code' | 'search_repo' | 'finish';

export interface ThoughtStep {
  readonly stepIndex: number;
  readonly hypothesis: string;
  readonly rationale: string;
  readonly confidence: number; // [0.0, 1.0]
}

export interface ActionPayload {
  readonly actionId: string;
  readonly actionType: ActionType;
  readonly parameters: Record<string, unknown>;
  readonly actionHash: string; // SHA-256 canonical hash
}

export interface ObservationResult {
  readonly actionId: string;
  readonly exitCode: number;
  readonly stdout: string;
  readonly stderr: string;
  readonly wasPruned: boolean;
  readonly originalLineCount: number;
  readonly executionTimeMs: number;
}

export interface CognitiveTrajectoryStep {
  readonly thought: ThoughtStep;
  readonly action: ActionPayload;
  readonly observation: ObservationResult;
  readonly timestampIso: string;
}

export interface EpisodicMemoryRecord {
  readonly trialIndex: number;
  readonly trajectorySummary: string;
  readonly failureDiagnosis: string;
  readonly verbalReflection: string;
  readonly evaluationScore: number;
}

export interface RepoSymbol {
  readonly name: string;
  readonly kind: 'class' | 'interface' | 'function' | 'method' | 'variable';
  readonly filePath: string;
  readonly startLine: number;
  readonly endLine: number;
  readonly signature: string;
  readonly docstring?: string;
  readonly exported: boolean;
}

export interface RepoGraphNode {
  readonly id: string; // e.g. "path/to/file.py::ClassName::method_name"
  readonly type: 'file' | 'symbol';
  readonly rankScore: number;
  readonly symbols: readonly RepoSymbol[];
}

export interface RepoGraphEdge {
  readonly source: string;
  readonly target: string;
  readonly weight: number;
  readonly relation: 'defines' | 'calls' | 'imports' | 'references';
}

export interface RepoMapArtifact {
  readonly totalTokens: number;
  readonly formattedMap: string;
  readonly includedFiles: readonly string[];
  readonly prunedSymbolsCount: number;
}

export interface EditLocationTarget {
  readonly filePath: string;
  readonly startLine: number;
  readonly endLine: number;
  readonly symbolName: string;
  readonly confidenceScore: number;
}

export interface CandidatePatch {
  readonly patchId: string;
  readonly diffContent: string;
  readonly targetFiles: readonly string[];
  readonly linesAdded: number;
  readonly linesRemoved: number;
  readonly temperatureSampled: number;
}

export interface VerificationReport {
  readonly patchId: string;
  readonly staticCheckPassed: boolean;
  readonly dynamicCheckPassed: boolean;
  readonly linterErrors: readonly string[];
  readonly testsPassed: readonly string[];
  readonly testsFailed: readonly string[];
  readonly executionDurationSec: number;
}
```

---

### 5.2 Modelos y Validadores Pydantic v2 (Python 3.11+)
El runtime del agente **DEBE** validar las estructuras de entrada y salida mediante las siguientes definiciones de Pydantic v2 configuradas con validación estricta:

```python
"""
SPEC-04: Contratos de Datos Normativos Pydantic v2
Runtime: Python 3.11+ / Pydantic >= 2.6.0
"""

from __future__ import annotations
import hashlib
import json
from enum import Enum
from typing import Annotated, Any, Dict, List, Literal, Optional
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator


class ActionTypeEnum(str, Enum):
    VIEW_FILE = "view_file"
    EDIT_FILE = "edit_file"
    EDIT_LINES = "edit_lines"
    STR_REPLACE = "str_replace"
    RUN_COMMAND = "run_command"
    EXECUTE_CODE = "execute_code"
    SEARCH_REPO = "search_repo"
    FINISH = "finish"


class SymbolKindEnum(str, Enum):
    CLASS = "class"
    INTERFACE = "interface"
    FUNCTION = "function"
    METHOD = "method"
    VARIABLE = "variable"


class StrictFrozenModel(BaseModel):
    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
        str_strip_whitespace=True,
        validate_default=True
    )


class ThoughtStepModel(StrictFrozenModel):
    step_index: Annotated[int, Field(ge=0, description="Índice incremental del turno de razonamiento")]
    hypothesis: Annotated[str, Field(min_length=5, description="Hipótesis deductiva formulada")]
    rationale: Annotated[str, Field(min_length=5, description="Justificación técnica de la acción a emitir")]
    confidence: Annotated[float, Field(ge=0.0, le=1.0, description="Nivel de certeza estimado por el modelo")]


class ActionPayloadModel(StrictFrozenModel):
    action_id: Annotated[str, Field(min_length=8, description="Identificador UUID o nonce de la acción")]
    action_type: ActionTypeEnum
    parameters: Annotated[Dict[str, Any], Field(default_factory=dict)]
    action_hash: Annotated[str, Field(pattern=r"^[a-f0-9]{64}$", description="Hash SHA-256 de la acción")]

    @field_validator("action_hash", mode="before")
    @classmethod
    def compute_or_validate_hash(cls, v: Any, values: Any) -> str:
        if isinstance(v, str) and len(v) == 64:
            return v
        data = values.data if hasattr(values, "data") else {}
        name = data.get("action_type", "")
        params = data.get("parameters", {})
        canonical = f"{name}::{json.dumps(params, sort_keys=True, separators=(',', ':'))}"
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class ObservationResultModel(StrictFrozenModel):
    action_id: str
    exit_code: Annotated[int, Field(description="Código de salida retornado por el OS/Sandbox")]
    stdout: str
    stderr: str
    was_pruned: bool = False
    original_line_count: Annotated[int, Field(ge=0)]
    execution_time_ms: Annotated[float, Field(ge=0.0)]


class EpisodicMemoryRecordModel(StrictFrozenModel):
    trial_index: Annotated[int, Field(ge=1, description="Número de intento en el bucle Reflexion")]
    checkpoint_id: Optional[str] = Field(default=None, description="UUIDv7 del snapshot WAL asociado al intento fallido [SPEC-03]")
    trajectory_summary: Annotated[str, Field(min_length=10)]
    failure_diagnosis: Annotated[str, Field(min_length=10)]
    verbal_reflection: Annotated[str, Field(min_length=10, description="Lección extraída para guiar el siguiente intento")]
    evaluation_score: Annotated[float, Field(ge=0.0, le=1.0)]


class RepoSymbolModel(StrictFrozenModel):
    name: Annotated[str, Field(min_length=1)]
    kind: SymbolKindEnum
    file_path: Annotated[str, Field(min_length=1)]
    start_line: Annotated[int, Field(ge=1, description="Coordenada 1-indexed inclusiva")]
    end_line: Annotated[int, Field(ge=1)]
    signature: Annotated[str, Field(min_length=1)]
    docstring: Optional[str] = None
    exported: bool = True

    @field_validator("end_line")
    @classmethod
    def validate_line_order(cls, v: int, info: Any) -> int:
        start = info.data.get("start_line", 1)
        if v < start:
            raise ValueError(f"end_line ({v}) no puede ser menor a start_line ({start})")
        return v


class RepoMapArtifactModel(StrictFrozenModel):
    total_tokens: Annotated[int, Field(ge=0)]
    formatted_map: str
    included_files: List[str]
    pruned_symbols_count: Annotated[int, Field(ge=0)]


class EditLocationTargetModel(StrictFrozenModel):
    file_path: str
    start_line: Annotated[int, Field(ge=1)]
    end_line: Annotated[int, Field(ge=1)]
    symbol_name: str
    confidence_score: Annotated[float, Field(ge=0.0, le=1.0)]


class CandidatePatchModel(StrictFrozenModel):
    patch_id: str
    diff_content: Annotated[str, Field(min_length=1)]
    target_files: List[str]
    lines_added: Annotated[int, Field(ge=0)]
    lines_removed: Annotated[int, Field(ge=0)]
    temperature_sampled: Annotated[float, Field(ge=0.0, le=2.0)]


class VerificationReportModel(StrictFrozenModel):
    patch_id: str
    static_check_passed: bool
    dynamic_check_passed: bool
    linter_errors: List[str] = Field(default_factory=list)
    tests_passed: List[str] = Field(default_factory=list)
    tests_failed: List[str] = Field(default_factory=list)
    execution_duration_sec: Annotated[float, Field(ge=0.0)]
```

---

## 6. DIAGRAMAS MERMAID

### 6.1 Diagrama de Estados: Bucles Cognitivos SWE
A continuación se modela la gramática de transiciones de los patrones de razonamiento formalizados en esta especificación:

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Planning : Requerimiento Complejo (Plan-and-Solve)
    Idle --> FormulateHypothesis : Requerimiento Atómico Directo

    state "Plan-and-Solve (PS+)" as PlanningStage {
        Planning --> DecomposeDAG : Descomponer en WBS
        DecomposeDAG --> TopologicalSort : Ordenar Tareas
        TopologicalSort --> ExecuteSubtask : Iniciar Subtarea
    }

    ExecuteSubtask --> FormulateHypothesis

    state "ReAct & CodeAct Core Loop" as CognitiveCore {
        FormulateHypothesis --> SelectAction : Hipótesis Validada
        SelectAction --> CheckCycleLock : SHA-256 Hash Guard
        CheckCycleLock --> DeadlockBreaker : Hash Idéntico (k >= 2)
        DeadlockBreaker --> SelectAction : Nueva Alternativa
        CheckCycleLock --> ExecuteCommand : Hash Único
        ExecuteCommand --> SandboxRuntime : Invocar CLI / CodeAct REPL
        SandboxRuntime --> PruneObservation : Capturar stdout/stderr
        PruneObservation --> EvaluateOutcome : Contexto Actualizado
    }

    EvaluateOutcome --> FormulateHypothesis : Progreso Incompleto (t < N_max)
    EvaluateOutcome --> ReflexionRouter : Fallo de Ejecución Crítico
    EvaluateOutcome --> MultiCriteriaReview : Solución Funcional Preliminar

    state "Reflexion (Verbal RL)" as ReflexionEngine {
        ReflexionRouter --> EvaluateOracle : Oráculo Determinado (Tests)
        EvaluateOracle --> StoreReflection : Test FAIL & k < K_max
        StoreReflection --> UpdateEpisodicMemory : Escribir en M_ep
        UpdateEpisodicMemory --> FormulateHypothesis : Reintentar con Lección
        EvaluateOracle --> AbortExhausted : k >= K_max
    }

    state "Self-Refine" as QualityRefinement {
        MultiCriteriaReview --> CriticAnalysis : Rúbrica Complejidad / Estilo
        CriticAnalysis --> CodeRefactor : Score < Threshold
        CodeRefactor --> MultiCriteriaReview : Siguiente Iteración
        CriticAnalysis --> Approved : Score >= Threshold
    }

    Approved --> CommitPatch : Emitir Git Patch
    CommitPatch --> [*]
    AbortExhausted --> EscalationHuman : Human-in-the-Loop
    EscalationHuman --> [*]
```

---

### 6.2 Diagrama de Flujo: Arquitectura de Indexación y PageRank Repo-Map
Flujo de transformación de archivos en un mapa de repositorio comprimido bajo presupuesto estricto de tokens:

```mermaid
flowchart TD
    subgraph RepoDisk["1. Espacio de Trabajo en Disco"]
        F1["Source File (f_1)"]
        F2["Source File (f_2)"]
        FN["Source File (f_N)"]
    end

    subgraph SyntaxEngine["2. Motor de Sintaxis Concreta"]
        TS["Tree-sitter Parser"]
        CST["Concrete Syntax Tree (Resiliente a Errores)"]
        SCM["S-expression Queries (symbols.scm)"]
    end

    subgraph GraphBuilding["3. Grafo Multidirigido de Dependencias"]
        G["Grafo G = (V, E, W)"]
        NodesDef["Nodos: Archivos y Símbolos (Clases, Funciones)"]
        EdgesDef["Aristas: Llamadas, Herencia, Imports (W_call, W_import)"]
    end

    subgraph PageRankEngine["4. Inferencia de Importancia Contextual"]
        FocusSeed["Vector de Foco v_focus (Archivos Modificados / Issue)"]
        PRCompute["PageRank Personalizado: p = (1 - d) v_focus + d M p"]
        RankedNodes["Vector de Puntuación Descendente p*"]
    end

    subgraph PackingEngine["5. Empaquetamiento y Poda"]
        Budget{"Tokens <= B_tokens?"}
        SkeletonExtract["Extraer Firma y Docstring (Omitir Cuerpos)"]
        PackFormat["Serializar Formato Aider Repo-Map"]
        DiscardLow["Podar Nodos de Menor Rango"]
    end

    RepoDisk --> TS
    TS --> CST
    CST --> SCM
    SCM --> G
    NodesDef --> G
    EdgesDef --> G
    G --> PRCompute
    FocusSeed --> PRCompute
    PRCompute --> RankedNodes
    RankedNodes --> SkeletonExtract
    SkeletonExtract --> Budget
    Budget -- "Sí" --> PackFormat
    Budget -- "No" --> DiscardLow
    DiscardLow --> PackFormat
    PackFormat --> LLMContext["Prompt de Contexto para el Agente"]
```

---

### 6.3 Diagrama de Secuencia: Localización Jerárquica y Autocorrección Dual
Secuencia de interacciones entre el subsistema de localización, el orquestador y los verificadores estático/dinámico:

```mermaid
sequenceDiagram
    autonumber
    participant Issue as Issue / User Task
    participant Orchestrator as Agent Orchestrator
    participant L1_Filter as Level 1: File Filter (BM25 + PR)
    participant L2_Filter as Level 2: Skeleton Filter (CST)
    participant L3_Filter as Level 3: Line Range Filter
    participant Sampler as Candidate Patch Sampler
    participant StaticVerify as Stage 1: Static Verifier
    participant Sandbox as Stage 2: Isolated Sandbox

    Issue->>Orchestrator: Enviar descripción de bug / fallo
    Orchestrator->>L1_Filter: Filtrar archivos relevantes sobre Repo-Map
    L1_Filter-->>Orchestrator: Retornar Top-5 Archivos [F_1, ..., F_5]

    Orchestrator->>L2_Filter: Inspeccionar firmas y esqueletos de Top-5
    L2_Filter-->>Orchestrator: Retornar Símbolos Sospechosos [S_1, S_2, S_3]

    Orchestrator->>L3_Filter: Aislar contexto [-10, +10] líneas de símbolos
    L3_Filter-->>Orchestrator: Retornar Rangos de Edición [start_line, end_line]

    Orchestrator->>Sampler: Muestreo paralelo de parches (M = 4, T = 0.4)
    Sampler-->>Orchestrator: Candidatos generados [P_1, P_2, P_3, P_4]

    loop Para cada parche candidato
        Orchestrator->>StaticVerify: Verificar CST Tree-sitter & Tipos
        alt Sintaxis inválida o violación de linter
            StaticVerify-->>Orchestrator: Rechazado (Descartar P_i)
        else Sintácticamente correcto
            StaticVerify-->>Orchestrator: Aprobado (Avanzar a Etapa 2)
            Orchestrator->>Sandbox: Aplicar parche y ejecutar suite de pruebas
            Sandbox-->>Orchestrator: Resultado (PASS / FAIL)
        end
    end

    Orchestrator->>Orchestrator: Seleccionar parche óptimo P* (Mínimo Diff)
    Orchestrator-->>Issue: Emitir Pull Request / Commit Verificado
```

---

## 7. TRAZABILIDAD Y MATRIZ DE EVIDENCIAS ([SRC-ID])

La siguiente matriz certifica el cumplimiento y fundamentación técnica de cada requerimiento de esta norma frente al catálogo primario de fuentes:

| Cláusula / Sección Normativa | Requisito Técnico Fundamental | Identificador de Fuente | Nivel de Autoridad | Justificación y Evidencia Primaria |
| :--- | :--- | :---: | :---: | :--- |
| **Sec. 2.1** | Bucle intercalado Thought-Action-Observation, $N_{max}$ y transiciones formales | **[SRC-025]** | Tier 1 (ICLR 2023) | Establece la formulación matemática de ReAct y el ciclo de reducción de alucinaciones en acciones. |
| **Sec. 2.1.2** | Poda y compresión de observaciones (`stdout`/`stderr`) para mitigar context rot | **[SRC-030]** | Tier 1 (NeurIPS 2024) | SWE-agent demuestra que salidas masivas sin filtrar inducen colapso de atención en modelos SWE. |
| **Sec. 2.2** | Arquitectura Actor-Evaluador-Reflexión y memoria episódica acotada ($M_{ep}$) | **[SRC-026]** | Tier 1 (NeurIPS 2023) | Reflexion formaliza el aprendizaje verbal por refuerzo sin ajuste de gradientes en HumanEval (91%). |
| **Sec. 2.3** | Clasificación de retroalimentación en 3 niveles e inyección de stack traces | **[SRC-027]** | Tier 1 (ICLR 2024) | Self-Debugging prueba que stack traces y explicaciones analíticas superan al reintento estocástico. |
| **Sec. 2.4** | Rúbrica desacoplada Generador-Crítico-Refinador contra sesgo de complacencia | **[SRC-029]** | Tier 1 (NeurIPS 2023) | Self-Refine estandariza la optimización multicriterio iterativa de código con paradas acotadas. |
| **Sec. 2.5.1** | Desacoplamiento de planeación DAG y resolución con preservación de contexto | **[SRC-028]** | Tier 1 (ACL 2023) | Plan-and-Solve Prompting (PS+) resuelve desvíos de pasos intermedios en problemas multi-fase. |
| **Sec. 2.5.2** | Código ejecutable en sandbox como espacio de acción universal frente a JSON | **[SRC-036]** | Tier 1 (ICML 2024) | CodeAct demuestra mejoras de hasta 20% en tareas complejas mediante ejecución de Python en REPL. |
| **Sec. 3.1** | Parseo incremental tolerante a sintaxis defectuosa y consultas S-expressions | **[SRC-032]** | Tier 1 (Tree-sitter) | Motor estándar para extracción determinista de CSTs y mapeo de coordenadas sin compiladores pesados. |
| **Sec. 3.2** | Construcción de grafos de repositorio, PageRank ponderado y empaquetamiento | **[SRC-033]** | Tier 2 (Aider AI) | Arquitectura de compresión semántica y memoria de código que maximiza la densidad informativa del contexto. |
| **Sec. 3.3** | Fragmentación recursiva Split-then-Merge guiada por la estructura del AST | **[SRC-034]** | Tier 1 (EMNLP 2025) | cAST incrementa en +4.3 pts Recall@5 frente a chunking por líneas preservando jerarquías sintácticas. |
| **Sec. 3.4** | Bucle iterativo de recuperación-generación cross-file usando código borrador | **[SRC-034]** | Tier 1 (MSR / EMNLP) | RepoCoder demuestra que enriquecer búsquedas con código sintético resuelve dependencias interarchivo. |
| **Sec. 4.1** | Pipeline determinista de localización jerárquica de fallos (Repo $\to$ File $\to$ Line) | **[SRC-035]** | Tier 1 (UIUC 2024) | Agentless demuestra que la localización jerárquica supera a agentes libres en SWE-bench a menor costo. |
| **Sec. 4.2** | Muestreo paralelo de parches con validación estática (CST) y dinámica (Tests) | **[SRC-035]**, **[SRC-037]** | Tier 1 (ICSE 2026) | Disección empírica de benchmarks SWE: validación en dos etapas elimina más del 60% de regresiones. |

---

*Fin del Documento Normativo `SPEC-04`.*