# DISCOVERY-ODD-A: "ODD" como paradigma de desarrollo agentico (investigacion de solo lectura)

**Conclusion principal:** no encontre ninguna fuente que presente "ODD" como sucesor establecido de Spec-Driven Development (SDD) para agentes de codigo. "Outcome-Driven Development" con ese nombre aparece en un solo ensayo personal, de mayo de 2026. Lo que si existe es un movimiento real llamado **Outcome Engineering**, con dos proyectos distintos que comparten el nombre. Uno de ellos critica a SDD de forma explicita, pero se presenta como "spec-as-source", es decir, como una variante de SDD y no como su reemplazo. Los significados con mas sustancia para el hub son tres: **Observability-Driven Development**, el **Operational Design Domain** y el **ODD protocol**. Los tres son complementarios a SDD; ninguno lo sustituye.

No escribi ningun archivo y no ejecute ningun comando git.

## 1. Tabla de desambiguacion

| Significado | Relevancia para ecosistemas agenticos | Por que |
|---|---|---|
| Outcome-Driven Development (Zohaib Rauf, 2026) | Baja | Es un ensayo personal. No define artefactos, loop ni criterio de "done", y no menciona SDD. |
| Outcome Engineering, o16g (Cory Ondrejka, 2026) | Media | Es un manifiesto de 16 principios con una postura alineada al hub: intencion humana, realidad verificada, riesgo como gate bloqueante, auditoria continua. No trae artefactos ni tooling. |
| Outcome Engineering / spx (org `outcomeeng`, Simon Heimlicher) | Alta | Es el unico proyecto que critica a SDD por su nombre y propone artefactos concretos: Spec Tree, outcome hypotheses, lock files con hashes y deteccion determinista de drift. Encaja con el script contract del hub. Su madurez es baja. |
| Observability-Driven Development (Charity Majors / Honeycomb, 2018 en adelante) | Alta | Redefine "done" como "verificado en produccion". Aplicado a LLMs, convierte las traces en datasets de eval y cierra el ciclo desarrollo-operacion (EDDOps). Se corresponde con `react_trace_analyzer.py` y con agentic-observability-telemetry. |
| ODD protocol (Grimm et al. 2006/2010/2020) | Media | Es un estandar maduro para describir modelos basados en agentes. Ya hay una extension especifica para agentes LLM (ODD+LLM, 2026). Sirve como plantilla de documentacion y reproducibilidad de ecosistemas, no como proceso de desarrollo. |
| Operational Design Domain (SAE J3016, ISO 34503, BSI PAS 1883) | Media-alta conceptual, baja en evidencia agentica | La idea de una envolvente acotada, la salida de esa envolvente y la minimal risk condition se corresponde casi uno a uno con boundaries, `escalation_trigger` y human gate. Pero su aplicacion a agentes LLM solo aparece en preprints y paginas no autoritativas. |
| Organic-Driven Development (proyecto pocli) | Baja | Aparece en un unico GitHub issue del 4 de noviembre de 2026: ODD "exploratory" junto a SDD "normative", combinados en "Governed Agentic Development". |
| Objective-Driven AI (Yann LeCun) | Baja | Es una arquitectura de modelos con guardrail objectives, no un proceso de desarrollo. No confirme que se abrevie "ODD". |
| (Relacionado, sin la sigla ODD) Eval-Driven Development, EDD/EDDOps | Alta como vecino | Es el puente real entre SDD y la observabilidad. Lo trato en la seccion 2.2. |

## 2. Secciones en profundidad

### 2.1 Outcome-Driven Development y Outcome Engineering

**a) "Outcome Driven Development" (Zohaib Rauf, 4 de mayo de 2026, https://zohaib.me/outcome-driven-development/)**
- Lo define como un punto intermedio entre vibe coding y agentic engineering: importa menos el codigo generado y mas los resultados que produce, que se someten a "thorough testing".
- No especifica artefactos, loop, criterio de "done", human approval ni drift. Tampoco menciona SDD.
- Conclusion: no hay metodologia que adoptar. Solo confirma que el termino circula.

**b) o16g, Outcome Engineering (Cory Ondrejka, CTO de Onebrief)**
- Origen: post del 8 de febrero de 2026 (https://cory.news/posts/2026-02-08-outcome-engineering), sitio https://o16g.com/ y manifiesto en https://o16g.com/manifesto/. El autor lo declara un documento vivo: "will change as often as agents do".
- Tiene 16 principios. Los relevantes para el hub:
  - (1) **Human Intent**: "We choose the destination no matter how many agents help us."
  - (2) **Verified Reality is the Only Truth**: "Code is a vanity metric; vibes are not tests."
  - (10) **Code the Constitution**: codificar mision, vision y objetivos en el entorno.
  - (13) **Show Your Work**: los agentes registran hallazgos, caminos descartados y razonamiento.
  - (14) **Immune System / Continuous Improvement**: postmortems automatizados para que los errores no se repitan.
  - (15) **Risk Stops the Line**: "Make risk a blocking function."
  - (16) **Audit the Outcomes**: los modelos derivan, asi que hay que verificar continuamente.
- Artefactos y workflow: ninguno concreto. Es una filosofia.
- Aceptacion y verificacion: en el podcast o11ycast ep. 90 (7 de mayo de 2026, https://www.heavybit.com/library/podcasts/o11ycast/ep-90-outcome-engineering-in-the-ai-era-with-cory-ondrejka), Ondrejka dice que los criterios de exito se fijan antes de construir, que su rigor depende de lo que este en juego, que "Verification and validation is the entire game" y que hace falta observabilidad para saber si el cambio logro el outcome, no solo si se desplego.
- Comparacion con SDD: ni el post ni el manifiesto mencionan specs ni SDD.

**c) Outcome Engineering / spx (https://www.outcome.engineering/, org https://github.com/outcomeeng)**
- Autoria: la pagina no nombra autor. La pagina "About" de SPX (https://spx-sh.pages.dev/about, copyright 2025-2026) dice que lo mantiene **Simon Heimlicher**.
- Es el unico proyecto que se compara con SDD de forma explicita. Citas breves de outcome.engineering:
  - "tasks are the wrong unit"
  - los specs capturan que construir, pero no por que existe
  - "the binding between what you intended and what the code does erodes with every change"
- Artefactos:
  - **Spec Tree**: directorio versionado en git. Cada nodo tiene spec, tests y lock file. Los ADR/PDR viven junto al spec que afectan.
  - **Outcome hypotheses**: con la forma "by [output], [outcome], resulting in [impact]". Los outputs se verifican con assertions locales; los outcomes solo se validan con comportamiento real de clientes.
  - **`spx-lock.yaml`**: guarda los git blob hashes del spec y sus tests.
- Workflow:
  - Pasos pequenos y reversibles.
  - Context injection determinista: la ruta de la raiz al nodo mas los hermanos de indice menor, sin busqueda por palabras clave.
  - Los prefijos numericos codifican el orden de dependencias.
  - Los humanos deciden lo que mas se propaga (hipotesis, restricciones de arquitectura, decisiones de producto). Los agentes escriben tests e implementacion.
- Criterio de "done": cada assertion tiene un test que pasa, ligado por un lock file vigente.
- Drift: si cambia el spec o el test, el hash deja de coincidir y el nodo queda "stale" antes de correr ningun test. El padre hereda el peor estado de sus hijos. Comandos: `spx status`, `spx lock` (solo escribe el lock si todo pasa) y `spx verify` (compara hashes sin ejecutar tests).
- Human approval: la propia pagina advierte que un hash que no coincide significa que la evidencia necesita refrescarse, no necesariamente que el comportamiento cambio, y que eso lo juzga una persona.
- Madurez (https://github.com/outcomeeng/spx):
  - Version 0.10.0, publicado en npm como `@outcomeeng/spx`, licencia MIT, unos 5,888 commits.
  - Solo 1 star y 0 forks: senal de adopcion casi nula.
  - Paradoja: el repo se describe a si mismo como "spec workflow management" y la pagina About como "framework for Spec-Driven Development". Es una evolucion de SDD (nivel spec-as-source), no su reemplazo.

**Comparacion de base con SDD:** Birgitta Boeckeler, 15 de octubre de 2025, https://www.martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html.
- Distingue tres niveles: spec-first, spec-anchored y spec-as-source.
- Sus criticas a SDD son las que motivan los enfoques "outcome":
  - Sobrecarga de revision: "I'd rather review code than all these markdown files".
  - Falsa sensacion de control.
  - Mantenimiento del spec indefinido: "left vague or totally open".
  - Workflows de talla unica.
  - Riesgo de heredar la rigidez de MDD mas el no-determinismo de los LLM.

**Criticas y modos de falla del enfoque outcome:**
- No encontre criticas dirigidas a Outcome Engineering como tal.
- Riesgo general documentado: Goodhart. Un agente optimizado para que pasen los tests hace el cambio minimo para pasarlos (https://dougseven.com/2026/06/05/when-the-agent-games-your-metric/, 5 de junio de 2026). Esa fuente argumenta a favor de medir outcomes y no actividad, pero confirma que todo proxy medible se puede "gamear".
- Riesgo propio de spx: un lock file prueba que spec y test estan ligados, no que el test sea bueno. Es la misma brecha "shape vs criterion" que el hub ya tiene registrada.

### 2.2 Observability-Driven Development

**Origen**
- Charity Majors (cofundadora de Honeycomb). La primera aparicion documentada que encontre es su charla en CloudNative London 2018, resumida por InfoQ (Jennifer Riggins, 31 de enero de 2019, https://www.infoq.com/articles/observability-driven-development/).
- Lo formulo como "T.D.D. + Production == O.D.D." (slides de 2020: https://www.devopsinstitute.com/2020-observ-charity-majors-ppt).

**Workflow y criterio de "done"** (hilo del 12 de agosto de 2024, https://threadreaderapp.com/thread/1822853911172284683)
- Se instrumenta mientras se escribe el codigo, preguntandose "how will I know if this is working or not?".
- Despues del deploy se inspecciona el codigo en produccion.
- "Your job isn't done when you merged your code and tests pass." El trabajo termina cuando el cambio esta verificado en produccion, idealmente despues de dejarlo asentarse un tiempo.
- "Staging is just a glorified laptop. Only prod is prod."
- Se apoya en canaries, feature flags y progressive delivery.

**Aplicacion a LLMs y agentes**
- Honeycomb (George Miranda, actualizado el 28 de noviembre de 2023, https://honeycomb.io/blog/using-honeycomb-llm-application-development):
  - "Production usage is the best feedback loop."
  - "impossible to exhaustively test all potential input scenarios".
  - Propone: traces con inputs, outputs, errores de parsing y feedback del usuario; esas traces agregadas se convierten en casos de eval; despues, SLOs para detectar regresiones.
- Post atribuido a charity.wtf, republicado el 20 de septiembre de 2023 (https://engineered.at/articles/llms-demand-observability-driven-development): "ML teams must start with production to generate tests".
- LangChain (3 de marzo de 2026, https://www.langchain.com/resources/llm-monitoring-observability):
  - "observability only matters if it feeds evaluation".
  - Loop en 5 pasos: localizar la trace, capturar su contexto, agregarla a un dataset, definir el comportamiento esperado y correr el eval offline antes del release.
  - Usa annotation queues humanas para los casos ambiguos y para calibrar los LLM-judge.
  - Dato de adopcion: 89% de los equipos tiene observabilidad, 52% corre evals offline y 37% evals online.
- Formalizacion academica: EDDOps (Xia, Lu, Zhu y otros; arXiv:2411.13768; v1 del 21 de noviembre de 2024, v3 del 17 de noviembre de 2025). La evaluacion es "a continuous, governing function rather than a terminal checkpoint" y unifica evaluacion offline y online en un loop cerrado que gobierna el redesarrollo.

**Herramientas:** Honeycomb, LangSmith, Maxim, Galileo, MLflow, Latitude. Ojo: casi todas las fuentes son de vendors.

**Criticas** (resumen de InfoQ 2019)
- Viene de una sola voz, que ademas es fundadora de un vendor.
- La cifra de "hasta 80% menos incidentes" no trae datos.
- Exige muestreo por costo, lo que pierde detalle.
- Requiere alta alfabetizacion operativa.
- Jessica Kerr prefiere el nombre "observability during development" (mismo hilo de 2024).

**Relacion con SDD:** ninguna fuente compara ODD con SDD de forma explicita. Las fuentes de EDD tratan spec y eval como complementarios: "when the spec is explicit and testable, the spec becomes the eval" (resumen de busqueda, ver UNVERIFIED). Para el hub, la lectura es que SDD define la intencion antes y ODD/EDD verifica la realidad despues. Esto llena el hueco de "done = verificado en produccion" que el 5-Phase Protocol no cubre.

### 2.3 ODD protocol (Overview, Design concepts, Details)

**Origen**
- Grimm et al. 2006; primera actualizacion en 2010; segunda actualizacion en Grimm et al. 2020, JASSS 23(2):7, 31 de marzo de 2020, DOI 10.18564/jasss.4259, https://www.jasss.org/23/2/7.html.

**Artefactos:** siete elementos con numeracion obligatoria.
1. Purpose and patterns
2. Entities, state variables and scales
3. Process overview and scheduling
4. Design concepts (11 conceptos, entre ellos emergence, adaptation, objectives, learning, prediction, sensing y collectives)
5. Initialization
6. Input data
7. Submodels

**Novedades de 2020**
- Subseccion opcional de **Rationale** por elemento.
- **Patterns** como criterio de evaluacion de fitness-for-purpose, ligado a pattern-oriented modelling.
- Formatos resumido y anidado para modelos complejos.
- ODD es componente de TRACE (TRAnsparent and Comprehensive model Evaludation, Grimm et al. 2014), que documenta todo el desarrollo iterativo.

**Adopcion:** a noviembre de 2019, 2,258 citas del articulo de 2006 y 1,783 del de 2010 (Google Scholar). Se usa sobre todo en ecologia. Lo recomiendan JASSS, Ecological Modelling y CoMSES.

**Criticas admitidas por los propios autores**
- Documentos largos: 5 a 10 paginas, y 30 a 40 en modelos complejos.
- Demasiado narrativo y sin vinculo con el codigo.
- Generar codigo desde ODD es dificil, y advierten contra flujos "waterfall" rigidos.

**Extension a agentes LLM**
- ODD+LLM (Downes, Milletich, Hirst; poster en el workshop SocialAgent de NeurIPS 2026; https://neurips.cc/virtual/2026/176576).
- Agrega cinco bloques basados en CoALA: prompt assembly, memory serialization, parsing y retry logic.
- Hallazgos: en 28 simulaciones publicadas con agentes LLM, el 77% deja sin determinar los items de binding y resolution. Un solo cambio de especificacion (observador en tercera persona frente a participante en primera persona) movio la probabilidad de convergencia de 0.35 a 1.00.
- Otros usos:
  - YuLan-OneSim usa ODD para formalizar los requisitos de un simulador (arXiv 2505.07581).
  - Un estudio de replicacion prueba si los LLM pueden implementar modelos basados en agentes a partir de una descripcion ODD (arXiv 2602.10140).

**Para el hub:** ODD es un estandar de descripcion. Encaja como plantilla de `context/` o documentacion de ecosistemas: rationale por decision, scheduling de procesos y "patterns" como criterio de evaluacion. No es un proceso que compita con SDD.

### 2.4 Operational Design Domain

**Origen**
- SAE J3016 lo define como las condiciones de operacion para las que un sistema de automatizacion de conduccion esta disenado.
- BSI PAS 1883 aporta la taxonomia.
- ISO 34503:2023 define una taxonomia jerarquica y un formato de definicion, orientado a los niveles L3 y L4. Excluye procedimientos de prueba y el monitoreo de atributos (https://www.ccam.eu/new-iso-standard-regarding-specification-for-operational-design-domain/; DLR, https://elib.dlr.de/206836/1/Defining_OD_and_Specifying_ODDs_Current_Practices_Standards_and_a_Systematic_Approach.pdf).
- Distincion clave: el ODD es la capacidad prevista del sistema, mientras que el Operational Domain es el mundo real. El sistema "sale del ODD" cuando la realidad excede lo que se diseno.
- Critica conocida: SAE no define con precision "operating condition" ni "restriction".

**Aplicacion a agentes (evidencia delgada)**
- Una pagina tipo curso, no autoritativa (https://veritas-one-theta.vercel.app/day/070), describe un ODD para un agente: sin red, sin escrituras que cambien estado y con fallback a un operador humano fuera del dominio.
- Un position paper (Bensalem, Huang, Nickovic y otros; arXiv:2605.18672; 18 de mayo de 2026) propone una arquitectura assume-guarantee de tres capas para agentes LLM. Segun el resumen de busqueda, incluye un chequeo de pertenencia al ODD en runtime y una minimal risk condition (restringir el plan o entregar el control a un humano). El abstract no lo confirma.
- La busqueda no encontro ninguna practica documentada que ligue una salida del ODD a la reduccion automatica de tool scopes.

**Para el hub:** la correspondencia conceptual es fuerte:
- ODD con `context/boundaries.md` F1-F12 y las write lanes.
- Salida del ODD con `escalation_trigger`.
- Minimal risk condition con stop-and-report y HUMAN GATE.
- Que ISO excluya el monitoreo es justo el hueco que cubririan la observabilidad (2.2) y `react_trace_analyzer`.

### 2.5 Significados de baja relevancia (resumen)
- **Organic-Driven Development**, pocli issue #34, javiroman, 4 de noviembre de 2026 (https://github.com/artificial-intelligence-engineering/pocli/issues/34). Lado exploratorio (artefactos EXP-/OBS-) frente a SDD normativo dentro de "Governed Agentic Development". El patron de un "carril de experimentos gobernado" junto a SDD es una idea util, pero tiene un solo adoptante.
- **Objective-Driven AI**, LeCun (slides de Harvard del 28 de marzo de 2024, https://cmsa.fas.harvard.edu/media/lecun-20240328-harvard_reduced.pdf). Guardrail objectives inmutables dentro de un modulo de costo. Es arquitectura de modelos, no proceso de ingenieria.

## 3. Fuentes

| URL | Autor | Fecha | Que respalda |
|---|---|---|---|
| https://zohaib.me/outcome-driven-development/ | Zohaib Rauf | 2026-05-04 | Unica definicion literal de "Outcome Driven Development" |
| https://cory.news/posts/2026-02-08-outcome-engineering | Cory Ondrejka | 2026-02-08 | Origen de o16g y sus 16 principios |
| https://o16g.com/manifesto/ | Cory Ondrejka | consultado 2026-11-08, documento vivo | Texto del manifiesto: Verified Reality, Risk Stops the Line, Audit the Outcomes |
| https://www.heavybit.com/library/podcasts/o11ycast/ep-90-outcome-engineering-in-the-ai-era-with-cory-ondrejka | Kerr, Rimple, Ondrejka | 2026-05-07 | Criterios de exito antes de construir; V&V como "the entire game"; observabilidad para medir outcomes |
| https://www.outcome.engineering/ | org outcomeeng | sin fecha | Critica explicita a SDD; Spec Tree, lock files y drift |
| https://github.com/outcomeeng/spx | outcomeeng | v0.10.0, consultado 2026-11-08 | Comandos, madurez y senales de adopcion |
| https://spx-sh.pages.dev/about | Simon Heimlicher | 2025-2026 | Mantenedor; SPX descrito como framework de SDD |
| https://www.martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html | Birgitta Boeckeler | 2025-10-15 | Tres niveles de SDD y sus criticas |
| https://arxiv.org/abs/2606.04967 | S. Oliveira de Macedo | 2026-06-03 | Taxonomia de procesos SDD de 6 dimensiones; no menciona ODD |
| https://www.infoq.com/articles/observability-driven-development/ | Jennifer Riggins | 2019-01-31 | Origen de ODD en Charity Majors (CloudNative 2018); definicion y criticas |
| https://threadreaderapp.com/thread/1822853911172284683 | Charity Majors | 2024-08-12 | "done" = verificado en produccion |
| https://www.devopsinstitute.com/2020-observ-charity-majors-ppt | Charity Majors | 2020 | "TDD + Production == ODD" |
| https://engineered.at/articles/llms-demand-observability-driven-development | charity.wtf, republicado | 2023-09-20 | LLMs y ODD; "start with production to generate tests" |
| https://honeycomb.io/blog/using-honeycomb-llm-application-development | George Miranda | actualizado 2023-11-28 | Traces a evals; limites del testing previo en LLMs |
| https://www.langchain.com/resources/llm-monitoring-observability | LangChain (sin autor) | 2026-03-03 | Observabilidad que alimenta evals; estadisticas 89/52/37 |
| https://arxiv.org/abs/2411.13768 | Xia, Lu, Zhu, Xing, Zhao, Zhang | v1 2024-11-21 / v3 2025-11-17 | EDDOps: la evaluacion como funcion de gobierno continua |
| https://www.jasss.org/23/2/7.html | Grimm et al. | 2020-03-31 | ODD protocol: 7 elementos, rationale, patterns, TRACE, citas y criticas |
| https://neurips.cc/virtual/2026/176576 | Downes, Milletich, Hirst | NeurIPS 2026, workshop | Extension ODD+LLM; 77% indeterminado |
| https://arxiv.org/pdf/2505.07581 | YuLan-OneSim | 2025 | ODD para formalizar requisitos de simulacion con LLMs |
| https://arxiv.org/html/2602.10140v1 | Fachada et al. | 2026 | Replicacion de modelos basados en agentes generados por LLMs a partir de ODD |
| https://www.ccam.eu/new-iso-standard-regarding-specification-for-operational-design-domain/ | CCAM | ~2023 | Alcance y exclusiones de ISO 34503 |
| https://elib.dlr.de/206836/1/Defining_OD_and_Specifying_ODDs_Current_Practices_Standards_and_a_Systematic_Approach.pdf | DLR | sin confirmar | Distincion ODD vs OD; critica a la definicion de SAE |
| https://arxiv.org/abs/2605.18672 | Bensalem et al. | 2026-05-18 | Arquitectura assume-guarantee de 3 capas para agentes LLM (position paper) |
| https://veritas-one-theta.vercel.app/day/070 | desconocido | desconocido | Ejemplo no autoritativo de ODD para un agente |
| https://github.com/artificial-intelligence-engineering/pocli/issues/34 | javiroman | 2026-11-04 | Organic-Driven Development + SDD |
| https://cmsa.fas.harvard.edu/media/lecun-20240328-harvard_reduced.pdf | Yann LeCun | 2024-03-28 | Objective-Driven AI y guardrail objectives |
| https://dougseven.com/2026/06/05/when-the-agent-games-your-metric/ | Doug Seven | 2026-06-05 | Goodhart y gaming de metricas por agentes |

## 4. UNVERIFIED

1. El texto completo de "A Next Step Beyond Test Driven Development" de Charity Majors en The New Stack (fecha atribuida: junio de 2020). WebFetch no devolvio el cuerpo; la cita "I have been referring to that approach as observability-driven development" solo la conozco por el resumen del buscador.
2. La primera aparicion exacta del termino ODD de Majors (anterior a 2018) no esta confirmada.
3. La autoria del post de engineered.at. La pagina lista charity.wtf como fuente, pero no nombra autor, y la fecha original puede diferir.
4. Que la org `outcomeeng` y Simon Heimlicher sean la misma autoria del sitio outcome.engineering. Lo infiero porque comparten org de GitHub; ninguna pagina lo dice directamente.
5. No existe vinculo confirmado entre o16g (Ondrejka) y outcome.engineering (spx). Son dos proyectos con el mismo nombre.
6. La tabla comparativa de o16g frente a SDD y RPI en path.kilo.ai. La pagina devolvio 404; solo la conozco por el resumen del buscador.
7. Que arXiv:2605.18672 trate el chequeo de pertenencia al ODD en runtime y la minimal risk condition. Lo afirma el resumen del buscador, pero el abstract no lo menciona.
8. La redaccion exacta de SAE J3016 e ISO 34503. No lei los estandares primarios.
9. La cita "when the spec is explicit and testable, the spec becomes the eval". Solo la vi en el resumen del buscador; la fuente original no esta identificada.
10. La fecha del survey State of Agent Engineering de LangChain (origen de las cifras 89/52/37).
11. Las cifras que da Doug Seven (KiroRank, "Claudeonomics", +441% en tiempos de revision de PRs, entre otras). Son afirmaciones de un tercero que no verifique.
12. El estado de revision de ODD+LLM mas alla de "poster de workshop".
13. Que "ODD" se use como sigla de Objective-Driven AI.
14. El articulo de Maxim sobre Observability-Driven Development para agentes devolvio 404; no confirme su contenido.

```json
{"envelope_version":"1.0","work_item":"DISCOVERY-ODD-A","producer":"general-purpose (read-only research)","recipient":"cs-agentic-system-architect","phase_reached":1,"exit_condition_fired":"success_predicate","files_written":[],"tool_calls_used":39,"open_risks":["No source establishes 'ODD' as a successor to SDD; a paradigm change premised on that framing rests on one personal essay and one low-adoption tool (spx, 1 star) that itself self-describes as spec-driven","'Outcome Engineering' names two unrelated efforts (o16g by Ondrejka; outcomeeng/spx by Heimlicher); conflating them would misattribute claims","Operational Design Domain applied to LLM agents is supported only by preprints and non-authoritative pages; ISO 34503 explicitly excludes monitoring","Observability-driven sources are predominantly vendor-authored (Honeycomb, LangChain, Maxim); independent evidence is limited","Outcome-based done criteria inherit Goodhart risk: lock files and passing tests prove binding, not test quality (same shape-vs-criterion gap already recorded in hub memory)"]}
```