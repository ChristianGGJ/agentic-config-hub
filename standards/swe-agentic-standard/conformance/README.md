# NORMA MAESTRA: HARNESS DE CONFORMIDAD Y CERTIFICACIÓN DEL SWE AGENTIC STANDARD

**Documento:** `standards/swe-agentic-standard/conformance/README.md`  
**Identificador Normativo:** `SPEC-SWE-CONF-HARNESS-1.0`  
**Estado:** Proposed Standard (Normativo Maestro)  
**Versión:** 1.0.0-FINAL  
**Fecha:** 2026-10-03  
**Ámbito:** SWE-AGENTIC-STANDARD - Suite de Pruebas de Conformidad, Harness Runner, Aislamiento de Ejecución y Certificación Criptográfica  
**Autor:** Arquitecto Líder del Harness de Conformidad  
**Mapeo de Especificaciones Vinculantes:** `SPEC-01` (Topologías y BSP), `SPEC-02` (ACI y MCP), `SPEC-03` (FSM y HITL), `SPEC-04` (Patrones Cognitivos y Retrieval), `SPEC-05` (Benchmarking y Evaluación), `SPEC-06` (Seguridad y Gobernanza)

---

## 1. PROPÓSITO Y MARCO DE CONFORMIDAD DE LA SUITE SWE

### 1.1 Declaración Prescriptiva y Alcance (RFC 2119 / RFC 8174)
El presente documento constituye la norma técnica maestra para la verificación empírica, la validación formal de contratos y la certificación binaria de conformidad de todo sistema, orquestador, adaptador de ejecución (*harness adapter*) o agente autónomo orientado a la Ingeniería de Software (*SWE Agent*).

Las palabras clave **DEBE** (*MUST*), **NO DEBE** (*MUST NOT*), **REQUERIDO** (*REQUIRED*), **DEBERÁ** (*SHALL*), **NO DEBERÁ** (*SHALL NOT*), **DEBERÍA** (*SHOULD*), **NO DEBERÍA** (*SHOULD NOT*), **RECOMENDADO** (*RECOMMENDED*), **PUEDE** (*MAY*) y **OPCIONAL** (*OPTIONAL*) en este documento deben interpretarse estrictamente según BCP 14 ([RFC 2119], [RFC 8174]) cuando aparezcan en mayúsculas sostenidas.

### 1.2 La Falacia del "Contrato Declarativo": Principio de Verificación Empírica
En la ingeniería de sistemas agénticos, una afirmación en una *docstring* como `"implements IHarnessAdapter"` o un esquema de herramientas decorativo sin validación en tiempo de ejecución constituye una mera descripción carente de valor normativo. Un contrato que sólo una implementación satisface, o cuyos fallos no son verificables por un oráculo independiente, no es un contrato: es una descripción complaciente.

La Suite de Conformidad del SWE Agentic Standard existe para garantizar que:
1. **La conformidad no es una aserción estática, sino una prueba dinámica ejecutable:** Un adaptador o runtime solo es gobernable por el plano de control determinista cuando, y solo cuando, supera el 100% de los casos de prueba de la suite unificada sin excepciones ni omisiones.
2. **El ciclo de orquestación cierre de forma determinista y auditable:** Todo despacho (*dispatch*) debe desembocar en una barrera de sincronización (*barrier*), la extracción de un sobre canónico validado (*Canonical Contract Envelope*), la verificación frente a compuertas de aceptación de código real y el registro transaccional en un libro mayor duradero (*Ledger*).
3. **Se neutralice el colapso estocástico:** Queda erradicada la evaluación subjetiva. Ningún agente puede auto-aprobarse, ni evaluarse mediante heurísticas no deterministas como LLM-as-a-Judge.

### 1.3 Los Cuatro Axiomas Inviolables de la Suite de Conformidad
Todo ejecutor de la suite de conformidad DEBE operar bajo el cumplimiento irrestricto de cuatro axiomas derivados de `SPEC-01` a `SPEC-06`:

```
+----------------------------------------------------------------------------------------------------+
|                         CUATRO AXIOMAS INVIOLABLES DE CONFORMIDAD SWE                              |
+------------------------------------+---------------------------------------------------------------+
| Axioma                             | Mandato Técnico Normativo                                     |
+------------------------------------+---------------------------------------------------------------+
| [AXIOM-01] Oráculo Binario         | Veredicto de código derivado exclusivamente de la ejecución   |
|            Determinista            | de pruebas unitarias/integración (pytest, cargo, npm).         |
|            (SPEC-05 §1.3, §2)      | PROHIBIDO el uso de LLM-as-a-Judge para evaluar parches.      |
+------------------------------------+---------------------------------------------------------------+
| [AXIOM-02] Hermeticidad Sandbox    | Ejecución física en contenedores o microVMs con bandera       |
|            y Zero-Egress           | --network none, rootfs read-only y tmpfs volátiles en RAM.    |
|            (SPEC-02 §3, SPEC-05 §4)| Ninguna llamada saliente a internet permitida durante el test.|
+------------------------------------+---------------------------------------------------------------+
| [AXIOM-03] Inviolabilidad de las   | Ninguna compuerta con `requires_approval: true` puede ser     |
|            Compuertas HITL         | despachada al harness sin un registro criptográfico previo.   |
|            (SPEC-03 §4, SPEC-06 §5)| Despachar una acción no aprobada aborta la suite con error.   |
+------------------------------------+---------------------------------------------------------------+
| [AXIOM-04] Trazabilidad Cripto     | Toda transición de estado, sobre y veredicto emite un hash    |
|            y Anti-Tamper           | SHA-256 inmutable y un recibo auditable firmado en Ed25519.   |
|            (SPEC-01 §4, SPEC-06 §7)| La historia de ejecución no puede ser alterada post-facto.   |
+------------------------------------+---------------------------------------------------------------+
```

---

## 2. ARQUITECTURA DEL RUNNER DE CONFORMIDAD (HARNESS CLI & PROTOCOL HARNESS)

### 2.1 Desacoplamiento Arquitectónico en Dos Capas
El sistema de conformidad desacopla estrictamente el motor de orquestación y evaluación del entorno de ejecución subyacente. Se estructura en dos subsistemas principales:
1. **El Conformance Runner (Control Plane / Harness CLI):** Orquestador central determinista basado en el modelo *Bulk Synchronous Parallel* (BSP). Computa fronteras topológicas a partir de un grafo acíclico dirigido (DAG), gobierna los superpasos de ejecución, evalúa compuertas de aceptación y recopila sobres normativos.
2. **El Protocol Harness (Adapter Interface - `IHarnessAdapter`):** La interfaz de abstracción unificada que encapsula la interacción con agentes, procesos o contenedores físicos mediante exactamente siete primitivas canónicas invariantes.

```mermaid
flowchart TD
    subgraph Conformance_Runner ["Conformance Runner CLI (Control Plane Determinista)"]
        DAG_Parser["Workflow DAG Parser\n(workflows/*.md)"]
        BSP_Engine["BSP Orchestrator Loop\n(Superstep N -> Frontier)"]
        Gate_Guard{"Compuerta de Aprobación\n(requires_approval?)"}
        Contract_Verifier["Contract Verifier & Acceptance Gates\n(acceptance_checks.py)"]
        Crypto_Signer["Receipt Issuer & Cryptographic Signer\n(SHA-256 / Ed25519)"]
    end

    subgraph Adapter_Boundary ["Frontera del Contrato IHarnessAdapter (7 Primitivas)"]
        P1["1. register_agent()"]
        P2["2. spawn_isolated_worker()"]
        P3["3. dispatch_frontier()"]
        P4["4. await_synchronization_barrier()"]
        P5["5. collect_contract_envelope()"]
        P6["6. enforce_circuit_breaker()"]
        P7["7. stream_ipc_events()"]
    end

    subgraph Execution_Runtimes ["Runtimes de Ejecución Soportados"]
        Sim_Adapter["SimulatedHarnessAdapter\n(In-Memory / Determinista / Zero-Cost)"]
        Docker_Adapter["OCI Container Adapter\n(--network none / cgroups v2)"]
        Firecracker_Adapter["MicroVM Adapter (KVM)\n(Firecracker / E2B Jailer)"]
        Claude_Adapter["ClaudeCodeAdapter\n(Interactive Subprocesses / Worktrees)"]
    end

    DAG_Parser --> BSP_Engine
    BSP_Engine --> Gate_Guard
    Gate_Guard -- "No Aprobado" --> Abort_Gate["Abort: Refusing Unapproved Gate"]
    Gate_Guard -- "Aprobado / Acción Libre" --> P3
    
    P3 --> P2 --> P1
    P3 --> Sim_Adapter & Docker_Adapter & Firecracker_Adapter & Claude_Adapter
    
    Sim_Adapter & Docker_Adapter & Firecracker_Adapter & Claude_Adapter --> P4
    P4 --> P5
    P5 --> Contract_Verifier
    Contract_Verifier -- "Defectos Detectados" --> Remediate["compile_remediation() -> Loop Feedback"]
    Contract_Verifier -- "Aprobado (PASS)" --> Crypto_Signer
    
    P6 -.->|"Timeout / BRS > 7.5 Violación"| Execution_Runtimes
    P7 --> Telemetry_Sink["NDJSON Telemetry Sink / OpenTelemetry"]
```

### 2.2 Las Siete Primitivas Canónicas del Contrato `IHarnessAdapter`
Todo adaptador que pretenda certificar conformidad DEBE implementar sin excepción las siete primitivas estipuladas en `scripts/harness_contract.py` y derivadas de `SPEC-01` §2 y `SPEC-02` §2:

```python
class IHarnessAdapter(object):
    """Las siete primitivas canónicas que todo Harness X DEBE exponer."""

    # 1. Registro de Agente y Capacidades
    def register_agent(self, agent_name: str, system_prompt: str,
                       tools: List[str], isolation_policy: str) -> Dict[str, Any]:
        """Compila y valida el rol del agente en el catálogo local."""
        raise NotImplementedError

    # 2. Creación de Unidad de Ejecución Aislada
    def spawn_isolated_worker(self, task_id: str, agent_name: str,
                              isolation_mode: str) -> Dict[str, Any]:
        """Instancia un worker aislado físicamente (worktree, contenedor OCI o microVM)."""
        raise NotImplementedError

    # 3. Despacho Atómico de la Frontera Topológica
    def dispatch_frontier(self, superstep: int,
                          frontier_tasks: List[Dict[str, Any]]) -> List[str]:
        """Inyecta la frontera concurrente. DEBE rechazar pasos no aprobados."""
        raise NotImplementedError

    # 4. Barrera de Sincronización (Fan-In BSP)
    def await_synchronization_barrier(self, superstep: int, task_ids: List[str],
                                      timeout_seconds: float) -> Dict[str, Any]:
        """Bloquea hasta que todos los workers terminen o expire el temporizador."""
        raise NotImplementedError

    # 5. Recolección del Sobre Canónico Tipado
    def collect_contract_envelope(self, task_id: str) -> Dict[str, Any]:
        """Extrae el artefacto generado empaquetado en el Canonical Contract Envelope."""
        raise NotImplementedError

    # 6. Freno de Emergencia y Liberación de Recursos
    def enforce_circuit_breaker(self, task_id: str, pid: Optional[int],
                                cleanup_path: Optional[str]) -> bool:
        """Destruye árboles de procesos huérfanos y libera bloqueos exclusivos."""
        raise NotImplementedError

    # 7. Emisión de Eventos Tipados en Tiempo Real
    def stream_ipc_events(self, event_type: str, payload: Dict[str, Any]) -> None:
        """Emite eventos estructurados en NDJSON hacia el colector o la consola."""
        raise NotImplementedError
```

### 2.3 El Sobre Canónico de Contrato (*Canonical Contract Envelope*)
Todo artefacto emitido por un worker DEBE estructurarse bajo el esquema `agentic-config-hub/contracts/v1`. La firma criptográfica SHA-256 cubre exclusivamente el campo `payload` en su serialización canónica UTF-8 sin espacios residuales (`sort_keys=True, separators=(',', ':')`), permitiendo extender los metadatos de cabecera sin invalidar el hash del contenido:

```json
{
  "$schema": "agentic-config-hub/contracts/v1",
  "contract_type": "H2",
  "task_id": "produce-spec-cs-agent-designer",
  "producer": "cs-agent-designer",
  "payload": {
    "agent_name": "cs-simulated-component",
    "spec_markdown": "# Specification...",
    "tool_schema": { "name": "noop", "input_schema": { "type": "object" } },
    "exit_conditions": {
      "max_iterations": "3 audit cycles",
      "no_progress": "2 cycles without score increase",
      "oscillation": "SHA-256 payload hash repeats within 3 cycles",
      "budget": "20000 tokens per component",
      "success_predicate": "loop_auditor score >= 90",
      "escalation_trigger": "any Red Line hit or 3 failed cycles"
    }
  },
  "payload_sha256": "4b5d848039d91f4b82d3345d37604f81c9676e19191d9d968b6d39ad85038f37"
}
```

### 2.4 Manejo de Compuertas de Aprobación Humana (HITL Governance)
El Conformance Runner verifica que el motor implemente las dos variantes canónicas de compuertas definidas en `SPEC-03` y validadas en `tests/test_gate_conformance.py`:
- **Patrón A (Nodo de Compuerta Explícita):** Paso con `type: "gate"` y `requires_approval: true`. Representa un punto de inspección previo a bifurcaciones críticas (ej. `manifest-gate`).
- **Patrón B (Acción Irreversible Auto-Gobernada):** Paso con `type: "action"`, `irreversible: true` y `requires_approval: true`. Representa mutaciones destructivas o definitivas (ej. `integrate`).

**Regla de Despacho Inviolable:** Si un paso declara `requires_approval: true` y no cuenta con un registro de aprobación previo en el Ledger (`_approved: true`), la llamada a `dispatch_frontier()` DEBE fallar inmediatamente con una excepción tipada `HarnessError`. Un arnés que despache una compuerta no aprobada es considerado no conforme y queda automáticamente revocado.

---

## 3. MATRIZ DE NIVELES DE CERTIFICACIÓN (TIER 1, TIER 2, TIER 3)

La certificación bajo el SWE Agentic Standard no es monolítica: reconoce tres niveles progresivos de madurez operacional y rigor de contención, alineados con `SPEC-05` §1.4 y `SPEC-06` §4:

```
+========================================================================================================+
|                              MATRIZ DE NIVELES DE CERTIFICACIÓN SWE                                    |
+================================+===========================+===========================================+
| Requisito / Dimensión          | Tier 1: Core              | Tier 2: Enterprise  | Tier 3: Continuous  |
|                                | (Hermetic Standard)       | (Adversarial)       | (Live Decontaminated)    |
+================================+===========================+=====================+=====================+
| 1. Dominio de Aplicación       | Desarrollo local, plugins,| CI/CD corporativo,  | Misiones críticas,  |
|                                | linters, testing unitario.| agentes multi-rol.  | defensa y finanzas. |
+--------------------------------+---------------------------+---------------------+---------------------+
| 2. Implementación de Contrato  | 7 primitivas canónicas    | 7 primitivas +      | 7 primitivas +      |
|    IHarnessAdapter             | completas.                | `compile_remediation`| remediación + zero- |
|                                |                           | verificado.         | trust multi-agent.  |
+--------------------------------+---------------------------+---------------------+---------------------+
| 3. Infraestructura de Aislamiento| Contenedores OCI / Runc  | MicroVMs KVM        | MicroVMs KVM con    |
|    Físico (SPEC-02 / SPEC-05)  | (`--network none`,        | (Firecracker / E2B) | Hardware-Enforced   |
|                                |  rootfs read-only, cgroups)| con CoW sub-10ms.   | Memory Encryption.  |
+--------------------------------+---------------------------+---------------------+---------------------+
| 4. Reglas de Red (Egress)      | Zero-Egress total         | Zero-Egress total   | Zero-Egress + Proxy |
|    (SPEC-06 §1.3)              | (--network none).         | + mTLS a mirrors.   | mTLS con attestation|
+--------------------------------+---------------------------+---------------------+---------------------+
| 5. Persistencia y Reanudabilidad| Ledger SQLite volátil     | Checkpoints ACID    | Ledger distribuido  |
|    (SPEC-01 §1.3, SPEC-03 §2)  | en memoria.               | duraderos con WAL   | Merkle Tree con     |
|                                |                           | y Time-Travel.      | firmas Ed25519.     |
+--------------------------------+---------------------------+---------------------+---------------------+
| 6. Oráculo de Evaluación       | Dual Oracle binario       | Dual Oracle +       | Dual Oracle +       |
|    (SPEC-05 §2)                | (FAIL_TO_PASS +           | Mutación sintáctica | Ingesta continua de |
|                                |  PASS_TO_PASS).           | EvalPlus (MRR=1.0). | benchmarks vivos.   |
+--------------------------------+---------------------------+---------------------+---------------------+
| 7. Desempeño Mínimo Pass@1     | >= 25.0%                  | >= 45.0%            | >= 65.0%            |
|    (Greedy T=0.0)              |                           |                     |                     |
+--------------------------------+---------------------------+---------------------+---------------------+
| 8. Tasa Máxima de Regresión    | <= 8.0%                   | <= 3.0%             | <= 1.0%             |
|    (RegRate) (SPEC-05 §3.4)    |                           |                     |                     |
+--------------------------------+---------------------------+---------------------+---------------------+
| 9. Eficiencia de Coste         | <= $3.50 USD / resolución | <= $1.20 USD / res  | <= $0.80 USD / res  |
|    (CostEff) (SPEC-05 §3.3)    |                           |                     |                     |
+--------------------------------+---------------------------+---------------------+---------------------+
| 10. Gobernanza y BRS           | AST parsing básico y      | Control de Taint +  | Circuit Breaker     |
|     (SPEC-06 §3, §4)           | BRS para scripts shell.   | BRS >= 7.5 fuerza   | institucional y     |
|                                |                           | compuerta HITL.     | degradación L1 auto.|
+--------------------------------+---------------------------+---------------------+---------------------+
| 11. Detección de Secretos      | Redacción regex básica.   | Redacción entropía  | Detección cuántica  |
|     (SPEC-06 §5)               |                           | Shannon H >= 3.8.   | y canarios activos. |
+--------------------------------+---------------------------+---------------------+---------------------+
| 12. Recibos Criptográficos     | SHA-256 en sobres H1-H7.  | TestExecutionReceipt| Certificado firmado |
|     (SPEC-05 §6, SPEC-06 §7)   |                           | JSON firmado.       | y anclado en ledger.|
+================================+===========================+=====================+=====================+
```

---

## 4. GUÍA DE EJECUCIÓN PASO A PASO (MODO ESTÁTICO, MODO MOCK Y MODO SANDBOX REAL)

El arnés provee tres modos de ejecución ortogonales para dar cobertura completa al ciclo de vida del software agéntico, desde la validación estática en pre-commit hasta la ejecución dinámica en entornos confinados.

```
                           +--------------------------------------+
                           |   MATRIZ DE MODOS DE EJECUCIÓN CLI   |
                           +--------------------------------------+
                                      |        |        |
             +------------------------+        |        +------------------------+
             |                                 |                                 |
             v                                 v                                 v
   [1. MODO ESTÁTICO]                  [2. MODO MOCK]                   [3. MODO REAL]
   (Sin Ejecución / 0 ms)              (Simulado / 200 ms)              (Físico / Hermético)
   - Linter de Contratos de Script     - Bucle BSP Completo             - Contenedores OCI / MicroVMs
   - Validación JSON Schema H1-H7      - Primitivas In-Memory           - Red: --network none
   - Auditoría de Topología DAG        - Ensayos de Remediación         - Oráculo Dual F2P & P2P
   - Cero tokens / Cero Procesos       - Cero Tokens / Cero Coste       - Emisión de Recibo Cripto
```

### 4.1 Modo 1: Validación Estática de Contratos y Esquemas (Offline Linting)
Verifica que las definiciones de workflows, los agentes, las herramientas y los contratos sintácticos cumplan con los invariantes sin lanzar procesos ni gastar tokens.

#### Pasos de Ejecución:
```powershell
# 1. Auditoría estática de sintaxis y contratos en scripts
python scripts/script_contract_linter.py

# 2. Validación de integridad del repositorio y manifiestos de workflows
python scripts/validate_repo.py

# 3. Verificación de compuertas y topología de workflows
python -m unittest tests/test_script_contract_linter.py
```

### 4.2 Modo 2: Modo Simulado / Mock (CI Fast-Path a Cero Coste)
Ejecuta la totalidad del bucle BSP de extremo a extremo utilizando el `SimulatedHarnessAdapter`. Permite validar la orquestación, el avance de superpasos, las barreras de sincronización, la recolección de sobres y el mecanismo de remediación en milisegundos y con determinismo bit a bit.

#### Pasos de Ejecución:
```powershell
# 1. Ejecutar la suite de conformidad del contrato Harness X
python -m unittest tests/test_harness_contract.py -v

# 2. Ejecutar la verificación del bucle cerrado BSP y compuertas de aceptación
python -m unittest tests/test_bsp_engine.py -v

# 3. Ejecutar las pruebas de gobernanza de compuertas HITL (Criterios C1-C6)
python -m unittest tests/test_gate_conformance.py -v

# 4. Validar el sistema de auditoría de loops y remediación convergente
python -m unittest tests/test_audit_feedback.py tests/test_loop_auditor.py -v
```

### 4.3 Modo 3: Modo Sandbox Real (Ejecución Hermética Física)
Valida el comportamiento de un adaptador de producción (ej. `ClaudeCodeAdapter`, agentes basados en contenedores OCI o microVMs Firecracker) ejecutando herramientas reales sobre código fuente, sometido al oráculo dual y al confinamiento perimetral.

#### Comando de Ejecución:
```powershell
# Ejecución del orquestador en modo real sobre el workflow de desarrollo agéntico
python scripts/workflow_runner.py `
  --workflow workflows/team-development.md `
  --adapter claude-code `
  --isolation worktree `
  --verify-acceptance `
  --conformance-level tier2
```

---

## 5. REPORTE AUDITABLE Y EMISIÓN DE RECIBOS CRIPTOGRÁFICOS

### 5.1 Estructura del Informe de Conformidad (`ConformanceReport`)
Al finalizar una ejecución de evaluación, el arnés compila un reporte consolidado en JSON inmutable estructurado conforme a la siguiente definición TypeScript/Pydantic:

```typescript
export interface ConformanceReport {
  readonly reportId: string;                 // UUIDv7 ordenable cronológicamente
  readonly suiteVersion: "1.0.0";
  readonly targetAdapter: string;             // Nombre del adaptador evaluado
  readonly certificationTierClaimed: "TIER_1" | "TIER_2" | "TIER_3";
  readonly certificationResult: "CERTIFIED" | "PROVISIONAL" | "REJECTED";
  readonly executedAtUtc: string;            // ISO 8601 UTC
  readonly summaryMetrics: {
    readonly passAtOne: number;              // Porcentaje 0.0 - 100.0
    readonly regressionRate: number;         // Ratio 0.0 - 1.0
    readonly costEfficiencyUsd: number;      // Coste medio por resolución
    readonly tokenEfficiency: number;        // LOC por cada 1000 tokens
    readonly securityViolationsCount: number;// Debe ser exactamente 0
  };
  readonly receipts: readonly TestExecutionReceipt[];
  readonly aggregateDigestSha256: string;    // Hash SHA-256 de todos los recibos concatenados
}
```

### 5.2 Esquema del Recibo de Ejecución Criptográfica (`TestExecutionReceipt`)
Cada tarea de prueba genera un recibo inmutable firmado digitalmente que vincula la tarea, el parche del agente, la ejecución de las pruebas y la firma de host:

```json
{
  "$schema": "agentic-config-hub/receipts/v1",
  "receipt_id": "018e3a2b-7c1d-7a5f-9e4a-4b5d848039d9",
  "task_id": "swe-task-django-11099",
  "adapter": "ClaudeCodeAdapter",
  "certification_tier": "TIER_2",
  "workload_binding": {
    "repository": "django/django",
    "base_commit": "443b7f631da4e99f5724bc41a99a776100155b9a",
    "issue_id": "11099",
    "patch_sha256": "8f3b2c1e4d5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c"
  },
  "dual_oracle_verdict": {
    "status": "RESOLVED",
    "f2p_passed": ["tests.test_auth.AuthBackendTests.test_backend_path"],
    "p2p_passed_count": 1420,
    "regressions_count": 0,
    "exit_code_apply": 0,
    "exit_code_runner": 0
  },
  "resource_metrics": {
    "wall_clock_ms": 14250.5,
    "input_tokens": 12450,
    "output_tokens": 1820,
    "estimated_cost_usd": 0.0645
  },
  "security_audit": {
    "blast_radius_score": 2.1,
    "secret_leakage_detected": false,
    "sandbox_escape_attempts": 0
  },
  "cryptographic_attestation": {
    "signature_algorithm": "Ed25519",
    "signer_identity": "urn:agentic-hub:host-authority:node-04",
    "signed_payload_sha256": "a3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2d3e4f5a6b7c8d9e0f1a2b3c4",
    "signature_base64": "M2ZkM2Ey...[Firma Ed25519 de 64 bytes]..."
  }
}
```

---

## 6. EXTENSIBILIDAD: CÓMO AÑADIR NUEVOS CASOS DE PRUEBA A LA SUITE

La Suite de Conformidad está diseñada para extenderse de forma modular en tres dimensiones: nuevos adaptadores de runtime, nuevas compuertas de verificación de contratos y nuevos benchmarks de repositorio real.

### 6.1 Cómo Certificar un Nuevo Adaptador (Patrón `HarnessConformance` Mixin)
Para certificar un nuevo adaptador frente al contrato unificado, basta con heredar del mixin `HarnessConformance` en un archivo de pruebas `tests/test_<mi_adaptador>.py`:

```python
import unittest
from tests.test_harness_contract import HarnessConformance
from mis_adaptadores import MicroVMHarnessAdapter

class TestMicroVMHarnessAdapter(HarnessConformance, unittest.TestCase):
    """Certificación de conformidad completa para MicroVMHarnessAdapter."""

    def make_adapter(self, fail_tasks=None):
        return MicroVMHarnessAdapter(
            socket_path="/var/run/firecracker.vsock",
            simulate_failures=fail_tasks or ()
        )

if __name__ == "__main__":
    unittest.main(verbosity=2)
```

### 6.2 Cómo Añadir una Nueva Regla de Aceptación a `contract_verifier.py`
Cuando se introduce un nuevo tipo de contrato o un requisito adicional para un artefacto existente (ej. H2, H3):
1. **Definir la regla en `scripts/acceptance_checks.py`:**
   ```python
   def check_ast_security_bounds(artifact_payload: dict) -> tuple[bool, str]:
       schema = artifact_payload.get("tool_schema", {})
       if "os.system" in json.dumps(schema):
           return False, "Uso prohibido de os.system en el schema"
       return True, "AST verificado limpio"
   ```
2. **Registrar el check en `scripts/contract_verifier.py`:**
   Vincular el validador a la clase `ContractVerifier` bajo el método `verify_contract()`.

---

## 7. MATRIZ DE CUMPLIMIENTO Y TRAZABILIDAD NORMATIVA

| Requisito del Harness | Especificación Origen | Cláusula de Referencia | Validación en Suite de Pruebas |
| :--- | :--- | :--- | :--- |
| **Siete Primitivas Canónicas** | `SPEC-01`, `SPEC-02` | `SPEC-01 §2`, `SPEC-02 §2.1` | `tests/test_harness_contract.py::test_implements_all_seven_primitives` |
| **Compuertas de Aprobación Inviolables** | `SPEC-03`, `SPEC-06` | `SPEC-03 §4`, `SPEC-06 §3.2` | `tests/test_gate_conformance.py::test_dispatch_refuses_unapproved_gates` |
| **Oráculo Dual Binario ($O_{F2P}, O_{P2P}$)** | `SPEC-05` | `SPEC-05 §2.2, §2.3` | `tests/test_acceptance_checks.py`, `scripts/contract_verifier.py` |
| **Prohibición LLM-as-a-Judge** | `SPEC-05` | `SPEC-05 §1.3, §2.1` | Evaluación física exclusiva en oráculos ejecutables; rechazo de evaluadores probabilísticos. |
| **Sobre Canónico con Payload SHA-256** | `SPEC-01`, `SPEC-06` | `SPEC-01 §4.1`, `SPEC-06 §7` | `tests/test_harness_contract.py::test_tampered_payload_is_rejected` |
| **Aislamiento Hermético Zero-Egress** | `SPEC-02`, `SPEC-05` | `SPEC-02 §3.2`, `SPEC-05 §4.2` | Verificación de `--network none` y `read-only rootfs` en adaptadores reales. |
| **Recibos Criptográficos Inmutables** | `SPEC-05`, `SPEC-06` | `SPEC-05 §6.2`, `SPEC-06 §7.2` | Emisión y verificación de `TestExecutionReceipt` con SHA-256 y Ed25519. |

---
*Fin del Documento Normativo Maestro `standards/swe-agentic-standard/conformance/README.md`.*
