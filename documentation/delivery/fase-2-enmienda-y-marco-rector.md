# Fase 2: Enmienda Formal y Marco Rector de Gobernanza

**Rol:** Governed Project-Planning Orchestrator (`@agents/cs-project-planner.md`)  
**Proyecto:** `agentic-config-hub`  
**Documento:** Manifiesto de Enmienda y Definición del Marco Rector  
**Estado:** Formalizado y En Vigor  
**Fecha:** 18 de Septiembre de 2026  

---

## 1. Declaración Formal de la Enmienda

En estricto apego a las instrucciones de la dirección del proyecto:

1. **Punto de Suspensión Formal:**  
   La Fase 2 fue puesta en suspensión para pausar la investigación activa y redefinir el paradigma de trabajo, los entregables resultantes y el protocolo de iteración.
2. **Preservación Íntegra de la Línea Base:**  
   Toda la investigación acumulada previa a la suspensión (Oleadas 1, 2 y 3) permanece preservada, congelada e intacta en [`documentation/delivery/fase-2-investigacion-sintesis-orquestacion-paralela.md`](file:///c:/Users/Chris/Documents/%21_IA_Proyects/Git/agentic-config-hub/documentation/delivery/fase-2-investigacion-sintesis-orquestacion-paralela.md).
3. **Naturaleza del Trabajo durante la Suspensión:**  
   Todo el desarrollo técnico producido durante el periodo de pausa constituye **exclusivamente el Marco Rector y Protocolo de Gobernanza** para las futuras iteraciones de ejecución cuando se retome la Fase 2 en una nueva sesión.
4. **Anulación de Cierre Prematuro:**  
   Se anula cualquier declaración previa que sugiera el cierre o conclusión de la Fase 2. La Fase 2 **continúa abierta y pausada** hasta que se ejecuten las iteraciones bajo el nuevo protocolo en la nueva sesión y el usuario emita la orden formal de cierre.

---

## 2. El Nuevo Paradigma de Entregables (3 Archivos Desacoplados)

Se descontinúa formalmente el enfoque de un archivo acumulativo único. El hub adopta una estructura de tres entregables especializados que serán alimentados en cada iteración de la Fase 2:

```
documentation/delivery/
├── fase-2-orquestacion-logica-central.md       # 1. Plano de Control Universal, DAG y Runtime Agnóstico
├── fase-2-especificaciones-claude.md          # 2. Especificaciones Carril A (Anthropic Claude & Claude Code CLI)
└── fase-2-especificaciones-gemini.md          # 3. Especificaciones Carril B (Google Gemini & Antigravity)
```

### Alcance de Cada Entregable:
* **Entregable 1 (`fase-2-orquestacion-logica-central.md`):**  
  Plano de control determinista "Algorithm over AI". Modelo Bulk Synchronous Parallel (BSP), motor de estados en SQLite WAL (stdlib-only), protocolo de Staging en Dos Fases para *Isolated Substep Retry*, compilador de agentes (`AgentCatalogCompiler`), adaptadores de harness (`HarnessAdapter`), circuit breakers con saneamiento defensivo en Windows NTFS (`DefensiveCircuitBreaker`) y compuertas de parada algorítmicas.
* **Entregable 2 (`fase-2-especificaciones-claude.md`):**  
  Especificaciones técnicas del ecosistema Anthropic: Extended Thinking con `tool_choice: "auto"` y `temperature: 1.0` (evitando error HTTP 400), ejecución desatendida en worktrees mediante copia recursiva portable (`shutil.copytree`), prompts con Dual-Anchoring (`<tool_calling_mandate>` y `<pre_flight_checklist>`) y remediación diferencial in-place.
* **Entregable 3 (`fase-2-especificaciones-gemini.md`):**  
  Especificaciones técnicas del ecosistema Google: ciclo de vida criptográfico de `thought_signature` en `parts[0]`, enum `thinking_level` en Gemini 3.x, compilación dinámica vía `define_subagent`, aislamiento en `Workspace: "branch"` para erradicar bloqueos NTFS `[WinError 32]`, y remediación con re-búsqueda dirigida vía `search_web`/`read_url_content`.

---

## 3. Protocolo Rector de Iteración: Bucle Multi-Agente de 3 Capas

Toda iteración que se ejecute a partir del momento en que se retome la Fase 2 deberá seguir estrictamente el siguiente bucle:

```
┌────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                        BUCLE RECTOR DE 3 CAPAS (PROTOCOLO OPERATIVO)                                   │
├────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ CAPA 1: INVESTIGACIÓN ESPECIALIZADA Y PRODUCCIÓN                                                       │
│ - Líder de Lógica Central: Investiga plano de control, DAGs y alineación agnóstica.                   │
│ - Carril A (Especialista Claude): Pruebas empíricas y parámetros de Anthropic.                         │
│ - Carril B (Especialista Gemini): Pruebas empíricas y parámetros de Google / Antigravity.               │
│ - Salida: Artefactos borrador depositados en `staged_artifacts`.                                       │
├────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ CAPA 2: AUDITORÍA Y VERIFICACIÓN ADVERSARIAL (ADVERSARIAL GATE)                                        │
│ - Verifica límites de API, compatibilidad Windows NTFS y biblioteca estándar Python 3.8+ stdlib.      │
│ - Comprueba el cumplimiento estricto de contratos H1-H5 y las 6 Exit Conditions en H2.                │
│ - Dictamen:                                                                                            │
│   * Si detecta defectos/huecos: Emite sobre canónico `H4_DEFECT_REPORT` y activa Remediación.          │
│   * Si aprueba (Score >= 90 y 0 defectos críticos): Emite `H4_Audit_Verdict: PASS`.                    │
├────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ CAPA 3: CONSOLIDACIÓN Y ENTREGA ATÓMICA                                                                │
│ - Si PASS: Ejecuta commit transaccional ACID en SQLite WAL (`committed_contracts`).                    │
│ - Actualiza de forma atómica y sincronizada los 3 archivos formales en `documentation/delivery/`.      │
└────────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 4. Protocolo del Bucle Cerrado de Retroalimentación de Auditoría

Ante el escenario donde el Auditor en la Capa 2 detecta defectos, vacíos o datos insuficientes:

1. **Sobre Canónico de Defectos (`H4_DEFECT_REPORT`):**  
   El auditor genera un informe JSON estructurado con severidad (`CRITICAL`, `MAJOR`, `MINOR`), categoría del defecto, descripción exacta de la deficiencia y directivas de remediación con `search_queries` recomendadas y evidencia esperada.
2. **Remediación Diferencial en Capa 1:**  
   El despachador no destruye el contexto. Inyecta el borrador previo más el reporte `H4_DEFECT_REPORT` con instrucciones de aplicar parches quirúrgicos y ejecutar búsquedas dirigidas en la web o documentación oficial para enriquecer los datos faltantes.
3. **Las 4 Salvaguardas Anti-Bucle Infinito (*Guardrails*):**
   * `max_retries = 2`: Máximo 3 intentos por paso (1 inicial + 2 remediaciones).
   * `OscillationDetector`: Monitorea hashes SHA-256 de las cargas útiles ($H_k == H_{k-2}$) para cortar bucles de reversión $A \to B \to A$.
   * `no_progress`: Detecta estancamiento cognitivo si el puntaje no mejora tras 2 intentos consecutivos ($\Delta \text{score} \le 0$).
   * `escalation_trigger`: Si se viola cualquiera de las anteriores, se congela el superpaso, se registra en `audit_feedback_log` y se escala a la compuerta humana (`requires_approval: true`).

---

## 5. Estado de la Enmienda y Preparación para el Handoff

* **Estado del Repositorio:** Limpio, sincronizado y validado.
* **Archivos Afectados:**
  * `fase-1-analisis-discovery-orquestacion-paralela.md`: Preservado (Fase 1 completada).
  * `fase-2-investigacion-sintesis-orquestacion-paralela.md`: Preservado (Base de investigación previa a la pausa).
  * `fase-2-orquestacion-logica-central.md`: Marco Rector y Protocolo Operativo.
  * `fase-2-especificaciones-claude.md`: Marco Rector de Carril A.
  * `fase-2-especificaciones-gemini.md`: Marco Rector de Carril B.
  * `fase-2-enmienda-y-marco-rector.md`: Documento oficial de la enmienda (este documento).
* **Conclusión de la Enmienda:** La enmienda queda plenamente formalizada en el repositorio. El proyecto está preparado para emitir el Contrato de Handoff para la Nueva Sesión.
