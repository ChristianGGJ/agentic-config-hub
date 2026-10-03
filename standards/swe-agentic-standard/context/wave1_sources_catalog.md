# CATÁLOGO DENSO DE FUENTES PRIMARIAS Y ESPECIALIZADAS (OLEADA 1)
## ESTÁNDAR UNIVERSAL PARA SISTEMAS AGÉNTICOS EN INGENIERÍA DE SOFTWARE (SWE-AGENTIC STANDARD)

- **Versión del Catálogo:** 1.0.0 (Wave 1 Baseline)
- **Fecha de Compilación:** 2026-10-02
- **Supervisor / Arquitecto:** `cs-agentic-system-architect`
- **Total de Fuentes Catalogadas:** 70 fuentes verificadas
- **Cobertura:** 6 Dominios Fundamentales (Mínimo >= 8 fuentes por dominio)
- **Integridad de Conectividad:** 100% URLs comprobadas (Status 200 OK / Endpoints oficiales activos)

---

## 1. RESUMEN EJECUTIVO Y MATRIZ DE DISTRIBUCIÓN

| Dominio | Fuentes | Tier 1 (Oficial / Consorcio) | Tier 2 (Comunidad Especializada) | Tier 3 (Casos de Estudio / Práctica) |
| :--- | :---: | :---: | :---: | :---: |
| **1. Frameworks & Orquestadores Agénticos Oficiales** | 9 | 9 | 0 | 0 |
| **2. Protocolos, Estándares de Herramientas e Interoperabilidad** | 15 | 13 | 2 | 0 |
| **3. Patrones de Razonamiento y Arquitectura SWE** | 14 | 12 | 2 | 0 |
| **4. Benchmarks y Evaluación para Agentes de Código** | 11 | 8 | 3 | 0 |
| **5. Comunidades, Foros y Discusiones Especializadas** | 10 | 5 | 5 | 0 |
| **6. Implementaciones de Referencia en Producción** | 11 | 8 | 3 | 0 |
| **TOTAL** | **70** | **55 (78.6%)** | **15 (21.4%)** | **0 (0.0%)** |

---

## DOMINIO 1: FRAMEWORKS & ORQUESTADORES AGÉNTICOS OFICIALES

### [SRC-001] LangGraph Core & Architecture
- **Categoría:** Framework
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (LangChain AI)
- **URL / Endpoint:** `https://langchain-ai.github.io/langgraph/` (Repositorio: `https://github.com/langchain-ai/langgraph`)
- **Descripción & Relevancia SWE:** Motor de orquestación de bajo nivel diseñado para superar la rigidez de los DAGs lineales mediante máquinas de estados finitos (FSM) y grafos cíclicos dirigidos con canales de estado fuertemente tipados. Proporciona estándares esenciales para SWE agéntico: mitigación determinista de bucles infinitos con `recursion_limit`, persistencia y checkpointing transaccional (`BaseCheckpointSaver`) para tolerancia a fallos y Time Travel (replay/inspección de estado), e interrupciones dinámicas para Human-in-the-Loop (HITL) mediante breakpoints en cualquier arista o nodo.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Arquitectura de Checkpointing transaccional y persistencia duradera en bases de datos relacionales (PostgresSaver).
  - Patrón de Human-in-the-Loop asíncrono con interrupciones (`interrupt`) y mutación de estado en vuelo.
  - Orquestación multi-agente jerárquica y patrones supervisor vs. red de colaboración mediante sub-grafos anidados con scopes de estado aislados.
- **Frecuencia / Vigencia:** Activo

### [SRC-002] CrewAI Framework & Runtime
- **Categoría:** Framework
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (CrewAI Inc.)
- **URL / Endpoint:** `https://docs.crewai.com/` (Repositorio: `https://github.com/crewAIInc/crewAI`)
- **Descripción & Relevancia SWE:** Framework para orquestación de agentes colaborativos basados en roles, metas y backstories. Estandariza la ejecución multi-agente tanto a través de procesos secuenciales deterministas como jerárquicos (`Process.hierarchical`) asistidos por un agente manager. Integra CrewAI Flows para flujos reactivos basados en eventos (`@listen`, `@router`), capas de memoria multi-nivel (Short-Term, Long-Term vía SQLite/Chroma, Entity Memory) y aislamiento/sandboxing en la ejecución de herramientas mediante contenedores y entornos virtuales.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Implementación y límites del orquestador jerárquico (`Process.hierarchical`), detección de loops de delegación y resolución de cuellos de botella del manager.
  - CrewAI Flows: Paradigma event-driven con tipado estricto, branching condicional y control de estado global no lineal.
  - Mecanismos de sandboxing y contención en la ejecución de código por herramientas agénticas (`BaseTool`).
- **Frecuencia / Vigencia:** Activo

### [SRC-003] Microsoft AutoGen v0.4+ Architecture
- **Categoría:** Framework
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Microsoft Research)
- **URL / Endpoint:** `https://microsoft.github.io/autogen/` (Repositorio: `https://github.com/microsoft/autogen`)
- **Descripción & Relevancia SWE:** Rediseño arquitectónico completo que traslada el paradigma agéntico hacia el Modelo de Actores (Actor Model) y una arquitectura basada en eventos asíncrona y distribuida. Separa responsabilidades en capas desacopladas (`autogen-core` para infraestructura de actores y paso de mensajes, `autogen-agentchat` para la API conversacional de alto nivel y `autogen-ext` para extensiones modulares). Establece el estándar para sandboxing de ejecución de código vía `DockerCommandLineCodeExecutor`, observabilidad con OpenTelemetry y comunicación sin bloqueo entre agentes independientes.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Primitivas del Actor Model en `autogen-core`: Mailboxes asíncronos, tópicos pub/sub y direccionamiento de agentes en entornos distribuidos.
  - Políticas de sandboxing y aislamiento en contenedores para mitigar riesgos de Remote Code Execution (RCE) e inyección de comandos.
  - Patrones de orquestación complejos (`SelectorGroupChat`, arquitecturas Swarm y Magentic-One) implementados sobre el nuevo runtime.
- **Frecuencia / Vigencia:** Activo

### [SRC-004] Microsoft Semantic Kernel SDK
- **Categoría:** Framework
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Microsoft)
- **URL / Endpoint:** `https://learn.microsoft.com/en-us/semantic-kernel/overview/` (Repositorio: `https://github.com/microsoft/semantic-kernel`)
- **Descripción & Relevancia SWE:** SDK de orquestación de IA agéntica de grado empresarial construido sobre patrones estándar de ingeniería de software (Inyección de Dependencias, Middleware Pipelines, IoC Containers) disponible para C#, Python y Java. Aporta estándares rigurosos de control de herramientas mediante `KernelPlugin` con esquemas tipados JSON Schema/OpenAPI/MCP, un pipeline de interceptores (`Filters`) que permite aplicar políticas Zero Trust antes y después de invocaciones de funciones o prompts, y controles deterministas de auto-invocación (`MaximumAutoInvokeAttempts`) para evitar bucles desbocados.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Pipeline de Filtros (`IFunctionInvocationFilter`, `IPromptRenderFilter`) para auditoría, validación de esquemas y sandboxing lógico en tiempo de ejecución.
  - Orquestación agéntica con `AgentGroupChat`, estrategias de terminación deterministas (`TerminationStrategy`) y selección (`SelectionStrategy`).
  - Integración nativa con Model Context Protocol (MCP) y especificaciones OpenAPI para consumo de herramientas desacopladas.
- **Frecuencia / Vigencia:** Activo

### [SRC-005] LlamaIndex Workflows & Event-Driven Agent Architecture
- **Categoría:** Framework
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (LlamaIndex)
- **URL / Endpoint:** `https://docs.llamaindex.ai/en/stable/module_guides/workflow/` (Repositorio: `https://github.com/run-llama/llama_index`)
- **Descripción & Relevancia SWE:** Framework de orquestación agéntica reactiva dirigida por eventos (`Event-Driven Architecture`). Reemplaza grafos y cadenas estáticas por funciones asíncronas (`@step`) que consumen y emiten eventos tipados. Estandariza patrones no lineales esenciales en SWE: bifurcaciones paralelas (fan-out), agregaciones sincronizadas (fan-in / multi-event join mediante `ctx.collect_events`), manejo de estado contextual aislado (`Context`), terminación controlada con `StopEvent` y capacidad de despliegue como microservicios distribuidos mediante LlamaAgents.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Patrón Fan-Out / Fan-In y sincronización asíncrona de eventos múltiples en pipelines de validación concurrente.
  - Manejo de estado transaccional, checkpoints y streaming de eventos en vivo para observabilidad.
  - Desacoplamiento del plano de control agéntico y comunicación vía message brokers.
- **Frecuencia / Vigencia:** Activo

### [SRC-006] OpenAI Agents SDK & Responses API
- **Categoría:** Framework
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (OpenAI)
- **URL / Endpoint:** `https://github.com/openai/openai-agents-python` (Docs: `https://openai.github.io/openai-agents-python/` | API: `https://platform.openai.com/docs/api-reference/responses`)
- **Descripción & Relevancia SWE:** Arquitectura oficial y minimalista de OpenAI para orquestación agéntica de grado productivo. En conjunción con el endpoint `/v1/responses`, estandariza primitivas formales de `Handoffs` tipados entre agentes con preservación de contexto, guardrails estructurados (Pydantic) de entrada y salida, loops nativos de ejecución de herramientas gestionados en servidor o cliente con persistencia (`store: true`), y mecanismos optimizados de prompt caching para controlar costos en refactorizaciones de software a gran escala.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Protocolos de delegación y transferencia de estado en Handoffs entre agentes de software.
  - Blindaje determinista con Guardrails tipados previo a comandos de mutación de código.
  - Gestión de estado persistente y optimización de token-cache con la Responses API (`/v1/responses`).
- **Frecuencia / Vigencia:** Activo

### [SRC-007] Anthropic Research: "Building Effective Agents"
- **Categoría:** Framework
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Anthropic)
- **URL / Endpoint:** `https://www.anthropic.com/research/building-effective-agents` (Cookbook: `https://github.com/anthropics/anthropic-cookbook/tree/main/patterns/agents`)
- **Descripción & Relevancia SWE:** Guía fundacional de ingeniería agéntica de Anthropic. Formaliza la distinción crítica entre Workflows deterministas (control de flujo en código tradicional) y Agents (bucles autónomos dirigidos por LLMs). Define la taxonomía canónica de los 5 patrones arquitectónicos: Prompt Chaining, Routing, Parallelization, Orchestrator-Workers y Evaluator-Optimizer. Establece el principio de diseño de "complejidad mínima viable" para mitigar la degradación de atención (*context rot*) y el consumo de tokens en tareas de desarrollo.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Patrón Orchestrator-Workers para tareas de refactorización y testing distribuido.
  - Ciclos de retroalimentación cerrada con el patrón Evaluator-Optimizer para generación y verificación de código.
  - Estrategias de aislamiento de contexto para evitar la degradación de atención (*context rot*).
- **Frecuencia / Vigencia:** Activo

### [SRC-008] Anthropic Claude Code & Tool Use Architecture
- **Categoría:** Framework
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Anthropic)
- **URL / Endpoint:** `https://docs.anthropic.com/en/docs/claude-code/overview` (Tools: `https://docs.anthropic.com/en/docs/agents-and-tools`)
- **Descripción & Relevancia SWE:** Implementación de referencia de Anthropic para agentes autónomos aplicados directamente al ciclo de vida del software en terminal, IDE y CI/CD. Estandariza la separación estricta entre herramientas locales de usuario y herramientas remotas, la gobernanza de contexto persistente mediante directrices jerárquicas obligatorias (`CLAUDE.md`), el sistema modular de Skills invocables bajo demanda, y la federación de herramientas a través del Model Context Protocol (MCP).
- **Temas Clave a Profundizar (para Oleada 2):**
  - Implementación de políticas de persistencia y contexto de proyecto vía archivos deterministas (`CLAUDE.md` / `SKILL.md`).
  - Seguridad y sandboxing en la ejecución de comandos shell y mutación atómica de archivos con diff review.
  - Integración y federación de herramientas mediante el protocolo abierto MCP.
- **Frecuencia / Vigencia:** Activo

### [SRC-009] Google Agent Development Kit (ADK) & Google Antigravity
- **Categoría:** Framework
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Google DeepMind / Google Cloud)
- **URL / Endpoint:** `https://google.github.io/adk-docs/` (Repo: `https://github.com/google/adk-python` | Portal: `https://antigravity.google`)
- **Descripción & Relevancia SWE:** Framework agéntico *code-first* y empresarial de Google optimizado para la familia de modelos Gemini y entornos de desarrollo autónomos. Aporta un motor de ejecución en grafo con enrutamiento declarativo y checkpoints Human-in-the-Loop (HITL), primitivas formales de composición multi-agente (`Task API`), arquitectura de seguridad Zero-Trust para entornos de código sensible y el entorno de inspección visual de trazas (ADK Dev UI).
- **Temas Clave a Profundizar (para Oleada 2):**
  - Motor de ejecución en grafo con checkpoints Human-in-the-Loop (HITL) para control de cambios críticos.
  - Arquitectura Zero-Trust y ejecución de herramientas en sandboxes aislados de Linux.
  - Patrón Task API para orquestación colaborativa multi-agente en tareas complejas de software.
- **Frecuencia / Vigencia:** Activo

---

## DOMINIO 2: PROTOCOLOS, ESTÁNDARES DE HERRAMIENTAS E INTEROPERABILIDAD

### [SRC-010] Model Context Protocol (MCP) Core Specification
- **Categoría:** Protocolo
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Linux Foundation / Agentic AI Foundation / Anthropic)
- **URL / Endpoint:** `https://spec.modelcontextprotocol.io/` (Repo: `https://github.com/modelcontextprotocol/specification`)
- **Descripción & Relevancia SWE:** Especificación técnica fundacional basada en JSON-RPC 2.0 que desacopla la inteligencia del modelo de la ejecución de herramientas. Define el handshake de inicialización, la negociación bidireccional de capacidades (`capabilities`), las tres primitivas ontológicas (`tools`, `resources`, `prompts`) y la validación tipada estricta con esquemas JSON Schema (borrador 2020-12). Proporciona la interfaz universal para que agentes consuman compiladores, shells, depuradores y analizadores estáticos.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Negociación de capacidades (`capabilities` exchange) y gestión de ciclo de vida/versionado de protocolo.
  - Primitivas de llamada a herramientas (`tools/list`, `tools/call`), progreso asíncrono y cancelación (`$/cancelRequest`).
  - Recursos (`resources/read`, `resources/subscribe`) y sincronización reactiva de estado en tiempo real.
- **Frecuencia / Vigencia:** Activo

### [SRC-011] MCP TypeScript SDK
- **Categoría:** Protocolo
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Linux Foundation / Anthropic)
- **URL / Endpoint:** `https://github.com/modelcontextprotocol/typescript-sdk`
- **Descripción & Relevancia SWE:** Implementación canónica de referencia para servidores y clientes MCP en JavaScript/TypeScript y entornos cliente como extensiones de VS Code o aplicaciones Electron. Implementa transportes `StdioServerTransport` y `SSEServerTransport`, validación con esquemas Zod en tiempo de ejecución y enrutamiento asíncrono tipado.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Capa de transporte: gestión de flujos STDIO vs multiplexación y reconexión en SSE/Streamable HTTP.
  - Validación dinámica con Zod mapeado automáticamente a JSON Schema 2020-12.
  - Enrutamiento asíncrono de peticiones concurrentes, manejo de timeouts y propagación de `AbortSignal`.
- **Frecuencia / Vigencia:** Activo

### [SRC-012] MCP Python SDK
- **Categoría:** Protocolo
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Linux Foundation / Anthropic)
- **URL / Endpoint:** `https://github.com/modelcontextprotocol/python-sdk`
- **Descripción & Relevancia SWE:** Implementación oficial para Python construida sobre `asyncio` y `anyio`. Permite la exposición declarativa de herramientas mediante `@mcp.tool()`, con autogeneración de esquemas JSON a partir de type hints y modelos Pydantic v2. Incluye suite CLI de inspección (`mcp dev`).
- **Temas Clave a Profundizar (para Oleada 2):**
  - Integración nativa con Pydantic v2 para validación determinista de argumentos y retornos.
  - Arquitectura asíncrona AnyIO para I/O sin bloqueo durante la ejecución de herramientas pesadas.
  - Verificación de contratos con la herramienta de inspección oficial `mcp dev`.
- **Frecuencia / Vigencia:** Activo

### [SRC-013] MCP Reference Servers & Integration Catalog
- **Categoría:** Protocolo
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Linux Foundation / Anthropic)
- **URL / Endpoint:** `https://github.com/modelcontextprotocol/servers` (Catálogo: `https://modelcontextprotocol.io/examples`)
- **Descripción & Relevancia SWE:** Repositorio oficial con implementaciones de referencia de herramientas críticas para ingeniería de software: manipulación segura de archivos (`server-filesystem`), operaciones de control de versiones (`mcp-server-git`), introspección de bases de datos (`postgres`, `sqlite`) y memoria contextual.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Restricción de rutas seguras (directory allowlisting / chroot) y prevención de path traversal.
  - Exposición de interfaces Git (diff, branch, log, commit) como herramientas deterministas.
  - Separación formal entre recursos de solo lectura (`resources`) y herramientas con mutación (`tools`).
- **Frecuencia / Vigencia:** Activo

### [SRC-014] MCP Security, Authorization & Sandboxing Framework
- **Categoría:** Protocolo
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Linux Foundation / Anthropic)
- **URL / Endpoint:** `https://modelcontextprotocol.io/docs/concepts/security`
- **Descripción & Relevancia SWE:** Directrices de seguridad y arquitectura que establecen el límite de seguridad gobernado por el Host (Host-Controlled Security Boundary). Define estándares de autorización OAuth 2.1 para transportes remotos, separación estricta de canales (`stdout` para datos, `stderr` para diagnósticos) y defensas contra inyecciones indirectas de prompt en llamadas a herramientas.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Superficies de ataque: transporte local STDIO vs HTTP/SSE remoto.
  - Mitigación de inyecciones indirectas de prompt y problemas de "Confused Deputy".
  - Contención de ejecución con sandboxing a nivel de SO (Docker, WASI, seccomp).
- **Frecuencia / Vigencia:** Activo

### [SRC-015] JSON-RPC 2.0 Specification & Tooling Interface
- **Categoría:** Protocolo
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (JSON-RPC Working Group)
- **URL / Endpoint:** `https://www.jsonrpc.org/specification`
- **Descripción & Relevancia SWE:** Estándar canónico agnóstico al transporte para invocación remota de procedimientos sin estado. Base operativa de MCP y de las APIs de Function Calling de la industria. Define la estructura de payloads unificados (`jsonrpc`, `method`, `params`, `id`, `result`, `error`), notificaciones asíncronas (`id: null`) y códigos de error estándar (-32700 a -32603) que evitan desalineaciones durante el ciclo agéntico.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Implementación sobre STDIO frente a HTTP streaming para evitar inyecciones de comandos.
  - Validación de esquemas estrictos (`inputSchema`) en refactorización y análisis estático.
  - Semántica de idempotencia y timeouts en modificaciones masivas de código.
- **Frecuencia / Vigencia:** Activo / Estándar Permanente

### [SRC-016] Agent-to-Agent (A2A) Protocol Specification
- **Categoría:** Protocolo
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Linux Foundation / a2aproject, respaldado por Google, AWS, Cisco, IBM, Microsoft)
- **URL / Endpoint:** `https://a2a-protocol.org` (Repo: `https://github.com/a2aproject/A2A`)
- **Descripción & Relevancia SWE:** Estándar abierto y descentralizado de comunicación inter-agente desarrollado bajo el auspicio de la Linux Foundation. Permite la interoperabilidad y delegación estructurada entre agentes SWE heterogéneos construidos sobre diferentes frameworks. Introduce Agent Cards para negociación semántica de capacidades y gestión de ciclo de vida de tareas distribuidas (`task state management`).
- **Temas Clave a Profundizar (para Oleada 2):**
  - Serialización y transferencia de estado de workspace (Task Context Handoff) sin degradación de contexto.
  - Protocolos de autenticación, firma criptográfica y RBAC entre agentes colaboradores.
  - Coordinación de flujos síncronos (JSON-RPC) y reactivos (webhooks, SSE) en CI/CD agéntico.
- **Frecuencia / Vigencia:** Activo

### [SRC-017] W3C/WHATWG Server-Sent Events (SSE) & IETF RFC 6455 WebSockets
- **Categoría:** Protocolo
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (WHATWG / W3C & IETF)
- **URL / Endpoint:** `https://html.spec.whatwg.org/multipage/server-sent-events.html` (IETF RFC 6455: `https://datatracker.ietf.org/doc/html/rfc6455`)
- **Descripción & Relevancia SWE:** Estándares oficiales para streaming en tiempo real. SSE (`text/event-stream`) provee un canal unidireccional para streaming de trazas de compilación, ejecución de pruebas unitarias y emisión de pensamientos CoT. RFC 6455 (WebSockets) provee canales bidireccionales full-duplex de baja latencia requeridos para terminales interactivas PTY/TTY en herramientas agénticas.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Resiliencia de conexión y reanudación de streams de ejecución mediante `Last-Event-ID`.
  - Control de contrapresión (Backpressure Management) ante ráfagas masivas de salida de tests.
  - Multiplexación y enmarcado de canales de control agéntico y datos stdio.
- **Frecuencia / Vigencia:** Activo / Estándar Permanente

### [SRC-018] E2B (Open-Source Sandboxes for AI Agents)
- **Categoría:** Protocolo
- **Nivel de Autoridad:** Tier 2: Comunidad Especializada/Mantenedores (e2b-dev)
- **URL / Endpoint:** `https://github.com/e2b-dev/E2B` (Docs: `https://docs.e2b.dev`)
- **Descripción & Relevancia SWE:** Plataforma y conjunto de especificaciones de código abierto (Apache-2.0) diseñada para la ejecución segura y aislada de código generado por agentes de software. Emplea microVMs Linux efímeras respaldadas por Firecracker con capacidades stateful (pausa, reanudación y snapshots de filesystem y memoria), streaming de stdout/stderr y aislamiento perimetral de red.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Checkpointing y snapshots de estado (Memory & Filesystem) para rollbacks instantáneos ante modificaciones defectuosas.
  - Aislamiento perimetral de red (DNS y egreso restringido) para evitar exfiltración de credenciales `.env`.
  - Arquitectura del daemon in-VM de control y comunicación sobre sockets vsock.
- **Frecuencia / Vigencia:** Activo

### [SRC-019] AWS Firecracker MicroVMs
- **Categoría:** Protocolo
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Amazon Web Services Open Source)
- **URL / Endpoint:** `https://github.com/firecracker-microvm/firecracker` (Docs: `https://firecracker-microvm.github.io/`)
- **Descripción & Relevancia SWE:** Monitor de Máquinas Virtuales (VMM) de código abierto en Rust sobre KVM. Permite instanciar microVMs seguras con tiempos de arranque < 5 ms y consumo < 5 MiB de RAM. Constituye el pilar de aislamiento de hardware de infraestructuras multi-tenant (AWS Lambda, Fargate, E2B) erradicando el riesgo de escape de contenedor (*container breakout*) en ejecución de código no confiable.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Aislamiento por agente mediante dispositivos de red virtuales `virtio-net` y túneles TAP.
  - Capas de contención adicionales: Jailer, filtros seccomp y cgroups para el proceso VMM.
  - MicroVM snapshotting y restauración paralela para acelerar la ejecución concurrente de tests en pipelines SWE.
- **Frecuencia / Vigencia:** Activo

### [SRC-020] Modal Labs Sandboxes
- **Categoría:** Protocolo
- **Nivel de Autoridad:** Tier 2: Comunidad Especializada/Mantenedores (Modal Labs)
- **URL / Endpoint:** `https://modal.com/docs/guide/sandboxes`
- **Descripción & Relevancia SWE:** Arquitectura de sandboxing en la nube y SDK de aislamiento basado en gVisor (`runsc`) para ejecución masiva y concurrente de código generado por agentes de software. Provee control de procesos con timeouts granulares, streaming interactivo de entrada/salida (`stdin`/`stdout`/`stderr`), inyección segura de secretos y volúmenes persistentes.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Emulación de syscalls con gVisor y compatibilidad para herramientas de compilación complejas (C, Rust).
  - Ciclo de vida de procesos efímeros, timeouts dinámicos y garbage collection de artefactos.
  - Persistencia incremental con Filesystem Snapshots en bucles de depuración iterativos.
- **Frecuencia / Vigencia:** Activo

### [SRC-021] OpenTelemetry Semantic Conventions for Generative AI & Autonomous Agents
- **Categoría:** Protocolo
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (CNCF / OpenTelemetry)
- **URL / Endpoint:** `https://github.com/open-telemetry/semantic-conventions-genai` (Specs: `https://opentelemetry.io/docs/specs/semconv/`)
- **Descripción & Relevancia SWE:** Especificación técnica estándar y neutral frente a proveedores para la captura de trazas distribuidas, métricas y spans en flujos de trabajo agénticos e inferencia de modelos:
  - Estandariza spans bajo el namespace `gen_ai.*` (operaciones `invoke_agent`, `execute_tool`, `chat`), registrando atributos formales como `gen_ai.agent.id`, `gen_ai.agent.name`, nombres de herramientas y salidas intermedias.
  - Define métricas unificadas (`gen_ai.client.operation.duration`, `gen_ai.client.token.usage`) para monitorear latencia por etapa, consumo de tokens y tasa de fallos tanto en modelos como en la ejecución de herramientas de terminal/build.
  - Permite correlacionar cada cambio o Pull Request generado con el árbol completo de ejecución de herramientas mediante W3C TraceContext.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Jerarquía y Propagación de Contexto en Spans Agénticos (Root Agent -> Delegated Subagent -> Tool Execution Spans).
  - Instrumentación Estándar de Llamadas y Respuestas en el Protocolo MCP (Model Context Protocol).
  - Definición de Alertas y Presupuestos Operativos de Latencia y Consumo de Tokens en Pipelines CI/CD Agénticos.
- **Frecuencia / Vigencia:** Activo

### [SRC-022] OWASP Top 10 for Large Language Model Applications & GenAI
- **Categoría:** Protocolo
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (OWASP Foundation)
- **URL / Endpoint:** `https://genai.owasp.org/llm-top-10/` (Project: `https://owasp.org/www-project-top-10-for-large-language-model-applications/`)
- **Descripción & Relevancia SWE:** Marco estandarizado que cataloga y proporciona mitigaciones críticas frente a los principales vectores de ataque y fallos en sistemas basados en LLMs y agentes autónomos:
  - **LLM06 (Excessive Agency):** Aborda directamente el riesgo de otorgar a los agentes capacidades de ejecución sin supervisión (tool use desenfrenado, comandos de consola arbitrarios, operaciones de filesystem desmedidas). Impone el Principio de Menor Privilegio (PoLP), sandboxing y barreras de autorización humana explícita (Human-in-the-Loop) para mitigar la ejecución de código destructivo (`rm -rf`, alteración de infraestructuras o borrado accidental).
  - **LLM02 (Sensitive Information Disclosure):** Previene la fuga de secretos, credenciales API, variables `.env`, llaves SSH y código propietario sensible mediante el rastreo y sanitización en trazas, prompts y respuestas del modelo.
  - **LLM01 / Indirect Prompt Injection:** Modela ataques donde código fuente no confiable, comentarios maliciosos o dependencias de terceros inyectan instrucciones que secuestran la lógica de ejecución del agente.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Mecanismos de Sandboxing y Principio de Menor Privilegio (PoLP) para Invocación de Herramientas (Tool Calling) en Agentes.
  - Defensas contra Inyección Indirecta de Prompt a través de Repositorios de Código y Árboles de Dependencias.
  - Detección y Enmascaramiento Automático de Secretos y Credenciales en Context Windows y Trazas del Agente.
- **Frecuencia / Vigencia:** Activo

### [SRC-023] NIST Artificial Intelligence Risk Management Framework (NIST AI RMF 1.0 & NIST AI 600-1)
- **Categoría:** Protocolo
- **Nivel de Autoridad:** Tier 1: Oficial/Gubernamental (NIST, U.S. Department of Commerce)
- **URL / Endpoint:** `https://www.nist.gov/itl/ai-risk-management-framework` (Portal AIRC: `https://airc.nist.gov/` | DOI: `https://doi.org/10.6028/NIST.AI.100-1`)
- **Descripción & Relevancia SWE:** Marco integral de gestión de riesgos organizado en cuatro funciones esenciales: GOVERN, MAP, MEASURE y MANAGE, complementado por el perfil **NIST AI 600-1** (Generative AI Profile):
  - Exige la definición formal de fronteras de autonomía, responsabilidades institucionales y supervisión humana previa a la integración de código generado en ramas productivas.
  - Proporciona directrices para evaluar riesgos de degradación de bases de código, inyección de dependencias inexistentes ("package hallucination / dependency squatting") y proliferación de vulnerabilidades de seguridad (CWEs).
  - Provee marcos de validación rigurosos basados en métricas auditables (pruebas automáticas, análisis estático SAST, linting y verificación de consistencia arquitectónica).
- **Temas Clave a Profundizar (para Oleada 2):**
  - Aplicación de las Funciones "Govern" y "Manage" a los Ciclos de Vida de Generación Autónoma de Software.
  - Diseño de Circuit Breakers Institucionales ante Anomalías o Fallos de Regresión Recurrentes del Agente.
  - Mapeo de Vulnerabilidades de Código Generado según el Perfil NIST AI 600-1 (Generative AI Profile).
- **Frecuencia / Vigencia:** Activo

### [SRC-024] MITRE ATLAS™ (Adversarial Threat Landscape for AI Systems)
- **Categoría:** Protocolo
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (The MITRE Corporation)
- **URL / Endpoint:** `https://atlas.mitre.org/` (Matrices: `https://atlas.mitre.org/matrices/ATLAS`)
- **Descripción & Relevancia SWE:** Marco análogo a MITRE ATT&CK específico para sistemas de IA y modelos de lenguaje, que tipifica formalmente tácticas, técnicas y mitigaciones ante ataques a agentes autónomos:
  - **Exfiltración vía Invocación de Herramientas Agénticas (AML.T0054):** Modela cómo un agente con excesivas facultades puede ser inducido a exfiltrar secretos de desarrollo, variables de entorno o código fuente hacia servidores remotos.
  - **Inyección Indirecta de Prompt y Envenenamiento de Contexto (AML.T0051):** Tipifica ataques adversarios mediante datos incrustados en repositorios (READMEs, issues, commits o librerías externas) diseñados para forzar al agente a saltarse restricciones de seguridad o introducir backdoors.
  - **Marco SAFE-AI:** Directrices técnicas de seguridad en profundidad para proteger pipelines de desarrollo de software agéntico frente a manipulación no detectada.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Modelado de Amenazas Adversarias contra Agentes de Software según la Matriz ATLAS.
  - Arquitectura de Filtros de Entrada/Salida (Input/Output Guardrails) y Verificación Estricta de Herramientas CLI.
  - Protocolos de Red Teaming y Simulación de Ataques de Inyección Indirecta en Proyectos de Software Abiertos y Cerrados.
- **Frecuencia / Vigencia:** Activo

---

## DOMINIO 3: PATRONES DE RAZONAMIENTO Y ARQUITECTURA SWE

### [SRC-025] ReAct: Synergizing Reasoning and Acting in Language Models
- **Categoría:** Paper
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (ICLR 2023 / Princeton Univ & Google Research)
- **URL / Endpoint:** `https://arxiv.org/abs/2210.03629` (Repo: `https://github.com/ysymyth/ReAct`)
- **Descripción & Relevancia SWE:** Publicación fundacional que establece el bucle algorítmico intercalado de Pensar-Actuar-Observar (*Thought-Action-Observation loop*). Fundamenta el ciclo operativo de todo agente de ingeniería de software: el agente formula una hipótesis sobre el código (`Thought`), emite un comando de terminal o lectura (`Action`), evalúa la salida estándar o error del compilador/test (`Observation`) y reajusta su razonamiento en el siguiente paso.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Formalización matemática y gramática de transiciones del ciclo agéntico $\mathcal{T} = (c_1, a_1, o_1, \dots, c_t, a_t, o_t)$.
  - Estrategias de poda y compresión de observaciones masivas de consola (evitar overflow de contexto).
  - Patrones de recuperación ante fallos de herramientas y mitigación de bucles repetitivos de acción.
- **Frecuencia / Vigencia:** Activo / Referencia Base

### [SRC-026] Reflexion: Language Agents with Verbal Reinforcement Learning
- **Categoría:** Paper
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (NeurIPS 2023 / Northeastern Univ, MIT & Princeton)
- **URL / Endpoint:** `https://arxiv.org/abs/2303.11366` (Repo: `https://github.com/noahshinn/reflexion`)
- **Descripción & Relevancia SWE:** Establece el paradigma de Aprendizaje por Refuerzo Verbal (*Verbal Reinforcement Learning*). Introduce la arquitectura Actor-Evaluador-AutoReflexión con memoria episódica en búfer de texto, donde el agente extrae lecciones cualitativas a partir de fallos en suites de tests o linters sin requerir reentrenamiento de pesos. Aumentó el pass@1 en HumanEval al 91%.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Topología del trío Actor-Evaluador-Reflexión y diseño de la memoria episódica acotada.
  - Formulación de heurísticas de evaluación en tiempo de compilación y ejecución.
  - Mitigación de bucles de auto-justificación y criterios de parada temprana.
- **Frecuencia / Vigencia:** Activo / Referencia Base

### [SRC-027] Teaching Large Language Models to Self-Debug (Self-Debugging)
- **Categoría:** Paper
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (ICLR 2024 / Google Research & Google DeepMind)
- **URL / Endpoint:** `https://arxiv.org/abs/2304.05128` (OpenReview: `https://openreview.net/forum?id=Ku7msdaP4i`)
- **Descripción & Relevancia SWE:** Formaliza el proceso de auto-depuración de código en modelos de lenguaje guiado exclusivamente por la retroalimentación del entorno de ejecución (intérprete, compilador y suite de pruebas) mediante prompts few-shot. Clasifica y valida tres niveles de feedback: simple (éxito/fallo), traceback de ejecución y explicación analítica (*rubber-duck debugging*). Demuestra que inyectar el traceback real junto a una explicación previa supera con creces el simple reintento o muestreo estocástico.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Análisis comparativo entre Feedback Simple, Traceback de Ejecución e Inferencia Explicativa.
  - Protocolo para inyección óptima de trazas de pila (*stack traces*) y mensajes de compilador en prompts de refactorización.
  - Prevención de regresiones colaterales durante la edición iterativa de módulos interconectados.
- **Frecuencia / Vigencia:** Activo / Referencia Base

### [SRC-028] Plan-and-Solve Prompting: Improving Zero-Shot Chain-of-Thought Reasoning
- **Categoría:** Paper
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (ACL 2023 / Singapore Management Univ)
- **URL / Endpoint:** `https://arxiv.org/abs/2305.04091` (Repo: `https://github.com/AGI-Edgerunners/Plan-and-Solve-Prompting`)
- **Descripción & Relevancia SWE:** Resuelve las deficiencias del Zero-Shot CoT clásico (pasos intermedios omitidos, desviaciones semánticas). Introduce una arquitectura en dos etapas: (1) Fase de Planificación (*Plan*), descomponiendo el problema en un DAG de subtareas ordenadas con dependencias explícitas; y (2) Fase de Resolución (*Solve*), ejecutando cada subtarea arrastrando el contexto. Aporta al estándar la separación estricta entre diseño/WBS y codificación.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Desacoplamiento arquitectónico entre planificador de alto nivel (*Planner*) y ejecutor táctico (*Solver*).
  - Estrategia PS+: extracción explícita de variables de contexto y restricciones operativas pre-ejecución.
  - Descomposición algorítmica de historias de usuario complejas y tareas de refactorización en DAGs ejecutables.
- **Frecuencia / Vigencia:** Activo

### [SRC-029] Self-Refine: Iterative Refinement with Self-Feedback
- **Categoría:** Paper
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (NeurIPS 2023 / CMU, AI2 & Google Research)
- **URL / Endpoint:** `https://arxiv.org/abs/2303.17651` (Repo: `https://github.com/madaan/self-refine`)
- **Descripción & Relevancia SWE:** Marco autónomo de refinamiento iterativo donde un único LLM alterna cíclicamente tres roles: Generador, Crítico y Refinador. Aborda la optimización no funcional del software (mantenibilidad, legibilidad, complejidad asintótica $O(n)$ vs $O(n^2)$ y guías de estilo). Constituye el núcleo de diseño para revisores automáticos de Pull Requests y linters semánticos internos.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Protocolo de auto-evaluación multi-criterio desacoplado y mitigación de complacencia (*sycophancy bias*).
  - Trade-offs en SWE: convergencia de calidad vs consumo de tokens a través de múltiples ciclos ($k \le 4$).
  - Aplicación de Self-Refine en pipelines agénticos de revisión de código y optimización de rendimiento pre-fusión.
- **Frecuencia / Vigencia:** Activo

### [SRC-030] SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering
- **Categoría:** Paper
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (NeurIPS 2024 / Princeton University)
- **URL / Endpoint:** `https://arxiv.org/abs/2405.15793` (Repo: `https://github.com/princeton-nlp/SWE-agent`)
- **Descripción & Relevancia SWE:** Paper fundacional que formaliza el concepto de **Agent-Computer Interface (ACI)** frente a HCI. Demuestra que exponer terminales humanas convencionales sin filtrar produce fallos sistemáticos por sobrecarga de tokens y comandos interactivos bloqueantes. Introduce herramientas ergonómicas diseñadas para LLMs: visor de código paginado (100 líneas con números de línea), comandos de edición atómicos (`edit <start>:<end>`) y guardarraíles sintácticos proactivos (linters en caliente).
- **Temas Clave a Profundizar (para Oleada 2):**
  - Formalización del paradigma ACI vs HCI y reducción drástica de la tasa de alucinación operativa.
  - Arquitectura del runtime `SWEEnv` y virtualización en contenedores aislados con sesiones persistentes de shell (`SWE-ReX`).
  - Dinámica del bucle observación-pensamiento-acción y protocolos de parada segura en SWE-bench.
- **Frecuencia / Vigencia:** Activo

### [SRC-031] ACI Design Principles & Specialized Tool Specifications
- **Categoría:** Arquitectura
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (SWE-agent / Anthropic Standards)
- **URL / Endpoint:** `https://swe-agent.com/` (Commands: `https://github.com/princeton-nlp/SWE-agent/tree/main/config/commands` | Anthropic: `https://docs.anthropic.com/en/docs/build-with-claude/tool-use`)
- **Descripción & Relevancia SWE:** Catálogo y especificación de diseño de comandos optimizados específicamente para LLMs: visores de ventana móvil delimitados a un máximo configurable para evitar *context window blowout*, herramientas deterministas de edición atómica por rangos con verificación exacta de indentación, y compresión de feedback en consola.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Implementación de visores paginados y comandos de navegación relativa por saltos de línea.
  - Linter gatekeeping: intercepción y rechazo en tiempo de ejecución de modificaciones sintácticamente defectuosas.
  - Comparación y trade-offs entre primitivas `edit <start>:<end>` (SWE-agent) y `str_replace` (Anthropic).
- **Frecuencia / Vigencia:** Activo

### [SRC-032] Tree-sitter: Incremental Parsing System for Concrete Syntax Trees
- **Categoría:** Arquitectura
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Tree-sitter Project / Max Brunsfeld et al.)
- **URL / Endpoint:** `https://tree-sitter.github.io/tree-sitter/` (Queries: `https://tree-sitter.github.io/tree-sitter/using-parsers/query-syntax` | Repo: `https://github.com/tree-sitter/tree-sitter`)
- **Descripción & Relevancia SWE:** Sistema de parseo incremental de Concrete Syntax Trees (CST) determinista y tolerante a errores sintácticos de código en edición. Aporta al estándar SWE el motor de extracción estática de símbolos sin necesidad de compilar o desplegar LSPs pesados. Mediante su lenguaje de consultas basado en S-expressions (`@symbol.name`, `@function.def`), permite a los agentes inspeccionar de forma granular clases, funciones, parámetros e imports.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Parsing incremental y tolerancia a sintaxis inválida durante la edición interactiva de código.
  - S-expression query language: patrones para extracción multilingüe de definiciones y firmas.
  - Mapeo de coordenadas de código (AST node spans -> números de línea 1-indexed) para interoperar con herramientas ACI.
- **Frecuencia / Vigencia:** Activo

### [SRC-033] Aider Repository Map: Graph-Based Context Compression via Tree-sitter & PageRank
- **Categoría:** Arquitectura
- **Nivel de Autoridad:** Tier 2: Comunidad Especializada/Mantenedores (Paul Gauthier / Aider AI)
- **URL / Endpoint:** `https://aider.chat/docs/repomap.html` (Repo: `https://github.com/Aider-AI/aider`)
- **Descripción & Relevancia SWE:** Arquitectura de compresión y memoria de contexto para repositorios completos orientada a LLMs. Extrae símbolos e identificadores con Tree-sitter, construye un grafo de dependencias de llamadas/imports y aplica PageRank para identificar las estructuras más críticas del repositorio, proyectando las firmas de las entidades clave bajo un presupuesto estricto de tokens (ej. 1024 tokens).
- **Temas Clave a Profundizar (para Oleada 2):**
  - Algoritmo de grafo de dependencias y PageRank ponderado (priorización de archivos en foco).
  - Embalaje adaptable bajo presupuesto estricto de tokens (`--map-tokens`) con compresión semántica jerárquica.
  - Invalidación y actualización incremental de la memoria de repositorio durante los ciclos de edición.
- **Frecuencia / Vigencia:** Activo

### [SRC-034] cAST & RepoCoder: Structural Code Chunking via AST & Iterative Code Retrieval
- **Categoría:** Arquitectura
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (EMNLP 2023 / Findings EMNLP 2025; Microsoft Research)
- **URL / Endpoint:** `https://arxiv.org/abs/2506.15655` (cAST) | `https://arxiv.org/abs/2303.12570` (RepoCoder) (Repo: `https://github.com/microsoft/CodeT/tree/main/RepoCoder`)
- **Descripción & Relevancia SWE:** Demuestra que el chunking tradicional por líneas quiebra la semántica sintáctica de funciones y clases. Introduce un algoritmo recursivo de "split-then-merge" guiado por el AST (cAST) que preserva la coherencia estructural (+4.3 pts Recall@5). RepoCoder introduce el paradigma de RAG iterativo cross-file, donde el código preliminar generado por el LLM se reutiliza como consulta enriquecida para buscar símbolos dispersos a lo largo de todo el repositorio.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Algoritmo de particionamiento "Split-then-Merge" para embeddings y bases vectoriales de código estructural.
  - Bucle de retroalimentación iterativa consulta-generación-recuperación para resolución de dependencias cruzadas.
  - Benchmarks y métricas de evaluación de cobertura en memoria de repositorio (RepoEval, RepoBench).
- **Frecuencia / Vigencia:** Activo

### [SRC-035] Agentless: Demystifying LLM-based Software Engineering Agents
- **Categoría:** Paper
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Xia et al., arXiv 2024 / UIUC)
- **URL / Endpoint:** `https://arxiv.org/abs/2407.01489` (Repo: `https://github.com/OpenAutoCoder/Agentless`)
- **Descripción & Relevancia SWE:** Cuestiona frontalmente la necesidad de agentes autónomos complejos con bucles cerrados de decisión (ReAct/planificadores dinámicos) para resolver incidencias de software. Demuestra que un pipeline determinista en fases rígidas (Localización jerárquica de fallos -> Generación de parches con muestreo paralelo -> Validación sintáctica y de regresión) iguala o supera a agentes autónomos en SWE-bench Lite (32.00%) con un coste de tan solo $0.70 USD por problema frente a $2.50-$5.00+ de los agentes libres.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Arquitectura de localización jerárquica de fallos (Skeleton retrieval a nivel de archivo/clase/método).
  - Estrategias de muestreo paralelo de parches (Candidate Patch Sampling) y filtrado mediante tests locales.
  - Criterios cuantitativos para determinar cuándo usar un pipeline determinista estático frente a un agente interactivo.
- **Frecuencia / Vigencia:** Activo

### [SRC-036] Executable Code Actions Elicit Better LLM Agents (CodeAct)
- **Categoría:** Paper
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Wang et al., ICML 2024 / Base de OpenHands)
- **URL / Endpoint:** `https://arxiv.org/abs/2402.01030`
- **Descripción & Relevancia SWE:** Fundamenta la sustitución de esquemas JSON rígidos de invocación de herramientas (`tool_use`) por fragmentos de código ejecutable (Python interactivo en sandbox/REPL). Al utilizar código como espacio de acción universal, el agente puede componer lógicas de control complejas (bucles, filtros, transformaciones y llamadas encadenadas a APIs) dentro de un único turno, incrementando la tasa de éxito hasta en un 20% y capturando stdout/stderr directamente para auto-depuración inmediata.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Protocolo de aislamiento, timeouts y seguridad en sandboxes para la ejecución de código dinámico.
  - Reducción de latencia y costes de tokens mediante la agregación de acciones en scripts Python frente a múltiples round-trips de JSON tool-calling.
  - Fine-tuning y adaptación de modelos abiertos usando datasets de trayectorias CodeAct (CodeActInstruct).
- **Frecuencia / Vigencia:** Activo

### [SRC-037] LLM-based Agents for Automated Bug Fixing: How Far Are We?
- **Categoría:** Paper
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (ICSE 2026 Research Track / ByteDance & Peking Univ)
- **URL / Endpoint:** `https://arxiv.org/abs/2411.10213`
- **Descripción & Relevancia SWE:** Disección empírica rigurosa de 6 sistemas líderes de resolución de incidencias sobre SWE-bench Verified. Revela que más del 60% de los fallos globales provienen de una localización imprecisa o errónea de los archivos y símbolos defectuosos (Fault Localization bottleneck). Asimismo, demuestra que cuando los agentes intentan reproducir fallos generando scripts de prueba de manera autónoma, un alto porcentaje genera pruebas inválidas con falsos positivos.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Métodos híbridos de Fault Localization (combinación de análisis de dependencias de código, AST y búsqueda léxica/semántica).
  - Estrategias de aislamiento y verificación de tests de reproducción para evitar sobreajuste a falsos oráculos.
  - Análisis de regresión: por qué parches que superan tests locales fracasan en la suite de pruebas completa del proyecto.
- **Frecuencia / Vigencia:** Activo

### [SRC-038] Large Language Models for Software Engineering: A Systematic Literature Review
- **Categoría:** Paper
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (ACM TOSEM 2024 / Hou et al.)
- **URL / Endpoint:** `https://dl.acm.org/doi/10.1145/3643675` (Preprint: `https://arxiv.org/abs/2308.10620`)
- **Descripción & Relevancia SWE:** Revisa sistemáticamente 395 investigaciones científicas, organizando las capacidades de los LLMs a lo largo de todo el ciclo de vida del software: Requisitos, Arquitectura, Codificación, Testing/QA y Mantenimiento. Documenta los obstáculos críticos para la adopción en producción: alucinación de dependencias inexistentes (riesgo de supply chain attacks), inyección de vulnerabilidades CWE y la deuda técnica acumulada por código no idiomático.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Mapeo de agentes especializados por fase del ciclo de vida (diseño, codificación, revisión y testing).
  - Mitigación de riesgos de ciberseguridad y escaneo de vulnerabilidades pre-commit en flujos autónomos.
  - Métricas de calidad de código más allá del paso de pruebas unitarias (mantenibilidad, complejidad ciclomática).
- **Frecuencia / Vigencia:** Activo

---

## DOMINIO 4: BENCHMARKS Y EVALUACIÓN PARA AGENTES DE CÓDIGO

### [SRC-039] Paper Fundacional SWE-bench (Princeton NLP)
- **Categoría:** Benchmark
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Jimenez et al., ICLR 2024 Oral)
- **URL / Endpoint:** `https://arxiv.org/abs/2310.06770` (OpenReview: `https://openreview.net/forum?id=VTG305q3Mr`)
- **Descripción & Relevancia SWE:** Publicación fundacional (*"SWE-bench: Can Language Models Resolve Real-World GitHub Issues?"*). Sustituyó los micro-benchmarks de funciones sintéticas aisladas por un entorno realista de 2,294 tareas extraídas de pull requests reales en 12 repositorios Python populares de código abierto (Django, scikit-learn, sympy, pandas, etc.). Define el estándar metodológico donde el modelo recibe únicamente la descripción del issue y el commit base, debiendo sintetizar un parche de código (`diff`) validado contra la suite de pruebas unitarias del proyecto.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Formulación formal de la tarea: contexto $C = (R, I)$, parche $\hat{p}$ y oráculo de tests.
  - Taxonomía de capacidades evaluadas: localización de fallos a nivel de repo y edición multi-fichero.
  - Análisis de baselines fundacionales y rendimiento inicial de modelos de frontera (< 5%).
- **Frecuencia / Vigencia:** Archivo / Referencia Canónica

### [SRC-040] SWE-bench Verified (Princeton NLP & OpenAI)
- **Categoría:** Benchmark
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (OpenAI & Princeton University)
- **URL / Endpoint:** `https://openai.com/index/introducing-swe-bench-verified/` (Leaderboard: `https://www.swebench.com/verified.html`)
- **Descripción & Relevancia SWE:** Iniciativa conjunta diseñada para eliminar distorsiones métricas del benchmark original. Mediante una auditoría manual de 93 ingenieros de software sobre 1,699 instancias, se filtraron casos con descripciones ambiguas, oráculos defectuosos o entornos no deterministas, consolidando un "gold subset" de 500 instancias de alta calidad. Representa el estándar de oro de la industria para evaluar agentes de software de frontera (o1, o3, Claude 3.5/3.7 Sonnet).
- **Temas Clave a Profundizar (para Oleada 2):**
  - Rúbricas y criterios de exclusión humana: suficiencia de descripción y verificabilidad determinista.
  - Impacto en fidelidad métrica: reducción de falsos negativos y correlación entre calidad del issue y éxito del agente.
  - Auditorías de integridad y debate sobre memorización de parches ("gold patch memorization").
- **Frecuencia / Vigencia:** Activo

### [SRC-041] Subconjuntos Especializados: SWE-bench Lite & SWE-bench Multimodal
- **Categoría:** Benchmark
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Princeton NLP / ICLR 2025)
- **URL / Endpoint:** `https://www.swebench.com/lite.html` (Lite) | `https://arxiv.org/abs/2409.16165` (Multimodal)
- **Descripción & Relevancia SWE:** Especificación de subconjuntos para optimización de cómputo y expansión multimodal. **SWE-bench Lite** selecciona 300 instancias autocontenidas que modifican un único archivo y <= 3 bloques de edición (`hunks`), prescindiendo de pruebas basadas en strings de error. **SWE-bench Multimodal** extiende la suite a 617 tareas sobre 17 repositorios de JavaScript/TypeScript, donde la especificación del bug requiere procesar obligatoriamente imágenes (capturas de UI web, diagramas, mockups y errores visuales).
- **Temas Clave a Profundizar (para Oleada 2):**
  - Criterios cuantitativos de filtrado en SWE-bench Lite: balance entre representatividad y costo.
  - Arquitectura de SWE-bench Multimodal: integración de modelos VLM, oráculos de renderizado web y headless browsers.
  - Contención de deriva de dependencias web (browser drift) en entornos gráficos de testing.
- **Frecuencia / Vigencia:** Activo

### [SRC-042] Repositorio y Harness de Evaluación Oficial de SWE-bench
- **Categoría:** Benchmark
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (princeton-nlp/SWE-bench)
- **URL / Endpoint:** `https://github.com/princeton-nlp/SWE-bench`
- **Descripción & Relevancia SWE:** Implementación técnica canónica y motor de ejecución (`swebench.harness`) en contenedores Docker aislados. Garantiza reproducibilidad experimental aislando dependencias en el `base_commit`, aplicando el parche sintético y ejecutando la validación dual estricta: `FAIL_TO_PASS` (tests que fallaban antes y deben pasar tras el parche) y `PASS_TO_PASS` (tests preexistentes que no deben romper). Define la métrica formal Pass@1.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Ciclo de vida del contenedor Docker: caching de compilación, dependencias herméticas y timeouts.
  - Mecánica del oráculo dual (`FAIL_TO_PASS` vs `PASS_TO_PASS`) y descarte de regresiones.
  - Protocolo de ejecución distribuida para cálculo riguroso de Pass@1 y coste por instancia.
- **Frecuencia / Vigencia:** Activo

### [SRC-043] Leaderboard Oficial de SWE-bench & Metodologías Anti-Trampas
- **Categoría:** Benchmark
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Princeton NLP)
- **URL / Endpoint:** `https://www.swebench.com/`
- **Descripción & Relevancia SWE:** Plataforma centralizada de registro y verificación del estado del arte en SWE agéntico. Establece las reglas de evaluación estricta: prohibición de accesos no autorizados al historial del repositorio (como `git log` para espiar commits de resolución), requerimiento de envío de trayectorias completas de ejecución (trajectory logs) para auditoría forense y prevención de fugas de oráculos de prueba en el contexto del agente.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Fugas de historial Git (`git log peeking`) y exploits de entorno.
  - Protocolo de auditoría de trayectorias (Trajectory Logging) de llamadas a herramientas y shell.
  - Transición hacia benchmarks vivos y decontaminados (SWE-rebench).
- **Frecuencia / Vigencia:** Activo

### [SRC-044] EvalPlus (HumanEval+ & MBPP+) / Framework de Evaluación Rigurosa
- **Categoría:** Benchmark
- **Nivel de Autoridad:** Tier 2: Comunidad Especializada/Mantenedores (UIUC / EvalPlus Team)
- **URL / Endpoint:** `https://github.com/evalplus/evalplus` (Leaderboard: `https://evalplus.github.io/leaderboard.html` | Paper: `https://arxiv.org/abs/2305.01210`)
- **Descripción & Relevancia SWE:** Aborda el problema de la insuficiencia de tests en benchmarks estáticos clásicos. Mediante síntesis automatizada de tests asistida por LLMs y mutación basada en cobertura de código, amplía los casos de prueba por un factor de 80x en HumanEval+ y 35x en MBPP+. Demuestra caídas de hasta un 29% en `pass@k` al enfrentarse a suites densas, convirtiéndose en un oráculo indispensable para auto-depuración e impidiendo falsos positivos.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Tests mutacionales y differential testing automatizado para verificar contratos de código.
  - Cuantificación de degradación métrica (`pass@k` inflado vs riguroso) en pipelines agénticos.
  - Integración de oráculos sintéticos como harness de evaluación offline en pre-release.
- **Frecuencia / Vigencia:** Activo

### [SRC-045] GAIA: General AI Assistants Benchmark
- **Categoría:** Benchmark
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Meta AI, Hugging Face, AutoGPT)
- **URL / Endpoint:** `https://huggingface.co/datasets/gaia-benchmark/GAIA` (Leaderboard: `https://huggingface.co/spaces/gaia-benchmark/leaderboard` | Paper: `https://arxiv.org/abs/2311.12983`)
- **Descripción & Relevancia SWE:** Benchmark multimodal y multi-herramienta de 466 tareas complejas del mundo real clasificadas en tres niveles de dificultad (Nivel 1: <5 pasos; Nivel 2: 5-10 pasos y multi-tool; Nivel 3: planificación abierta de largo horizonte). Evalúa la interacción agéntica completa con el entorno (tool use, navegación web, inspección y procesamiento de PDFs, planillas, código y binarios) con oráculos de respuesta factual deterministas sin LLM-judges.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Validación determinista de salidas sin dependencia de evaluadores LLM.
  - Resiliencia frente a fallas de parsing de herramientas externas y timeouts.
  - Descomposición jerárquica de tareas multi-paso de largo horizonte (Level 3 tasks).
- **Frecuencia / Vigencia:** Activo

### [SRC-046] AgentBench: Evaluating LLMs as Agents
- **Categoría:** Benchmark
- **Nivel de Autoridad:** Tier 2: Comunidad Especializada/Mantenedores (THUDM / Tsinghua University)
- **URL / Endpoint:** `https://github.com/THUDM/AgentBench` (Paper: `https://arxiv.org/abs/2308.03688`)
- **Descripción & Relevancia SWE:** Framework de evaluación multidimensional en bucles interactivos cerrados a lo largo de 8 entornos. Sus entornos clave para SWE son Operating System (OS / Bash) y Database (DB / SQL), donde el agente opera dentro de contenedores Docker reales ejecutando comandos shell, navegando directorios, resolviendo errores de configuración del sistema y manipulando esquemas de datos relacionales.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Sandboxing en contenedores Docker reproducibles para ejecución de comandos shell.
  - Métricas de degradación multi-turno y análisis de horizonte de fallo en consola.
  - Integración de Function Calling y RL en agentes de sistema operativo.
- **Frecuencia / Vigencia:** Activo

### [SRC-047] InterCode: Standard Benchmark for Interactive Coding
- **Categoría:** Benchmark
- **Nivel de Autoridad:** Tier 2: Comunidad Especializada/Mantenedores (Princeton NLP)
- **URL / Endpoint:** `https://github.com/princeton-nlp/intercode` (Portal: `https://intercode-benchmark.github.io/` | Paper: `https://arxiv.org/abs/2306.14898`)
- **Descripción & Relevancia SWE:** Formaliza la programación agéntica como un Proceso de Decisión de Markov (MDP) interactivo con bucles REPL. Incluye entornos sandboxed para `IC-Bash`, `IC-Python`, `IC-SQL`, `IC-CTF` e `IC-SWE`. En cada paso temporal, el agente emite acciones y recibe retroalimentación del compilador/intérprete (STDOUT, STDERR, códigos de retorno y excepciones) para guiar su siguiente decisión.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Modelado formal de agentes SWE como políticas en entornos Gym/MDP.
  - Mitigación de alucinación basada en observaciones intermedias de salida estándar.
  - Penalizaciones por costo de tokens y límite de turnos en bucles interactivos.
- **Frecuencia / Vigencia:** Activo

### [SRC-048] RepoCoder & RepoEval: Repository-Level Code Completion Benchmark
- **Categoría:** Benchmark
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Microsoft Research)
- **URL / Endpoint:** `https://github.com/microsoft/CodeT/tree/main/RepoCoder` (Paper: `https://arxiv.org/abs/2303.12570`)
- **Descripción & Relevancia SWE:** Benchmark y metodología fundacional desarrollada por Microsoft Research para evaluar la generación y autocompletado de código a nivel de repositorio completo. Evalúa tres niveles críticos: Line Completion, API Invocation Completion y Function Body Completion, introduciendo el enfoque de RAG iterativo cross-file basado en dependencias e interfaces distribuidas a lo largo del codebase.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Algoritmos iterativos de recuperación y generación orientados a código multi-archivo.
  - Métricas de alineación estructural: Exact Match (EM), Edit Similarity (ES) y pass@k condicionado.
  - Indexación semántica y análisis sintáctico (AST / ctags) para minimizar la ventana de contexto.
- **Frecuencia / Vigencia:** Archivo / Referencia Base

### [SRC-049] OpenAI HumanEval: Foundational Code Generation Benchmark
- **Categoría:** Benchmark
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (OpenAI)
- **URL / Endpoint:** `https://github.com/openai/human-eval` (Paper: `https://arxiv.org/abs/2107.03374`)
- **Descripción & Relevancia SWE:** Benchmark seminal de 164 problemas algorítmicos en Python que definió el estándar de evaluación funcional para modelos generadores de código y popularizó la métrica no sesgada `pass@k`. Aunque superado por frameworks multi-archivo, sirve como línea base canónica obligatoria para contrastar la capacidad de razonamiento procedural básico antes de abordar tareas a nivel de repositorio.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Formulación matemática del estimador no sesgado de pass@k frente a pass@1 estocástico.
  - Riesgo de contaminación / fuga de datos (data contamination) en el entrenamiento de modelos.
  - Transición arquitectónica desde síntesis de funciones aisladas hacia tareas complejas de repositorio.
- **Frecuencia / Vigencia:** Archivo / Referencia Base

---

## DOMINIO 5: COMUNIDADES, FOROS Y DISCUSIONES ESPECIALIZADAS

### [SRC-050] OpenAI Developer Community Forum (Function Calling & Agents Category)
- **Categoría:** Foro
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (OpenAI)
- **URL / Endpoint:** `https://community.openai.com/` (Categoría API: `https://community.openai.com/c/api/7` | Function Calling: `https://community.openai.com/tag/function-calling/199`)
- **Descripción & Relevancia SWE:** Foro oficial de la comunidad de ingeniería de OpenAI. Aporta lecciones empíricas decisivas sobre incidentes en producción: mitigación de bucles infinitos cuando `tool_choice: "required"` induce auto-llamadas repetitivas ante fallos de linter/compilador; algoritmos de reensamblado determinista de chunks de streaming en invocaciones de herramientas paralelas; y desacoplamiento de ejecuciones pesadas en consola de los timeouts de la conexión HTTP del LLM.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Transición dinámica de `tool_choice` tras fallos repetidos para evitar bloqueos del agente.
  - Parsing resiliente de chunks de streaming en invocaciones multi-tool en paralelo.
  - Protocolos de desacoplamiento de terminal pesada mediante polling asíncrono de estado.
- **Frecuencia / Vigencia:** Activo / Diario

### [SRC-051] Anthropic Engineering Research & Claude Developer Community
- **Categoría:** Foro
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Anthropic)
- **URL / Endpoint:** `https://www.anthropic.com/engineering` (Cookbook: `https://github.com/anthropics/anthropic-cookbook`)
- **Descripción & Relevancia SWE:** Publicaciones técnicas de investigación aplicada y debates oficiales de arquitectura de Anthropic. Aporta el principio de complejidad mínima viable (demostrando empíricamente la superioridad de Workflows deterministas frente a agentes de bucle libre en tareas SWE críticas), y las directrices de defensa en profundidad en dos capas (Input Layer y Output Layer) para blindar la ejecución de comandos shell contra inyecciones de prompt indirectas ocultas en issues o repositorios.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Criterios cuantitativos de selección: cuándo pasar de Workflows rígidos a Agentes autónomos dinámicos.
  - Guardrails de doble verificación para comandos shell interactivos (`auto mode`).
  - Optimización de esquemas de herramientas para minimizar el consumo de tokens de entrada.
- **Frecuencia / Vigencia:** Activo / Mensual

### [SRC-052] Microsoft Developer Blogs (Agent Framework) & AutoGen / Semantic Kernel Discussions
- **Categoría:** Foro
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Microsoft Research & Engineering)
- **URL / Endpoint:** `https://devblogs.microsoft.com/agent-framework/` (Discusiones AutoGen: `https://github.com/microsoft/autogen/discussions` | Semantic Kernel: `https://github.com/microsoft/semantic-kernel/discussions`)
- **Descripción & Relevancia SWE:** Espacios oficiales de ingeniería y discusión técnica de Microsoft que articulan la evolución unificada de AutoGen y Semantic Kernel. Aporta patrones de aislamiento de herramientas corporativas sobre MCP, control presupuestario de tokens en pipelines de CI/CD, y patrones de orquestación conversacional con grafos de transición deterministas que neutralizan bucles infinitos de debate estéril entre agentes con roles especializados.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Implementación de máquinas de estado finito (FSM) y grafos de transición deterministas.
  - Patrón de Agent Harness para empaquetado seguro y ejecución resiliente de herramientas.
  - Partición y gobierno de memoria híbrida persistente (memoria de trabajo vs semántica).
- **Frecuencia / Vigencia:** Activo / Diario

### [SRC-053] LangChain Community Forum & Architecture Blog (LangGraph Runtime & State Persistence)
- **Categoría:** Foro
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (LangChain Inc.)
- **URL / Endpoint:** `https://www.langchain.com/blog` (Checkpointers: `https://langchain-ai.github.io/langgraph/concepts/persistence/` | Time-Travel: `https://langchain-ai.github.io/langgraph/concepts/time-travel/`)
- **Descripción & Relevancia SWE:** Blog oficial de arquitectura y discusiones de runtime de LangGraph. Define el estándar para persistencia duradera paso a paso (PostgresSaver, SQLiteSaver), Time Travel Debugging (capacidad de retroceder a un estado previo a una edición destructiva de código, mutar el estado y reanudar la ejecución sin reiniciar la sesión), y optimización con canales delta para erradicar el crecimiento $O(N^2)$ en el guardado de historial de contexto.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Patrón de interrupción determinista (`interrupt`) para compuertas de aprobación humana.
  - Replay y diagnóstico post-mortem de bucles de auto-corrección mediante snapshots del checkpointer.
  - Observabilidad estructurada y trazabilidad distribuida de nodos agénticos.
- **Frecuencia / Vigencia:** Activo / Semanal

### [SRC-054] OpenAI Cookbook & Reference Implementation Discussions
- **Categoría:** Foro
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (OpenAI)
- **URL / Endpoint:** `https://developers.openai.com/cookbook` (Repo: `https://github.com/openai/openai-cookbook`)
- **Descripción & Relevancia SWE:** Plataforma oficial y repositorio de patrones de diseño de OpenAI. Provee especificaciones canónicas de Structured Outputs (`response_format: json_schema`) para garantizar conformidad sintáctica estricta en planes de edición de código y diffs unificados (`udiff`), técnicas de compresión y poda selectiva de trazas de tests masivas, y políticas de backoff exponencial con jitter para bucles de auto-reparación.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Patrón de Structured Outputs para emisión de diffs atómicos unificados sin desviaciones sintácticas.
  - Técnicas de compresión y poda selectiva de salidas estándar extensas.
  - Protocolos de mitigación de alucinación de parámetros en esquemas de herramientas con jerarquías anidadas.
- **Frecuencia / Vigencia:** Activo / Diario

### [SRC-055] AI Engineer Summit & World's Fair — SWE Agents & Code Track
- **Categoría:** Foro
- **Nivel de Autoridad:** Tier 2: Comunidad Especializada/Mantenedores (ai.engineer)
- **URL / Endpoint:** `https://www.ai.engineer/` (Repositorio de Charlas Técnicas: `https://www.youtube.com/@aiDotEngineer`)
- **Descripción & Relevancia SWE:** Epicentro de conferencias técnicas especializadas en la ingeniería de agentes autónomos y herramientas de desarrollo asistidas por LLMs (conferencias *AI Engineer World's Fair* y *Code Summit*). Presenta charlas de líderes de Cursor (Eric Zakariasson: *"Building Your Own Software Factory"*), Anthropic, Cognition y Aider sobre el costo y latencia de arquitecturas anidadas vs agentes unitarios, indexación semántica en tiempo real y trade-offs entre interfaz interactiva (HITL) y agentes en la nube (*background SWE*).
- **Temas Clave a Profundizar (para Oleada 2):**
  - Arquitectura de orquestación de agentes anidados en Cursor (*Software Factory pattern*).
  - Métricas de evaluación offline vs online para agentes de código: transición de snippets a repositorios completos.
  - Mecanismos de bajo retardo para diffing y visualización interactiva de ediciones propuestas en el editor.
- **Frecuencia / Vigencia:** Activo

### [SRC-056] Hacker News — Debates Técnicos: Bucles de Agentes, Aider y Límites de Autonomía
- **Categoría:** Foro
- **Nivel de Autoridad:** Tier 2: Comunidad Especializada/Mantenedores (Y Combinator Hacker News)
- **URL / Endpoint:** `https://news.ycombinator.com/item?id=43952239` (Hilo 1: LLM agent loops) | `https://news.ycombinator.com/item?id=35947073` (Hilo 2: Aider AI pair programming)
- **Descripción & Relevancia SWE:** Hilos de discusión técnica de alto impacto entre creadores y mantenedores de herramientas agénticas (Paul Gauthier de Aider, desarrolladores de Cline, Claude Code, OpenHands). Documenta que la mayor parte del rendimiento proviene del bucle de ejecución de herramientas (*LLM tool-call feedback loop*) acoplado al runtime más que de frameworks complejos, y analiza el problema crítico del agotamiento de contexto y degradación del seguimiento de instrucciones (*instruction drift*) cuando el historial supera los 25k-30k tokens.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Transición de bucles exploratorios con LLM a llamadas a funciones deterministas fijas tras identificar patrones recurrentes.
  - Mitigación de la degradación de atención en ventanas de contexto extensas y técnicas de compactación de historial.
  - Trade-offs económicos y de latencia: costo de agentes autónomos iterativos ($0.70-$2.00 por tarea) vs agentes interactivos ($0.05-$0.15).
- **Frecuencia / Vigencia:** Activo

### [SRC-057] Hacker News — Evaluación Crítica de SWE-bench Verified y Fiabilidad Agéntica
- **Categoría:** Foro
- **Nivel de Autoridad:** Tier 2: Comunidad Especializada/Mantenedores (Y Combinator Hacker News)
- **URL / Endpoint:** `https://news.ycombinator.com/item?id=41237204`
- **Descripción & Relevancia SWE:** Debate técnico exhaustivo sobre limitaciones, sesgos y saturación de entornos estandarizados de evaluación. Aporta lecciones sobre por qué una alta tasa de éxito en benchmarks públicos no se traduce directamente en adopción confiable en producción: problemas de contaminación de datos (*data leakage* de PRs de GitHub en datasets de preentrenamiento), tests frágiles o subespecificados que penalizan soluciones válidas y la divergencia entre resolver tickets aislados vs mantener arquitecturas complejas.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Vulnerabilidades y trampas metodológicas en la evaluación de agentes de software (soluciones memorizadas vs razonamiento generalizado).
  - El papel del *scaffolding* o harness del agente (herramientas de inspección, linters, sandboxes) como factor diferenciador.
  - Diseño de harnesses de verificación internos deterministas para mitigar regresiones de código.
- **Frecuencia / Vigencia:** Archivo / Referencia Continua

### [SRC-058] r/MachineLearning & r/LocalLLaMA — Agent-Computer Interface (ACI) y Modelos Locales SWE
- **Categoría:** Foro
- **Nivel de Autoridad:** Tier 2: Comunidad Especializada/Mantenedores (Reddit)
- **URL / Endpoint:** `https://www.reddit.com/r/MachineLearning/comments/1btj7l0/` (SWE-agent ACI) | `https://www.reddit.com/r/LocalLLaMA/comments/1gq3u3o/` (Aider Composer & Modelos Locales)
- **Descripción & Relevancia SWE:** Comunidad pionera en el diseño de interfaces intermedias modelo-entorno y en el despliegue de modelos de pesos abiertos (Qwen2.5-Coder, DeepSeek-Coder, Llama) para tareas de ingeniería agéntica local. Aporta análisis empíricos sobre por qué comandos de shell estructurados y adaptados para LLMs reducen las alucinaciones de sintaxis y el desbordamiento de contexto, así como la resolución práctica del formato de parches (*diff formatting*) en modelos cuantizados.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Especificación formal y diseño de herramientas ACI (comandos deterministas acotados vs shells no estructurados).
  - Tasa de error de generación de diffs (Unified Diff vs Search/Replace vs Whole File) en modelos locales cuantizados.
  - Mapas de dependencias y AST basados en Tree-sitter para proveer contexto global sin saturar VRAM ni tokens.
- **Frecuencia / Vigencia:** Activo

### [SRC-059] Latent Space (Swyx & Alessio) — Ensayos Técnicos y Podcasts de Arquitectura Agéntica
- **Categoría:** Foro
- **Nivel de Autoridad:** Tier 2: Comunidad Especializada/Mantenedores (Latent Space)
- **URL / Endpoint:** `https://www.latent.space/p/2024-agents` (2024 in Agents con Graham Neubig / OpenHands) | `https://www.latent.space/p/cursor-so-the-ai-first-code-editor-with-aman-sanger-of-anysphere` (Cursor Architecture)
- **Descripción & Relevancia SWE:** Publicación y podcast técnico de referencia en la industria de ingeniería de IA que combina ensayos en profundidad, transcripciones y análisis de arquitectura. Detalla los "8 problemas fundamentales en la construcción de agentes" (análisis de Graham Neubig de OpenHands), contrastando búsqueda lineal frente a búsqueda en árbol (*Tree Search*) con backtracking ante fallos de tests, y desglosando la anatomía interna de los editores agénticos modernos (sincronización de estado, indexación vectorial local, minimización de latencia).
- **Temas Clave a Profundizar (para Oleada 2):**
  - Patrones de recuperación ante fallos en agentes de código: implementación de backtracking y búsqueda en árbol cuando un parche no supera los tests.
  - Puntos de control humano (*human checkpoints*) para la propiedad y responsabilidad de Pull Requests.
  - Arquitectura híbrida cliente-servidor para indexación de repositorios.
- **Frecuencia / Vigencia:** Activo

---

## DOMINIO 6: IMPLEMENTACIONES DE REFERENCIA EN PRODUCCIÓN

### [SRC-060] OpenHands (anteriormente OpenDevin)
- **Categoría:** Arquitectura
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (All-Hands AI)
- **URL / Endpoint:** `https://github.com/All-Hands-AI/OpenHands` (Docs: `https://docs.all-hands.dev/`)
- **Descripción & Relevancia SWE:** Plataforma de referencia de código abierto para agentes autónomos de ingeniería de software. Aporta al estándar una arquitectura basada en bucle de percepción-acción sobre flujos de eventos deterministas (`event-stream abstraction`), aislamiento seguro mediante contenedores Docker (`docker.all-hands.dev/all-hands-ai/runtime`), y el patrón de agente unificado **CodeActAgent** (que consolida el espacio de acción del LLM en ejecuciones de código Python/Bash interactivo con Jupyter en lugar de herramientas fragmentadas).
- **Temas Clave a Profundizar (para Oleada 2):**
  - Arquitectura del runtime de sandboxing en Docker: aislamiento del host, montaje de workspaces y ciclo de vida de contenedores.
  - Implementación del patrón CodeActAgent: unificación de la interacción con el SO mediante sesión IPython/Bash interactiva.
  - Abstracción de flujo de eventos (Action/Observation event stream) y su integración en flujos de CI/CD para resolución autónoma de issues.
- **Frecuencia / Vigencia:** Activo

### [SRC-061] Aider (Paul Gauthier)
- **Categoría:** Arquitectura
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Paul Gauthier)
- **URL / Endpoint:** `https://github.com/Aider-AI/aider` (Docs: `https://aider.chat/`)
- **Descripción & Relevancia SWE:** Estándar de facto en pair-programming autónomo por línea de comandos (CLI) con enfoque Git-native continuo. Aporta al estándar la formalización del ciclo de Git-commit automático tras cada intervención exitosa con mensajes semánticos autogenerados, soporte para edición de código quirúrgica mediante múltiples formatos estructurados (`diff` en bloques SEARCH/REPLACE, `udiff` unified diff y `whole` rewrite), y la construcción dinámica del **Repo Map** basado en árboles sintácticos (Tree-Sitter / ctags) para inyectar contexto estructural optimizando la ventana de contexto. Incluye mecanismos de rollback inmediato (`/undo`).
- **Temas Clave a Profundizar (para Oleada 2):**
  - Formatos de edición de código (SEARCH/REPLACE vs `udiff` vs `whole`): trade-offs en tasa de error sintáctico, consumo de tokens y tolerancia de modelos.
  - Algoritmo del Repo Map: generación de grafos de llamadas/símbolos con Tree-Sitter y PageRank para compresión contextual de repositorios.
  - Gestión atómica del control de versiones en agentes: branching temporal, commits incrementales y mecanismos de rollback/reversión rápida.
- **Frecuencia / Vigencia:** Activo

### [SRC-062] Sweep AI
- **Categoría:** Arquitectura
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Sweep AI Inc.)
- **URL / Endpoint:** `https://github.com/sweepai/sweep` (Docs: `https://docs.sweep.dev/`)
- **Descripción & Relevancia SWE:** Implementación pionera de automatización completa del ciclo de vida GitHub Issue a Pull Request sin intervención humana en la fase de codificación. Aporta al estándar un flujo desacoplado en dos fases: (1) Navegación y recuperación a escala de repositorio (reducción del árbol de código a un conjunto de trabajo relevante mediante búsqueda híbrida vectorial y léxica), y (2) Planificación y generación de parches multi-archivo. Introduce además la capacidad de gestionar revisiones continuas interactuando directamente a través de los hilos de comentarios del Pull Request en GitHub.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Desacoplamiento de las etapas de recuperación de contexto (búsqueda vectorial/léxica del working set) y síntesis de código.
  - Ciclo de vida y arquitectura del bot de GitHub: manejo de webhooks, autenticación como GitHub App y ejecución asíncrona serverless.
  - Estrategias de interacción conversacional en hilos de PR (conversión de comentarios de revisión en parches correctivos subsecuentes).
- **Frecuencia / Vigencia:** Activo

### [SRC-063] GPT Pilot / Pythagora
- **Categoría:** Arquitectura
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Pythagora-io)
- **URL / Endpoint:** `https://github.com/Pythagora-io/gpt-pilot` (Sitio: `https://pythagora.ai/`)
- **Descripción & Relevancia SWE:** Entorno de desarrollo interactivo multi-agente enfocado en la construcción incremental guiada por pruebas (TDD), ejecución de tareas paso a paso y depuración en bucle recursivo. Aporta al estándar una arquitectura de agentes con especialización de roles (Product Owner, Software Architect, DevOps, Tech Lead, Developer, Code Monkey, Reviewer, Debugger), verificación continua de la funcionalidad mediante ejecución de tests/comandos en cada micro-paso, checkpoints deterministas que permiten reanudar o retroceder el estado (`--step <n>`), y un protocolo interactivo *human-in-the-loop* para resolver ambigüedades.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Arquitectura multi-agente jerárquica y protocolos de traspaso de contexto entre roles de ingeniería.
  - Bucle recursivo de prueba y depuración localizada (debugging loop) con aislamiento de contexto de error.
  - Sistema de checkpoints por micro-pasos y restauración de estado de código/base de datos tras fallos.
- **Frecuencia / Vigencia:** Activo

### [SRC-064] Mentat AI
- **Categoría:** Arquitectura
- **Nivel de Autoridad:** Tier 2: Comunidad Especializada/Mantenedores (AbanteAI)
- **URL / Endpoint:** `https://github.com/AbanteAI/mentat`
- **Descripción & Relevancia SWE:** Implementación temprana de referencia de un asistente SWE autónomo operando directamente desde la terminal del sistema. Aportó al estándar patrones fundamentales de edición coordinada multi-archivo simultánea sin requerir copiar/pegar manual, gestión de contexto completo de proyectos sin interfaces gráficas complejas, y aplicación de parches en tiempo real con confirmación interactiva por el desarrollador.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Mecanismos de edición multi-archivo coordinada en una única transacción de agente en terminal.
  - Gestión y persistencia del contexto del repositorio en sesiones CLI interactivas de bajo overhead.
  - Factores de diseño: por qué los agentes puramente conversacionales de terminal evolucionaron hacia patrones basados en sandboxing estricto (Docker) o integración Git continua.
- **Frecuencia / Vigencia:** Archivo

### [SRC-065] Cline (anteriormente Claude Dev)
- **Categoría:** Arquitectura
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Cline Bot Team)
- **URL / Endpoint:** `https://github.com/cline/cline` (Sitio: `https://cline.bot/`)
- **Descripción & Relevancia SWE:** Implementación de referencia de agente autónomo integrado nativamente en el entorno de desarrollo (extensión de VS Code, JetBrains y CLI/Desktop). Aporta al estándar SWE: bucle autónomo Plan-and-Act con riguroso modelo de permisos Human-in-the-Loop (HITL) que requiere aprobación granular para lecturas/escrituras, terminal y tools; visor interactivo de diffs side-by-side en el editor antes de persistir cambios; captura de códigos de retorno y stderr en terminales integradas; y soporte pionero como cliente nativo de Model Context Protocol (MCP) con instantáneas de checkpoints del workspace.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Protocolo de seguridad y granularidad en el modelo de permisos HITL: auto-aprobación vs confirmación obligatoria.
  - Renderizado y sincronización del visor de diffs interactivo con el sistema de archivos del IDE.
  - Integración de clientes MCP en el ciclo de vida del agente SWE: orquestación dinámica vía STDIO/SSE.
- **Frecuencia / Vigencia:** Activo

### [SRC-066] Roo Code (anteriormente Roo-Cline)
- **Categoría:** Arquitectura
- **Nivel de Autoridad:** Tier 2: Comunidad Especializada/Mantenedores (Roo Code Core Team)
- **URL / Endpoint:** `https://github.com/Roo-Code/Roo-Code` (Sitio: `https://roomote.dev/`)
- **Descripción & Relevancia SWE:** Fork avanzado y especializado de Cline orientado a flujos de trabajo profesionales en VS Code con segmentación por roles y permisos contextuales. Aporta al estándar SWE la arquitectura de Modos Especializados (`Modes` como `Code`, `Architect`, `Ask`, `Debug`, `Test`), control de acceso basado en roles (RBAC) para limitar qué herramientas puede ejecutar el modelo según la fase en la que opera, y enrutamiento dinámico de modelos por modo.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Definición y gobernanza de modos personalizados (`.roomodes`) como contratos de capacidades para agentes SWE.
  - Estrategias de minimización de contexto y optimización de ventana mediante cambio dinámico de modo (*mode-switching*).
  - Arquitectura de permisos asimétricos: restricción de herramientas shell y filesystem por perfil de tarea.
- **Frecuencia / Vigencia:** Archivo (Referente arquitectónico de modos en IDE; continuado por el fork comunitario ZooCode).

### [SRC-067] MetaGPT (Multi-Agent SOP Framework)
- **Categoría:** Arquitectura
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (DeepWisdom / ICLR 2024)
- **URL / Endpoint:** `https://github.com/geekan/MetaGPT` (Docs: `https://docs.deepwisdom.ai/` | Paper: `https://arxiv.org/abs/2308.00352`)
- **Descripción & Relevancia SWE:** Framework de referencia en orquestación multi-agente que formaliza el desarrollo de software bajo el axioma fundamental **"Code = SOP(Team)"**. Codifica las mejores prácticas de la ingeniería de software en Procedimientos Operativos Estándar (SOPs) deterministas a través de roles especializados (Product Manager, Architect, Project Manager, Engineer, QA Engineer). Utiliza un pool de mensajes asíncrono basado en publicación-suscripción con esquemas estructurados de Pydantic y artefactos formales (Mermaid, OpenAPI).
- **Temas Clave a Profundizar (para Oleada 2):**
  - Representación de artefactos de ingeniería mediante esquemas estructurados para comunicación inter-agente de alta fidelidad.
  - Implementación del Message Pool asíncrono y filtrado de eventos por roles para mitigar el ruido contextual.
  - Pipeline de autoreparación guiado por QA: interacción cíclica entre QA Engineer y Engineer mediante ejecución de pruebas y análisis de trazas de fallo.
- **Frecuencia / Vigencia:** Activo

### [SRC-068] ChatDev (Communicative Agent Framework)
- **Categoría:** Arquitectura
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (OpenBMB / ACL 2024)
- **URL / Endpoint:** `https://github.com/OpenBMB/ChatDev` (Sitio: `https://chatdev.openbmb.net/` | Paper: `https://arxiv.org/abs/2307.07924`)
- **Descripción & Relevancia SWE:** Implementación pionera de un entorno virtual de desarrollo de software estructurado según el modelo en cascada (*waterfall model*). Aporta el paradigma Chat-Chain (`Designing` -> `Coding` -> `Testing` -> `Documenting`) y el mecanismo fundamental de **Desalucinación Comunicativa (*Communicative Dehallucination*)**, donde agentes en diálogo multi-turno (Instructor <-> Asistente o Programador <-> Revisor) desafían y validan recíprocamente el código generado, identificando omisiones sintácticas y discrepancias lógicas antes de la ejecución.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Algoritmo de "Communicative Dehallucination": formalización matemática y empírica de la reducción de errores en código mediante debates multi-turno.
  - Estructuración de sub-chats y protocolos de traspaso de artefactos entre fases del modelo en cascada.
  - Mecanismos de revisión estática de código y pruebas dinámicas entre agentes Tester y Programmer en el bucle de refinamiento.
- **Frecuencia / Vigencia:** Activo

### [SRC-069] Cursor / Composer Architecture (Shadow Workspaces & Speculative Edits)
- **Categoría:** Arquitectura
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (Anysphere / Cursor)
- **URL / Endpoint:** `https://cursor.com/blog/shadow-workspace` (Docs: `https://docs.cursor.com/composer` | Fast Apply: `https://cursor.com/blog/instant-apply`)
- **Descripción & Relevancia SWE:** Arquitectura de referencia en producción para agentes de desarrollo integrados a nivel de núcleo en el IDE. Aporta innovaciones críticas de infraestructura y latencia:
  - *Shadow Workspace*: infraestructura de aislamiento en segundo plano donde los agentes ejecutan ediciones tentativas, compilan código y consultan diagnósticos de LSP/linters sin perturbar el espacio de trabajo activo del desarrollador.
  - *Fast Apply & Speculative Edits*: desacoplamiento del proceso de edición en un modelo de razonamiento general y un modelo ultra-rápido especializado que ejecuta reescrituras de archivo completo a ~1000 tokens/segundo mediante decodificación especulativa adaptada a código, eliminando fallos de parseo de parches unificados (`udiff`).
  - *Indexación Local Incremental con Árboles de Merkle*: pipeline de indexación vectorial del repositorio (`@codebase`) que utiliza árboles de Merkle para detectar cambios a nivel de archivo/bloque sintáctico sin escanear todo el proyecto.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Implementación de Shadow Workspaces: sandboxing ligero de procesos LSP y validación de tipos previa a la confirmación de cambios.
  - Decodificación especulativa determinista aplicada a parches de código: balance entre reescritura de archivo completo vs diffs unificados.
  - Algoritmo de indexación incremental con árboles de Merkle y particionado semántico AST para recuperación contextual a escala de repositorio.
- **Frecuencia / Vigencia:** Activo

### [SRC-070] GitHub Copilot Workspace Architecture & Specifications
- **Categoría:** Arquitectura
- **Nivel de Autoridad:** Tier 1: Oficial/Consorcio (GitHub / Microsoft)
- **URL / Endpoint:** `https://githubnext.com/projects/copilot-workspace` (Blog: `https://github.blog/news-insights/product-news/github-copilot-workspace/`)
- **Descripción & Relevancia SWE:** Especificación técnica pionera sobre el diseño de entornos agénticos centrados en especificaciones ("Spec-Centric Development") y planes de ejecución transparentes:
  - Divide el ciclo de desarrollo agéntico en fases formales e inspeccionables: (1) Especificación formal derivada del Issue, (2) Plan de Implementación paso a paso editable con inventario de archivos a modificar, y (3) Ejecución de cambios y generación de diffs.
  - Cada plan y lista de modificaciones es un artefacto de primer nivel que el ingeniero humano valida, refina o veta antes de que el agente altere el código.
  - Ejecución confinada en entornos efímeros (GitHub Codespaces) donde el agente compila, ejecuta pruebas y valida su propio trabajo de manera autónoma antes de emitir un Pull Request.
- **Temas Clave a Profundizar (para Oleada 2):**
  - Arquitectura de Planes Editables: Estructuración y Versionado de la Declaración de Intención y Plan de Pasos.
  - Contenedores Efímeros y Sandboxing de Entornos de Build para Prevención de Efectos Secundarios Destructivos.
  - Bucle de Feedback de Autovalidación (Auto-validation Loop: Build -> Test -> Refine) con Presupuestos Acotados de Iteración.
- **Frecuencia / Vigencia:** Activo

---

## 7. LEDGER DE ITERACIONES Y AUDITORÍA DE CONCURRENCIA

- **Lote 1 (BSP Batch 1):**
  - Agentes Despachados: 8 subagentes (`Frameworks Core Scout`, `Frameworks Frontier Scout`, `Protocol MCP Scout`, `Protocol Interop Scout`, `Benchmark SWE Scout`, `Benchmark CodeEval Scout`, `Reasoning ReAct Reflex Scout`, `Reasoning ACI Memory Scout`).
  - Concurrencia Pico: 8 agentes simultáneos ($N_1 = 8 \le 10$).
  - Fuentes Recolectadas: 41 registros brutos -> 35 fuentes consolidadas post-deduplicación.
  - Join Point 1: Limpieza total de procesos (`manage_subagents(Action='kill_all')`). Agentes activos: 0.
- **Lote 2 (BSP Batch 2):**
  - Agentes Despachados: 6 subagentes (`Prod OpenHands Aider Scout`, `Prod Cline MetaGPT Scout`, `Forums Tier1 Scout`, `Forums Community Scout`, `Papers SOTA SWE Scout`, `Governance Observability Scout`).
  - Concurrencia Pico: 6 agentes simultáneos ($N_2 = 6 \le 10$).
  - Fuentes Recolectadas: 35 registros brutos -> 35 fuentes consolidadas post-deduplicación.
  - Join Point 2: Limpieza total de procesos (`manage_subagents(Action='kill_all')`). Agentes activos: 0.
- **Lote 3 (Contingencia):** No requerido. El predicado de éxito ($\ge 50$ fuentes) fue superado con creces alcanzando 70 fuentes verificadas.
- **Infracciones de Concurrencia:** 0 (Cero infracciones; margen de seguridad estricto respetado en todo momento).
