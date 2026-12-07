# Alcance: Estándar Upstream de Desarrollo con IA (Diseño, Modelado y Pre-Desarrollo)

> **Estado:** `DRAFT` — Definición de Alcance (insumo previo a Fase 2 `MANIFEST`).
> Nada en este documento autoriza escrituras en `standards/`, `skills/`, `agents/`, `workflows/`, `context/` ni `ecosystems/`.
> **Fecha:** 2026-12-07
> **Estrategia:** Opción C — Ejecución por Olas (Ola 1: Estándar normativo + conformidad en el Hub -> Ola 2A: Skills, validadores deterministas, agente y workflow en el Hub -> Ola 2B: Integración y piloto real en `consede-erp`).
> **Modo de operación:** Interacción directa de cada developer con IA antes de comenzar una Historia de Usuario (`Developer Pre-US Loop`), respaldada por un Ancla de Módulo amortizada.
> **Caso real de anclaje:** Módulo de Conciliaciones (`CONI` Conciliación de Ingresos y `CONE` Conciliación de Egresos) en `consede-erp`.

---

## 0. Palabras de registro del propietario (verbatim, append-only)

Cadena de intención `L1` conforme a `standards/ecosystem-standard.md`. Se conserva textual sin edición:

| Fecha | Canal | Palabras |
|---|---|---|
| 2026-12-07 | chat | "Vamos a investigar una base para un estandar del desarrollo con IA, enfocado en el proceso inicial como diseño y modelado y todo lo que va antes del desarrollo ejecutado con los agentes de IA. Esa parte es lo que no estamos cubriendo en nuestros ecosystemas actuales y en lo que mas se esta sufriendo en ecosistemas como el del Consede ERP que son solo para la ejecucion de tareas de desarrollo" |
| 2026-12-07 | chat | "opcion C, interactua cada dev antes de comensar a desarrollar una historia de usuario, si el modulo de consiliaciones. genera un doc con el alcance y hasta ahi lo dejamos solo centremonos en definir bien el alcance" |

---

## 1. Problema que resuelve y diagnóstico de brecha

Los ecosistemas generados por el Hub gobiernan con rigor la **ejecución de desarrollo** (Fase 4 en adelante: código por capas, pruebas, revisión de seguridad, gates HITL y control de bucles), pero **empiezan cuando el problema de negocio, el modelo de dominio, los estados y la interacción ya deberían estar resueltos**. Cuando esa fase previa (*Upstream*) falta, los agentes de ejecución reciben ambigüedad disfrazada de historia de usuario o quedan bloqueados antes de escribir la primera línea.

### 1.1 Brecha observada en ecosistemas de ejecución (`consede-erp`)

| Evidencia en disco | Síntoma operativo | Causa raíz *Upstream* |
|---|---|---|
| `architect-agent.md` (§ Flujos, Gate de flujo) y `boards/00-README.md`, `03-redaccion-pbi.md` | Las historias llegan con `Flujos` incompletos o inventados; si aplican correctamente la regla de no invención, quedan congeladas en `Origen: POR DEFINIR` (estado `New` + `Blocked`). | Existe la prohibición correcta de inventar flujos, pero **no existe ningún proceso, skill ni rol estructurado previo** para guiar el levantamiento o formular una propuesta trazable y validable con el área funcional. |
| `new-erp-module.md` (`discovery-architecture`) y `new-feature.md` (`discovery-planning`, `discovery-design`) | Todo el diseño de arquitectura y dominio se comprime en un *scout digest* de hasta 60 líneas antes del `MANIFEST`. | Se asume que el *Bounded Context*, la clasificación de agregados vs. entidades internas (`domain-modeling-rules.md` M1–M10), las invariantes y los contratos ya están maduros antes de abrir el workflow. |
| `new-erp-module.md` (§7 Frontend) y `design-change-proposal.md` | Por defecto se proyectan pantallas de catálogo CRUD (`{Entity}List.razor` + `{Entity}Admin.razor`), y `design-change-proposal.md` solo gobierna desviaciones incrementales de tokens CSS (`--csde-*`) o componentes durante la implementación. | No hay modelado operativo de UX previo al código para flujos complejos no-CRUD (mesas de trabajo, conciliaciones N:M, bandejas de aprobación, wizards), lo que obliga a descubrir fallos de interacción cuando la pantalla ya está construida. |
| `boards/04-redaccion-task.md` (§8, caso `Disbursement.ClearReviewMark` vs. `ResultadoDelCruce` R-44) | Riesgo de que un handler de reparto borre automáticamente una marca cuyo dueño y hecho pertenecen a Conciliación (*"otro dueño y otro hecho"*). | Ausencia de un mapa explícito de propiedad de estado, transiciones prohibidas y eventos entre agregados antes de bajar a código. |

### 1.2 Brecha observada en `agentic-config-hub`

- **`standards/swe-agentic-standard/` (`SPEC-01` a `SPEC-06`) y `conformance/README.md`:** Normativizan el **runtime de ejecución SWE** (topologías BSP, ACI/MCP, FSM/HITL, retrieval de código, benchmarking y sandboxing). No cubren el diseño ni el modelado previo a la creación de código.
- **`agents/cs-project-planner.md` (10 skills de planificación):** Resuelven **gestión de proyecto y cronograma** (`sequential-elicitation`, `stakeholder-inference`, `wbs-decomposition`, `critical-path-scheduler`, `plan-critique`, `plan-premortem`, `blind-spot-audit`, `plan-baseline-tracking`, `slip-driven-replanning`, `plan-ticket-export`). Responden qué tareas se hacen, en qué orden y con qué riesgos de calendario, pero no modelan dominio, máquinas de estado, datos conceptuales, contratos ni UX.
- **`skills/spec-driven-workflow/SKILL.md`:** Cubre la micro-especificación de un feature aislado hacia TDD, sin herramientas de modelado estratégico/táctico multi-agregado, separación PBI/Task ni diseño operativo de interacción.

---

## 2. Modelo operativo: Gobernanza Proporcional en Dos Escalas (centrado en el Developer)

Para evitar que la fase *Upstream* se convierta en burocracia paralizante antes de cada ticket, el estándar adopta el principio **Governed Proportional Development (GPD)** (`planning/paradigm-convergence/blueprint.md`) y la clasificación de riesgo de `standards/ecosystem-standard.md` (`S`, `M`, `L`, `IRREVERSIBLE`), operando en dos escalas acopladas:

### Escala M — Ancla de Módulo (*Module Domain Anchor*)
Se construye **una sola vez** al abrir o reestructurar un módulo (y se actualiza de forma incremental cuando una historia introduce un nuevo agregado, estado o frontera). Sirve como verdad compartida amortizable para todos los desarrolladores del módulo:
- Mapa macro de procesos del módulo (*EventStorming* de nivel módulo).
- Glosario de Lenguaje Ubicuo y actores autorizados.
- *Context Map* (agregados locales propios, referencias a otros módulos locales, fronteras remotas y estrategia de composición).
- Máquinas de estado maestras de los agregados del módulo y mapa de propiedad de marcas/estados.
- Catálogo de vistas operativas y arquetipos UX del módulo.

### Escala H — Bucle Pre-Historia del Developer (*Developer Pre-US Loop*)
Es el flujo interactivo y acotado (`Developer <-> Agente Upstream`) que **cada desarrollador ejecuta obligatoriamente antes de comenzar a desarrollar una Historia de Usuario (`US-{MOD}-{NN}`)**, antes de disparar los workflows de ejecución (`tech-lead-agent` -> `new-feature.md` / `new-erp-module.md`):

1. **Lectura del Ancla y de la historia:** El agente carga el Ancla del Módulo (si existe), los `context/` pertinentes y el contenido de la US / necesidad de negocio.
2. **Clasificación de riesgo y proporcionalidad:**
   - **Clase `S`:** Cambio reversible dentro de un modelo ya anclado, sin nuevos agregados, sin cambios de máquina de estado, sin nueva frontera externa ni arquetipo UX nuevo -> *Pre-US Loop* ligero (validación rápida de flujo, criterios `Given/When/Then`, impacto y compuerta `AI-DoR` abreviada).
   - **Clase `M` / `L` / `IRREVERSIBLE`:** Nueva historia con reglas de negocio no modeladas, cambios de estado, cruces entre agregados, migraciones o flujos UX complejos -> *Pre-US Loop* completo por las capas `U1`–`U6`.
3. **Diálogo estructurado de aclaración (una brecha a la vez):** Si falta el flujo operativo, hay ambigüedad en reglas o colisión entre agregados, el agente detiene la derivación técnica, registra `Hot Spots` concretos y formula preguntas cerradas o propuestas explícitamente etiquetadas para validar con el área funcional antes de avanzar.
4. **Compuerta `AI-DoR` y entrega al ecosistema de ejecución:** Solo cuando los artefactos *Upstream* pasan el validador determinista, se emiten los dos paquetes limpios de salida (contrato de negocio para el PBI + paquete técnico para `architect-agent` / `tech-lead-agent` / `Tasks` `T1`–`T4`).

---

## 3. Arquitectura del Estándar: Las 6 Capas *Upstream* (`U1`–`U6`)

El estándar cubre el ciclo completo desde la necesidad operativa hasta el paquete listo para ejecución de código:

| Capa | Nombre | Qué resuelve con el Dev | Artefacto canónico (versionable y validable) | Regla determinista de salida |
|---|---|---|---|---|
| **U1** | **Descubrimiento Operativo y Flujo de Negocio** | Levantar el flujo real del negocio sin mezclar detalles de código; distinguir hechos levantados de hipótesis; aislar dudas. | Mapa de flujo estructurado (Actores de lista cerrada, Comandos, Eventos de Dominio, Políticas/Reactores, Flujo Principal, Alternativos `A#` y Excepciones `E#`) + Registro de `Hot Spots` + campo formal `Origen`. | Cero pasos inventados en silencio; todo flujo no levantado lleva `Origen: POR DEFINIR` o etiqueta de propuesta por validar; cada `Hot Spot` bloqueante tiene dueño y pregunta concreta. |
| **U2** | **Modelado de Dominio (DDD Estratégico y Táctico)** | Fijar fronteras entre módulos y servicios; evitar entidades anémicas, acoplamientos indebidos o colisiones de propiedad sobre datos. | Glosario de Lenguaje Ubicuo + *Context Map* (Local vs. Remoto, ACL, Estrategia `A/B/C/D`) + catálogo de Agregados Raíz, Entidades Internas, Value Objects, Snapshots e Invariantes (`INV-*`) con **dueño único de mutación**. | Cumplimiento estructural de roles DDD (`M1`–`M10` en ecosistemas que apliquen Clean Arch/DDD); cero estados mutables compartidos sin dueño declarado. |
| **U3** | **Máquinas de Estado, Tablas de Decisión y Datos Conceptuales** | Eliminar estados imposibles y ambigüedad en reglas combinatorias o cálculos; garantizar aislamiento multi-tenant desde el modelo. | Diagrama/tabla formal de FSM (estado inicial, estados terminales, transiciones válidas `[evento + guarda -> estado + eventos emitidos]`, **transiciones prohibidas**) + Tablas de Decisión + Modelo lógico de entidades y política multi-tenant. | Toda transición tiene guarda y dueño; toda regla aritmética o de tolerancia/clasificación compleja tiene casos de borde explícitos en tabla de decisión. |
| **U4** | **Diseño Operativo de UX e Interacción** | Evitar forzar procesos operativos complejos en pantallas genéricas `List + Admin`; diseñar estados reales de pantalla antes del Razor/UI. | Mapa de flujo de pantallas (*Screen Flow*) + Arquetipo justificado por vista (CRUD, Mesa de Conciliación/Matching, Bandeja de Aprobación, Wizard, Master-Detail, Visor Auditado) + Matriz de estados visuales (vacío, carga, error, vista agregada solo lectura vs. empresa activa) + Permisos Verbo-Objeto. | Ninguna pantalla mutante queda permitida en vista agregada (`CompanyId = 0`); toda acción visible en UI mapea a un Comando `U1` y a un permiso explícito. |
| **U5** | **Contratos, Fronteras e Identificación de ADRs** | Congelar firmas y errores entre capas/servicios antes de paralelizar backend, frontend y QA; detectar decisiones arquitectónicas tempranas. | Contratos lógicos de Commands/Queries/DTOs + catálogo de fallos de negocio (`Result` / códigos de error) + lista de dependencias externas bloqueantes (ej. endpoints remotos faltantes, migraciones) + candidatos a `ADR` (`T1`). | Todo criterio `Given/When/Then` relevante queda respaldado por un contrato o fallo tipado; cualquier dependencia remota faltante se marca como impedimento antes de abrir implementación. |
| **U6** | **Vertical Slicing y Compuerta `AI-DoR`** | Traducir el modelo aprobado en incrementos ejecutables sin mezclar lenguaje de negocio con lenguaje de implementación. | Corte vertical en `PBI` (100% negocio, sin nombres de clases/tablas/endpoints) + Paquete Técnico de Diseño (`Contexto técnico`, `Alcance`, `Fuera de alcance`, `Decisiones/ADR`, criterios `Given/When/Then` trazables) listo para `tech-lead-agent` y `pm-agent`. | Pasa el validador determinista `AI-DoR` (cero fugas técnicas en el PBI, trazabilidad `Flujo -> Regla/Invariante -> Contrato -> Criterio`, cero `Hot Spots` críticos abiertos para historias listas para sprint). |

---

## 4. Caso de anclaje y validación real: Módulo de Conciliaciones (`CONI` / `CONE`)

El módulo de **Conciliaciones** de Consede ERP es el escenario de validación obligatorio del estándar porque expone exactamente las complejidades donde un flujo meramente *Downstream* falla:

1. **Doble vertiente funcional en la taxonomía viva (`boards/06-taxonomia.md`):**
   - **`CONI` (Conciliación de Ingresos):** cruce de movimientos bancarios de abono (`BankMovement`) contra facturas emitidas (`Invoice`), complementos de pago (`PaymentComplement`) y cobros recibidos.
   - **`CONE` (Conciliación de Egresos):** cruce de movimientos bancarios de cargo (`BankMovement`) contra dispersiones/pagos (`Disbursement`, bajo prefijo pendiente `DIS`/`PAG`), gastos (`Expense` / `GAS`) y egresos/solicitudes (`EGR`/`REQ`).
2. **Frontera multi-agregado crítica y no colisión de propiedad:**
   - Interactúa con `Banking` (`BankFile`, `BankFileLine`, `BankMovement`, `BankBalance` listados en `project-dictionary.md`), `Invoices`, `Disbursements` y `Expenses`.
   - Caso concreto ya documentado en `boards/04-redaccion-task.md`: la distinción estricta entre marcas propias de pago/reparto (`FaltaDeOrigen`) y marcas originadas por Conciliación (`ResultadoDelCruce`, regla `R-44`). El modelado *Upstream* (`U2`/`U3`) debe probar que evita estas colisiones de escritura antes de generar handlers.
3. **Reglas de negocio y cardinalidad no trivial (`U3`):**
   - Emparejamiento `1:1`, `1:N` (un movimiento cubre múltiples comprobantes/pagos), `N:1` (múltiples movimientos cubren un documento) y `N:M` con conciliación parcial y saldo pendiente por conciliar.
   - Tolerancias de redondeo, comisiones bancarias, diferencias cambiarias o partidas no identificadas (movimientos sin comprobante / comprobantes en tránsito).
   - Separación entre motor de sugerencia/propuesta automática de cruce y confirmación humana, además de **reverso / desconciliación auditada** y reglas de **cierre/bloqueo de periodo** (`IRREVERSIBLE`).
4. **Diseño UX no-CRUD (`U4`):**
   - Una conciliación no es una tabla `List + Admin`. Requiere una **mesa de trabajo de conciliación** (paneles sincronizados de extracto bancario vs. documentos ERP, acumulados seleccionados en vivo, diferencias en tiempo real, filtros por cuenta/periodo y confirmación explícita), gobernada en multi-tenant (`CompanyId` activo requerido para conciliar; vista agregada restringida a consulta).
5. **Captura explícita de puntos abiertos reales (`Hot Spots` en `U1`–`U5`):**
   - El piloto debe demostrar que el estándar detecta y registra sin adivinar puntos abiertos ya presentes en `consede-erp/agentic/context/`, como la definición pendiente `DIS` vs. `PAG` (`boards/06-taxonomia.md` §2.3), los permisos Verbo-Objeto a sembrar en `ConsedeUsers` y los nombres/IDs vivos de Epics en Azure Boards.

---

## 5. Plan maestro de ejecución por olas (Opción C y separación de planos)

Respetando la separación estricta entre el **plano de desarrollo del Hub** y el **plano de producto** (`context/boundaries.md` `B1`–`B2`):

### Ola 1 — Estándar Normativo y Especificación de Conformidad (Plano Hub)
- **Destino:** `standards/upstream-agentic-standard/` (estructura paralela a `standards/swe-agentic-standard/`).
- **Contenido:**
  - Investigación documentada con fuentes verificadas (SDD *Spec-Anchored*, DDD estratégico/táctico, EventStorming estructurado, diseño de máquinas de estado, diseño operativo de interacción, AI-DoR).
  - Especificaciones normativas RFC 2119 (`SPEC-UP-01` a `SPEC-UP-06`, una por capa `U1`–`U6`, incluyendo el modelo proporcional GPD para el `Developer Pre-US Loop` y el `Module Domain Anchor`).
  - Esquemas formales (JSON Schema) de los artefactos *Upstream* y de la compuerta `AI-DoR`.
  - Suite de pruebas de conformidad y trazabilidad para el validador de preparación previa al código.

### Ola 2A — Materialización Operativa en el Hub (Plano Hub)
- **Destino:** `skills/`, `agents/`, `workflows/`, `templates/` (con sus `tests/` y compilación mediante `scripts/agent_compiler.py`).
- **Contenido previsto (a detallar y dimensionar en el Manifiesto de Ola 2A):**
  - Skills atómicos auto-contenidos (`F1`: cero dependencias cruzadas entre skills) que implementen el ciclo de modelado *Upstream*, sus referencias, plantillas y validadores Python stdlib bajo el contrato `C1`–`C8` (incluido el oráculo determinista `AI-DoR` y detector de fugas técnicas en PBIs).
  - Definición o actualización de rol especialista *Upstream* en `agents/cs-*.md` con `loop_auditor.py --min-score 90` (`HARDENED`), integrado con las rutas de delegación de `context/agent-lanes.md`.
  - Workflow(s) en `workflows/` para **Ancla de Módulo** y **Developer Pre-US Loop**, validados con `hitl_gate_validator.py` (`PASS`).
  - Integración completa con `scripts/validate_repo.py` y `python -m unittest discover -s tests`.

### Ola 2B — Despliegue y Piloto Real en `consede-erp` (Plano Producto, manifiesto independiente)
- **Destino:** `ecosystems/_local/consede-erp` (manifiesto y gates propios por `B1`–`B2`).
- **Contenido:**
  - Adaptación contextualizada de los artefactos *Upstream* a las reglas reales de `consede-erp` (`boards/00-README.md`, `03-redaccion-pbi.md`, `04-redaccion-task.md`, `domain-modeling-rules.md`, `domain-entity-rulebook.md`, `design-system.md`, `tenant-defense.md`).
  - Definición del flujo diario que corre cada desarrollador antes de tomar una `US-CONI-*` o `US-CONE-*`, conectando su salida validada como entrada directa de `pm-agent`, `architect-agent` y `tech-lead-agent`.
  - **Piloto real:** Construcción del Ancla de Módulo de Conciliaciones (`CONI`/`CONE`) y ejecución del `Developer Pre-US Loop` sobre historias reales del módulo hasta validar la compuerta `AI-DoR` de punta a punta.

---

## 6. Límites del alcance (*In Scope* vs. *Out of Scope*) e invariantes

### 6.1 Dentro del alcance (*In Scope*)
- Definir el proceso normativo, artefactos, esquemas y compuertas deterministas de todo lo que ocurre **antes** de que los agentes *Downstream* escriban código o migraciones.
- Diseñar la experiencia de uso centrada en **cada developer** antes de iniciar una Historia de Usuario, amortizando el costo de modelado mediante el Ancla de Módulo.
- Cubrir descubrimiento de flujos, DDD estratégico/táctico, máquinas de estado/reglas, diseño operativo de interacción UX, contratos/dependencias tempranas y corte vertical con compuerta `AI-DoR`.
- Validar el estándar en el Hub y probarlo contra el caso real de Conciliaciones (`CONI` / `CONE`) en `consede-erp`.

### 6.2 Fuera del alcance (*Out of Scope*)
- **No reemplaza ni modifica el runtime de ejecución *Downstream*** (`standards/swe-agentic-standard/` ni la Fase 4 de `backend-agent`, `frontend-agent`, `qa-agent`). El estándar *Upstream* entrega insumos listos en la puerta del orquestador de ejecución.
- **No es una herramienta de gestión de cronogramas/costos** (ese dominio ya pertenece a `cs-project-planner` y sus 10 skills de WBS/CPM/baseline).
- **No genera prototipos visuales de alta fidelidad en Figma ni CSS final pixel-perfect:** en `U4` se modela flujo de pantallas, arquetipo, estados y reglas de interacción; el código Razor/CSS y cambios de tokens siguen perteneciendo a `frontend-agent` y `design-change-proposal.md`.
- **No incluye llamadas a LLMs, APIs externas ni red dentro de validadores Python:** toda herramienta `scripts/*.py` cumple estrictamente `C1`–`C8` y `F2` (determinista, stdlib-only, offline).
- **No mezcla planos ni ejecuta código de producto en esta fase:** el Hub (`standards/`, `skills/`, `agents/`, `workflows/`) y el producto (`ecosystems/_local/consede-erp`) tendrán manifiestos separados (`B1`–`B2`), y esta iniciativa no implementa código C# del ERP fuera del ámbito que el propietario ordene explícitamente en su momento.

### 6.3 Invariantes innegociables del estándar

| ID | Invariante | Qué garantiza |
|---|---|---|
| **I-UP-01** | **Cero invención silenciosa** | Ninguna IA puede inferir o dar por sentado un flujo operativo, regla fiscal/contable o transición de negocio sin declararlo explícitamente como `Hot Spot` o propuesta pendiente de validación humana (`Origen`). |
| **I-UP-02** | **Oráculo determinista `AI-DoR`** | La preparación previa a desarrollo no se juzga por intuición ni por LLM-as-a-Judge; un validador de código verifica completitud, consistencia de estados y trazabilidad antes de pasar a ejecución. |
| **I-UP-03** | **Proporcionalidad por clase** | La ceremonia *Upstream* escala según el riesgo (`S`, `M`, `L`, `IRREVERSIBLE`) y reutiliza el Ancla de Módulo; un cambio trivial no paga el costo de un módulo nuevo. |
| **I-UP-04** | **Separación estricta de planos (Negocio vs. Técnico)** | El artefacto de negocio (PBI) permanece 100% comprensible y validable por usuarios funcionales; los nombres de clases, tablas, endpoints, patrones y ADRs viajan en el paquete técnico acoplado (`Task` / `Spec`). |
| **I-UP-05** | **Trazabilidad y cierre hacia hogares duraderos** | Todo modelo *Upstream* alimenta directamente pruebas (`Given/When/Then`), reglas de contexto, ADRs o validadores de código (`standards/spec-lifecycle.md`), evitando documentación muerta que se desincroniza del sistema. |

---

## 7. Criterios de éxito y decisiones abiertas para abrir Ola 1

### 7.1 Criterios de éxito de la iniciativa
1. **En el Hub (Ola 1 + Ola 2A):**
   - Estándar normativo completo en `standards/upstream-agentic-standard/` con esquemas validables y suite de conformidad en verde.
   - Skills, agente(s) y workflow(s) *Upstream* pasando el 100% de las compuertas del repositorio (`validate_repo.py`, `unittest`, `loop_auditor >= 90`, `hitl_gate_validator PASS`, `script_contract_linter --strict`).
2. **En el Piloto de Conciliaciones (`consede-erp`, Ola 2B):**
   - Cualquier desarrollador puede ejecutar el `Developer Pre-US Loop` antes de tomar una `US-CONI-*` o `US-CONE-*` y producir un paquete `AI-DoR PASS` sin colisiones entre `CONI`, `CONE`, `Banking`, `Invoices` y `Disbursements`.
   - Reducción drástica de PBIs bloqueados en `Origen: POR DEFINIR` por falta de estructura de levantamiento y eliminación de retrabajo en `backend-agent` / `frontend-agent` por estados, fronteras o arquetipos UX mal definidos antes de codificar.

### 7.2 Decisiones abiertas (`D-UP-01` a `D-UP-05`) para resolver al autorizar el Manifiesto de Ola 1

Este documento fija el **alcance**. Al momento de ordenar el inicio de la Ola 1 (Fase 2 `MANIFEST`), quedarán para confirmación del propietario únicamente estas cinco decisiones de diseño:

1. **`D-UP-01` — Convención de nombre del estándar en `standards/`:** Por ejemplo `standards/upstream-agentic-standard/` (simétrico a `swe-agentic-standard/`) o un nombre alternativo preferido.
2. **`D-UP-02` — Granularidad de skills y agente en Ola 2A:** Si conviene empaquetar las 6 capas en 2–3 skills atómicos especializados (p. ej. descubrimiento/dominio, estados/UX, vertical slicing/`AI-DoR`) o en un único skill compacto por etapa, y si el rol *Upstream* vive como nuevo `cs-*` especialista o integrado en la topología actual de `context/agent-lanes.md`.
3. **`D-UP-03` — Formato canónico de intercambio de los artefactos *Upstream*:** Markdown con bloques estructurados YAML/JSON embebidos (legible por humanos y parseable por validadores Python stdlib sin dependencias externas, respetando `C1`) frente a archivos `.json` + `.md` separados.
4. **`D-UP-04` — Umbral de vía rápida (Clase `S`) en el `Developer Pre-US Loop`:** Qué criterios exactos permiten a un dev ejecutar el bucle abreviado (p. ej. sin nuevos agregados, sin cambios de FSM, sin nuevo arquetipo UX ni cambio de frontera entre módulos).
5. **`D-UP-05` — Alcance inicial del piloto en Conciliaciones:** Si el primer ensayo en `consede-erp` modela el Ancla conjunta de Conciliaciones cubriendo `CONI` + `CONE` en paralelo o prioriza primero una de las dos vertientes (`CONI` o `CONE`) con sus primeras 2–3 historias reales.
