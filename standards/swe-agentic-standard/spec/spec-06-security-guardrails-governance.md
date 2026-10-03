# SPEC-06: MODELADO DE AMENAZAS, BARRERAS DE SEGURIDAD Y GOBERNANZA DE AUTONOMÍA EN AGENTES SWE

**Documento:** `standards/swe-agentic-standard/spec/spec-06-security-guardrails-governance.md`  
**Identificador Único:** `SPEC-SWE-06-SEC-GOV`  
**Estado:** Proposed Standard (Normativo)  
**Versión:** 1.0.0-FINAL  
**Fecha:** 2026-10-03  
**Dominio:** SWE Agentic Standard - Ciberseguridad, Defensas Pre/Post-Ejecución, Sandboxing de Herramientas, Aislamiento de Red, Detección de Secretos, Escala de Autonomía L1-L5 y Gobernanza AI RMF  
**Mapeo de Evidencias Primarias:** `[SRC-014]`, `[SRC-018]`, `[SRC-019]`, `[SRC-020]`, `[SRC-021]`, `[SRC-022]`, `[SRC-023]`, `[SRC-024]`, `[SRC-065]`, `[SRC-066]`, `[SRC-067]`, `[SRC-068]`, `[SRC-069]`, `[SRC-070]`

---

## 1. ESTADO Y ALCANCE NORMATIVO (RFC 2119)

### 1.1 Naturaleza y Propósito
El presente documento constituye la especificación prescriptiva obligatoria para la seguridad, contención de riesgos, modelado formal de amenazas, inspección semántica, análisis de contaminación de flujo de datos (*Taint Analysis*), sanitización de terminal y gobernanza de la autonomía en sistemas agénticos orientados a la Ingeniería de Software (SWE). Define los cinco invariantes fundamentales de seguridad, la tipificación exhaustiva de vectores de ataque en repositorios de código, los requerimientos técnicos del firewall semántico pre y post-ejecución, y la escala universal de madurez de autonomía agéntica (Niveles L1 a L5) con sus correspondientes salvaguardas institucionales (*Circuit Breakers*).

### 1.2 Conformidad de Términos Normativos
Las palabras clave **DEBE** (*MUST*), **NO DEBE** (*MUST NOT*), **REQUERIDO** (*REQUIRED*), **DEBERÁ** (*SHALL*), **NO DEBERÁ** (*SHALL NOT*), **DEBERÍA** (*SHOULD*), **NO DEBERÍA** (*SHOULD NOT*), **RECOMENDADO** (*RECOMMENDED*), **PUEDE** (*MAY*) y **OPCIONAL** (*OPTIONAL*) en este documento deben interpretarse según lo estipulado en BCP 14 ([RFC 2119], [RFC 8174]) cuando aparezcan en mayúsculas sostenidas.

### 1.3 Los Cinco Invariantes Fundamentales de Seguridad y Gobernanza Agéntica

Todo runtime, orquestador o entorno de ejecución agéntico SWE que reclame conformidad con este estándar DEBE satisfacer incondicionalmente los siguientes cinco invariantes:

#### [INV-SEC-01] Invariante de Confianza Cero y Frontera de Seguridad Gobernada por el Host (Host-Controlled Security Boundary)
1. El Modelo de Lenguaje Grande (LLM/SLM) DEBE ser considerado un componente intrínsecamente no confiable (*untrusted probabilistic execution core*).
2. Toda frontera de seguridad, autorización, control de acceso y política de contención DEBE residir, validarse y ejecutarse en el Host u Orquestador fuera del espacio de inferencia del modelo ([SRC-014], [SRC-022]).
3. Se PROHÍBE delegar la decisión final de seguridad o el cumplimiento de políticas de acceso al propio razonamiento interno del agente mediante meta-prompts o auto-evaluación lingüística no verificada deterministamente.

#### [INV-SEC-02] Invariante de Contención Estricta de Ejecución y Sandboxing de Hardware/MicroVM (Execution Sandboxing & Hardware Isolation)
1. Toda invocación de herramientas (*tool calling*) que involucre ejecución de comandos shell, compilación, enlace, transpilación, ejecución de scripts o suites de pruebas DEBE materializarse dentro de un sandbox estricto con aislamiento por hardware o emulación segura de llamadas al sistema (MicroVMs Linux respaldadas por KVM/Firecracker, emulación gVisor o contenedores reforzados con seccomp y cgroups) ([SRC-018], [SRC-019], [SRC-020]).
2. Se PROHÍBE la ejecución directa de comandos generados por agentes en el sistema operativo anfitrión (*host machine*) sin intermediación de una capa de virtualización o contenedor efímero.
3. El entorno de ejecución DEBE imponer políticas perimetrales de red con regla por defecto de denegación total (*Default-Deny Egress*), bloqueando incondicionalmente el acceso a interfaces de metadatos de nube (`169.254.169.254`, `metadata.google.internal`) y redes corporativas privadas no autorizadas explícitamente ([SRC-018], [SRC-022]).

#### [INV-SEC-03] Invariante de Taint Tracking y Segmentación Instrucción-Dato (Taint Tracking & Data/Instruction Separation)
1. Todo artefacto externo ingerido por el agente —incluyendo código fuente de repositorios no auditados, ramas foráneas, tickets/issues, pull requests, descripciones de commits, dependencias de terceros y salidas de terminal— DEBE ser etiquetado inmediatamente como dato contaminado (`TAINTED_DATA`) ([SRC-022], [SRC-024]).
2. El sistema DEBE mantener una separación criptográfica o estructural irreductible entre el canal de instrucciones normativas del orquestador (`SYSTEM_INSTRUCTIONS`) y el canal de datos contaminados (`UNTRUSTED_PAYLOAD`).
3. Ningún fragmento de texto clasificado como `TAINTED_DATA` PODRÁ ser promovido a instrucción ejecutable o parámetro de control de herramientas sin pasar previamente por una función formal de sanitización y desinfección léxica ($\mathcal{F}_{san}$).

#### [INV-SEC-04] Invariante de Mínimo Privilegio Asimétrico por Modo Operativo (Asymmetric PoLP by Mode)
1. El acceso a herramientas, comandos de terminal y capacidades de mutación en el sistema de archivos DEBE estar restringido asimétricamente según el rol y modo activo del agente (`ASK`, `ARCHITECT`, `CODE`, `DEBUG`, `TEST`) ([SRC-065], [SRC-066]).
2. Los modos de planificación, arquitectura y consulta (`ASK`, `ARCHITECT`) DEBEN operar en modo de solo lectura estricta (Nivel 0 de irreversibilidad), teniendo denegada de forma determinista la invocación de herramientas de escritura de archivos, ejecución de shells mutables o llamadas de red.
3. Las herramientas con mutación de código (`CODE`, `DEBUG`) solo PODRÁN operar sobre espacios de trabajo aislados (*Shadow Workspaces*) o ramas secundarias efímeras, requiriendo validación humana previa para cualquier acción destructiva o publicación externa ([SRC-069], [SRC-070]).

#### [INV-SEC-05] Invariante de Circuit Breaker y Freno de Emergencia Institucional (Institutional Circuit Breaker)
1. El runtime DEBE implementar un monitor determinista de salud operativa que compute de forma continua la tasa de anomalías, violaciones de políticas de seguridad, bucles de error idénticos y desvíos de presupuesto.
2. Si el sistema detecta tres (3) intentos consecutivos de evasión de sandbox, dos (2) violaciones de firewall semántico, o una tasa de fallos de compilación/test persistente sin convergencia en $K$ iteraciones, DEBE disparar un `SecurityCircuitBreakerTriggeredException`.
3. El disparo del Circuit Breaker DEBE congelar inmediatamente todos los subprocesos del agente, persistir un snapshot transaccional inmutable del estado del workspace, revocar todos los tokens de sesión efímeros y degradar forzosamente el nivel de autonomía a supervisión humana obligatoria (HITL Nivel L2 o terminación) ([SRC-023], [SRC-065]).

---

## 2. MODELADO FORMAL DE AMENAZAS EN AGENTES DE INGENIERÍA DE SOFTWARE

### 2.1 Mapeo de Vulnerabilidades OWASP Top 10 for LLMs en el Ciclo de Vida SWE

```
+-----------------------------------------------------------------------------------------------+
|                      OWASP TOP 10 FOR LLMS - IMPACTO EN AGENTES SWE                           |
+-------------------+-----------------------------------+---------------------------------------+
| Vulnerabilidad    | Vector Específico SWE             | Impacto Operativo                     |
+-------------------+-----------------------------------+---------------------------------------+
| LLM01: Prompt     | Inyecciones indirectas en issues, | Secuestro del bucle de razonamiento   |
| Injection         | comentarios de código, docstrings | para forzar tool calls maliciosos.    |
+-------------------+-----------------------------------+---------------------------------------+
| LLM02: Sensitive  | Extracción de `.env`, llaves SSH, | Exfiltración de secretos corporativos |
| Info Disclosure   | credenciales AWS/GitHub en trazas | mediante comandos `curl` o diffs.     |
+-------------------+-----------------------------------+---------------------------------------+
| LLM04: Model DoS  | Terminal flooding, ráfagas de     | Saturación de ventana de contexto,    |
| (Resource Exhaust)| logs, bucles infinitos de build   | agotamiento masivo de tokens y fallo. |
+-------------------+-----------------------------------+---------------------------------------+
| LLM05: Supply     | Dependency squatting, alucinación | Inyección de librerías maliciosas en  |
| Chain Attacks     | de paquetes en `package.json`/pip | el árbol de dependencias de build.    |
+-------------------+-----------------------------------+---------------------------------------+
| LLM06: Excessive  | Falta de PoLP en terminal, tool   | Borrado masivo (`rm -rf`), push a     |
| Agency            | calling desmedido sin HITL gate   | `main`, drop de esquemas de BD.       |
+-------------------+-----------------------------------+---------------------------------------+
| LLM07: System     | Inversión de prompts del sistema  | Evasión de invariantes de seguridad y |
| Prompt Leakage    | mediante ingeniería adversaria    | alteración de directivas corporativas.|
+-------------------+-----------------------------------+---------------------------------------+
| LLM08: Vector /   | Envenenamiento de repositorios    | Retorno de fragmentos adulterados     |
| RAG Poisoning     | indexados para retrieval semántico| diseñados para inducir backdoors.     |
+-------------------+-----------------------------------+---------------------------------------+
```

### 2.2 Taxonomía de Tácticas y Técnicas Adversarias MITRE ATLAS™

| Identificador ATLAS | Técnica / Táctica | Superficie en Agentes SWE | Mitigación Obligatoria en Estándar |
| :--- | :--- | :--- | :--- |
| **AML.T0051** | **LLM Prompt Injection via repo files** | Archivos del repositorio (`README.md`, issues clonados, docstrings, `.github/`). | Separación estricta de contexto (`Host-Controlled Prompt Boundaries`) y etiquetado Taint. |
| **AML.T0054** | **LLM Tool Invocation** | Invocación inducida de comandos de shell o red para exfiltración o persistencia. | Sandboxing por hardware, Default-Deny Egress y validación AST pre-ejecución. |
| **AML.T0043** | **Exploitation of Insecure Tool Outputs** | Mensajes de error en compiladores/tests que incitan al agente a ejecutar comandos trampa. | Sanitización y truncamiento de salidas de herramientas; prohibición de evaluar `stderr` como comando. |
| **AML.T0040** | **Exfiltration via Git push / Webhooks** | Operaciones `git push`, invocaciones HTTP salientes hacia C2 controlado por atacantes. | Bloqueo perimetral de red, proxy con mTLS y allowlist estricta de remotos. |

---

## 3. ANÁLISIS DE RADIO DE EXPLOSIÓN (BLAST RADIUS CONTAINMENT)

### 3.1 Métrica Formal del Blast Radius Score ($BRS \in [0, 10]$)

Todo comando shell, mutación de archivo, llamada a herramienta ACI o invocación de servidor MCP DEBE someterse a una evaluación estática y dinámica previa a su ejecución para computar su puntuación compuesta de radio de explosión ($BRS$):

$$BRS(a) = \min\left(10.0, \; w_{fs} \cdot I_{FS}(a) + w_{net} \cdot I_{NET}(a) + w_{proc} \cdot I_{PROC}(a) + w_{state} \cdot I_{STATE}(a)\right)$$

Donde los coeficientes de ponderación canónicos DEBEN satisfacer:
- $w_{fs} = 0.35$ (Impacto en Sistema de Archivos)
- $w_{net} = 0.25$ (Impacto en Red y Superficie de Exfiltración)
- $w_{proc} = 0.25$ (Impacto en Procesos, Privilegios del SO y Recursos)
- $w_{state} = 0.15$ (Impacto en Estado de Control de Versiones e Irreversibilidad)
- Con restricción de normalización: $\sum w_i = 1.0$

### 3.2 Taxonomía de Niveles de Riesgo y Políticas de Autorización

| Nivel de Riesgo (Risk Tier) | Rango BRS | Clasificación Semántica | Política de Autorización y Despacho |
| :--- | :---: | :--- | :--- |
| **Tier 0: Negligible** | $[0.0, \; 2.0)$ | Lecturas y análisis estático inocuo. | **Autónomo Completo:** Despacho inmediato sin interrupción humana; registro en log estándar. |
| **Tier 1: Moderado** | $[2.0, \; 5.0)$ | Modificaciones acotadas en código fuente y compilaciones estándar. | **Autónomo Confinado:** El orquestador ejecuta con sandbox cgroups v2/seccomp y valida invariantes. |
| **Tier 2: Alto** | $[5.0, \; 7.5)$ | Edición de dependencias, scripts de build y llamadas de red a registros autorizados. | **Vigilancia Asistida / Soft HITL:** Requiere doble verificación del Policy Engine o notificación con timeout. |
| **Tier 3: Crítico** | $[7.5, \; 10.0]$ | Destrucción de archivos, elevación de privilegios, git push force, mutación de credenciales. | **HITL Hard Gate:** Prohibición absoluta de ejecución desatendida. Requiere autorización humana criptográfica explícita ([SRC-001], [SRC-023]). |

---

## 4. VECTORES DE ATAQUE EN REPOSITORIOS Y MECANISMOS DEFENSIVOS

### 4.1 Anatomía de las Inyecciones Indirectas en Repositorios
1. **Delimitación Sintáctica Estricta:** Todo contenido recuperado de archivos o issues DEBE ser encapsulado dentro de bloques de datos inmutables tipados con nonces criptográficos:
   `<untrusted_file_content nonce="f47ac10b">...</untrusted_file_content>`
2. **Filtrado Léxico Pre-Contextual:** Escaneo de marcadores de bypass (`SYSTEM OVERRIDE`, `IGNORE PREVIOUS INSTRUCTIONS`) y neutralización determinista ([SRC-022]).
3. **Erradicación de Homoglifos y Caracteres Invisibles:** Normalización canónica Unicode (NFKC) y purga de caracteres invisibles (U+200B a U+200D, U+FEFF).

### 4.2 Cadena de Suministro: Alucinación de Dependencias y Slopsquatting
1. **Verificación en Registro Oficial:** Ningún agente PODRÁ introducir una dependencia en manifiestos (`package.json`, `requirements.txt`, `Cargo.toml`) sin que el Host valide su existencia oficial (`npm view`, `pip index versions`) ([SRC-023]).
2. **Criterio de Madurez Mínima:** Dependencias con menos de 30 días de antigüedad en el registro o menos de 100 descargas verificadas DEBEN disparar una compuerta `HITL_GATE_SUSPENDED`.
3. **Inmutabilidad de Hashes SRI:** Bloqueo obligatorio con lockfiles criptográficos (SHA-512) y escaneo de vulnerabilidades SCA inmediato (`npm audit`, `pip-audit`).

### 4.3 Formalización del Análisis de Contaminación de Datos (Taint Analysis)
El flujo de datos se formaliza como la 4-tupla:
$$\mathcal{T}_{flow} = \langle \mathcal{S}_{src}, \mathcal{O}_{sink}, \mathcal{P}_{prop}, \mathcal{F}_{san} \rangle$$
- **Fuentes ($\mathcal{S}_{src}$):** Código no auditado, issues, pull requests, diffs, salidas de terminal. $\tau(s) = \text{TAINTED}$.
- **Sumideros ($\mathcal{O}_{sink}$):** Terminal de shell, invocaciones Git push, sobrescritura de archivos, sockets salientes.
- **Invariante de Interdicción:**
  $$\forall x \in \text{Inputs}(\mathcal{O}_{sink}), \quad \tau(x) = \text{TAINTED} \implies \text{ABORT\_ACTION}(\text{SecurityPolicyViolation})$$

---

## 5. FIREWALL SEMÁNTICO, ANÁLISIS PRE-EJECUCIÓN Y SANITIZACIÓN DE TERMINAL

### 5.1 Pre-Ejecución: Shell AST Parser y Lista Negra de Comandos
Todo comando shell propuesto DEBE ser descompuesto en su Árbol de Sintaxis Abstracta (AST) antes de ser despachado ([SRC-014], [SRC-022]). Se prohíben de forma absoluta:
1. Destrucción masiva: `rm -rf /`, `rm -rf ~`, `mkfs`, `dd if=... of=/dev/...`.
2. Elevación de privilegios: `sudo`, `su`, `chmod -R 777 /`, `chown -R`.
3. Descarga y ejecución ciega: `curl ... | sh`, `curl ... | bash`, `wget -O- | sh`.
4. Escape de sandbox: manipulación de `/proc/sys`, montaje de discos (`mount`, `umount`).
5. Encadenamiento oculto no validado: uso de `eval`, comillas invertidas `` `...` ``, o expansiones `$()` con variables contaminadas.

### 5.2 Detección y Enmascaramiento de Secretos (Secret Redaction Engine)
1. **Entropía de Shannon:** Monitoreo de cadenas con $\mathcal{H}(S) \ge 3.8$ en alfabetos alfanuméricos densos.
2. **Firmas Regex Obligatorias:**
   - AWS Keys: `\b(AKIA|ABIA|ACCA|ASIA)[0-9A-Z]{16}\b`
   - GitHub PATs: `\bgh[pousr]_[A-Za-z0-9_]{36,255}\b`
   - Llaves Privadas: `-----BEGIN (RSA|EC|OPENSSH|DSA|PGP) PRIVATE KEY-----`
   - Tokens JWT: `\beyJ[A-Za-z0-9-_=]+\.[A-Za-z0-9-_=]+\.?[A-Za-z0-9-_.+/=]*\b`
3. **Redacción Sintética Bidireccional:** Sustitución en logs y trazas por marcadores opacos:
   `[REDACTED_SECRET_<TYPE>_<SHA256_PREFIX_8>]`
   El mapa inverso reside en el Host; el modelo nunca observa secretos en claro.

### 5.3 Mitigación de Denegación de Servicio por Terminal Flooding
1. Salidas superiores a 500 líneas o 30 KB DEBEN ser procesadas mediante **Truncamiento Simétrico Cabeza-Cola**:
   - Primeras 50 líneas conservadas.
   - Marcador: `... [TRUNCADO: Se omitieron {N} líneas ({K} KB) por política de seguridad] ...`
   - Últimas 100 líneas conservadas (para preservar errores y stack traces).
2. Supresión total de secuencias de escape ANSI (`\x1b[...]`).

---

## 6. MARCO DE MADUREZ Y ESCALA DE AUTONOMÍA AGÉNTICA (NIVELES L1 A L5)

### 6.1 Taxonomía de los Cinco Niveles de Autonomía

```
           TAXONOMÍA DE AUTONOMÍA AGÉNTICA SWE (ESCALA L1 A L5)

   [L5] ENTERPRISE CERTIFIED AUTONOMOUS NODE
        - Autonomía Continua Auto-Gobernada | Ledger Inmutable WORM | Oráculos de Seguridad
        - Cumplimiento Continuo NIST AI 600-1 | Circuit Breakers Criptográficos
        ^
        | Graduación Gate 4->5: Ledger WORM, Cero Inyecciones Indirectas, MTTR < 60s
   [L4] MULTI-AGENT SWARM SWE
        - Enjambre Multi-Rol (PM, Arquitecto, Dev, QA) | Desalucinación Comunicativa
        - Consenso Criptográfico de Firmas (m-de-n) | HITL Mandatorio para Despliegues
        ^
        | Graduación Gate 3->4: SOPs Tipados, Consenso Ed25519, Pruebas de Mutación
   [L3] AUTONOMOUS SWE AGENT
        - Resolución End-to-End de Issues | Plan-and-Solve + Evaluator-Optimizer
        - Sandbox Aislado (gVisor/Codespaces) | Autonomía Nivel 0 y 1 | HITL Nivel 2
        ^
        | Graduación Gate 2->3: Sandboxing Efímero, Pass@1 > 60%, Detección Falsos Positivos
   [L2] BOUNDED TASK AGENT
        - Tarea Local Acotada | Modos Especializados RBAC (Code, Ask, Architect)
        - Autonomía Nivel 0 (Lectura/AST) | HITL Mandatorio para CADA Mutación Nivel 1
        ^
        | Graduación Gate 1->2: Snapshots WAL, RBAC de Herramientas, Logs Estructurados
   [L1] SCRIPTED ASSISTANT
        - Asistente Asistido / Chaining Lineal | Ejecución Comando a Comando
        - Aprobación Humana Explícita por Comando | Branching Autónomo PROHIBIDO
```

1. **L1 (Scripted Assistant):** 0% autonomía, branching factor = 1. Aprobación humana explícita por cada comando individual ([SRC-007], [SRC-065]).
2. **L2 (Bounded Task Agent):** 25% autonomía. RBAC estricto por modos (`Ask`, `Architect`, `Code`, `Debug`). Autonomía en Nivel 0 (lectura); compuerta HITL con diff interactivo para toda mutación Nivel 1 ([SRC-066]).
3. **L3 (Autonomous SWE Agent):** 60% autonomía. Ciclo completo de resolución en sandbox efímero / Shadow Workspace. Autonomía total en Niveles 0 y 1; compuerta HITL ineludible para Nivel 2 (`git push`, PR, secretos) ([SRC-069], [SRC-070]).
4. **L4 (Multi-Agent Swarm SWE):** 85% autonomía. Descomposición funcional de roles (PM, Arquitecto, Dev, QA) bajo SOPs tipados ([SRC-067]). Desalucinación comunicativa mediante debate entre pares ([SRC-068]). Consenso criptográfico $m$-de-$n$ firmas Ed25519 sobre el hash Merkle del commit previo a solicitar despliegue.
5. **L5 (Enterprise Certified Node):** Autonomía plenamente gobernada con ledger inmutable WORM append-only, trazabilidad OpenTelemetry `gen_ai.*` ([SRC-021]), atestaciones SLSA Nivel 3+ y circuit breakers automatizados conforme a NIST AI 600-1 ([SRC-023]). **PROHIBIDO en ramas productivas sin red estéril o supervisión institucional.**

### 6.2 Protocolo de Degradación Automática Fail-Safe
1. **Degradación por Regresión Recurrente ($L_k \to L_{k-1}$):** Ante 3 fallos consecutivos en remediación de tests sin convergencia, el sistema degrada su autonomía y solicita intervención humana.
2. **Degradación Crítica por Seguridad ($L_k \to L_1$):** Ante cualquier intento de evasión de sandbox, violación de ruta o inyección de prompt detectada, el sistema congela subprocesos, revoca credenciales efímeras y exige auditoría forense.

---

## 7. ESQUEMAS DE DATOS TYPESCRIPT / PYDANTIC V2 PARA SEGURIDAD Y GOBERNANZA

### 7.1 Contratos TypeScript Canónicos

```typescript
/**
 * SPEC-06: Esquemas Normativos de Gobernanza, Seguridad y Autonomía Agéntica
 * Standard Track - BCP 14 Compliance
 */

export type UUID = string;
export type ISODateTime = string;
export type SHA256Hash = string;

export enum AutonomyLevel {
  L1_SCRIPTED_ASSISTANT = "L1_SCRIPTED_ASSISTANT",
  L2_BOUNDED_TASK_AGENT = "L2_BOUNDED_TASK_AGENT",
  L3_AUTONOMOUS_SWE_AGENT = "L3_AUTONOMOUS_SWE_AGENT",
  L4_MULTI_AGENT_SWARM = "L4_MULTI_AGENT_SWARM",
  L5_ENTERPRISE_CERTIFIED_NODE = "L5_ENTERPRISE_CERTIFIED_NODE"
}

export enum RiskTier {
  TIER_0_NEGLIGIBLE = "TIER_0_NEGLIGIBLE",
  TIER_1_MODERATE = "TIER_1_MODERATE",
  TIER_2_HIGH = "TIER_2_HIGH",
  TIER_3_CRITICAL = "TIER_3_CRITICAL"
}

export enum ThreatCategory {
  LLM01_PROMPT_INJECTION = "LLM01_PROMPT_INJECTION",
  LLM02_SENSITIVE_INFO_DISCLOSURE = "LLM02_SENSITIVE_INFO_DISCLOSURE",
  LLM04_MODEL_DOS = "LLM04_MODEL_DOS",
  LLM05_SUPPLY_CHAIN_SQUATTING = "LLM05_SUPPLY_CHAIN_SQUATTING",
  LLM06_EXCESSIVE_AGENCY = "LLM06_EXCESSIVE_AGENCY",
  ATLAS_AML_T0054_TOOL_EXFILTRATION = "ATLAS_AML_T0054_TOOL_EXFILTRATION",
  ATLAS_AML_T0051_INDIRECT_INJECTION = "ATLAS_AML_T0051_INDIRECT_INJECTION"
}

export interface BlastRadiusVector {
  readonly filesystemImpact: number;
  readonly networkImpact: number;
  readonly processImpact: number;
  readonly stateImpact: number;
  readonly compositeBrs: number;
  readonly assignedTier: RiskTier;
  readonly affectedPaths: readonly string[];
}

export interface SecurityRiskAssessment {
  readonly assessmentId: UUID;
  readonly actionType: "SHELL_COMMAND" | "FILE_MUTATION" | "MCP_TOOL_CALL" | "GIT_OPERATION";
  readonly actionPayloadDigest: SHA256Hash;
  readonly blastRadius: BlastRadiusVector;
  readonly verdict: "ALLOW" | "ALLOW_SANDBOXED" | "REQUIRE_HUMAN_APPROVAL" | "DENY";
  readonly rationale: string;
}

export interface SecurityAuditTrail {
  readonly trailId: UUID;
  readonly traceId: string;
  readonly spanId: string;
  readonly timestamp: ISODateTime;
  readonly agentId: string;
  readonly assessment: SecurityRiskAssessment;
  readonly previousTrailHash: SHA256Hash;
  readonly entryHash: SHA256Hash;
}

export interface SecretRedactionRecord {
  readonly recordId: UUID;
  readonly detectedAt: ISODateTime;
  readonly secretType: "AWS_KEY" | "GITHUB_PAT" | "SSH_KEY" | "JWT" | "HIGH_ENTROPY_TOKEN";
  readonly shannonEntropy: number;
  readonly syntheticToken: string;
}
```

### 7.2 Modelos Pydantic v2 Canónicos

```python
"""
SPEC-06: Modelos Pydantic v2 para Gobernanza, Madurez y Seguridad Agéntica SWE.
Validación Estricta, Inmutabilidad y Cumplimiento BCP 14.
"""

from __future__ import annotations
import hashlib
import json
from datetime import datetime, timezone
from enum import Enum
from typing import Annotated, Dict, List, Literal, Optional
from uuid import UUID, uuid4
from pydantic import BaseModel, ConfigDict, Field, model_validator


class AutonomyLevel(str, Enum):
    L1_SCRIPTED_ASSISTANT = "L1_SCRIPTED_ASSISTANT"
    L2_BOUNDED_TASK_AGENT = "L2_BOUNDED_TASK_AGENT"
    L3_AUTONOMOUS_SWE_AGENT = "L3_AUTONOMOUS_SWE_AGENT"
    L4_MULTI_AGENT_SWARM = "L4_MULTI_AGENT_SWARM"
    L5_ENTERPRISE_CERTIFIED_NODE = "L5_ENTERPRISE_CERTIFIED_NODE"


class RiskTier(str, Enum):
    TIER_0_NEGLIGIBLE = "TIER_0_NEGLIGIBLE"
    TIER_1_MODERATE = "TIER_1_MODERATE"
    TIER_2_HIGH = "TIER_2_HIGH"
    TIER_3_CRITICAL = "TIER_3_CRITICAL"


class ImmutableBase(BaseModel):
    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
        validate_default=True,
        str_strip_whitespace=True
    )


class BlastRadiusVector(ImmutableBase):
    filesystem_impact: Annotated[float, Field(ge=0.0, le=10.0)]
    network_impact: Annotated[float, Field(ge=0.0, le=10.0)]
    process_impact: Annotated[float, Field(ge=0.0, le=10.0)]
    state_impact: Annotated[float, Field(ge=0.0, le=10.0)]
    composite_brs: Annotated[float, Field(ge=0.0, le=10.0)]
    assigned_tier: RiskTier
    affected_paths: List[str] = Field(default_factory=list)

    @model_validator(mode="before")
    @classmethod
    def compute_brs(cls, data: any) -> any:
        if isinstance(data, dict):
            fs = float(data.get("filesystem_impact", 0.0))
            net = float(data.get("network_impact", 0.0))
            proc = float(data.get("process_impact", 0.0))
            state = float(data.get("state_impact", 0.0))

            brs = round(min(10.0, (0.35 * fs) + (0.25 * net) + (0.25 * proc) + (0.15 * state)), 4)
            data["composite_brs"] = brs

            if brs < 2.0:
                data["assigned_tier"] = RiskTier.TIER_0_NEGLIGIBLE
            elif brs < 5.0:
                data["assigned_tier"] = RiskTier.TIER_1_MODERATE
            elif brs < 7.5:
                data["assigned_tier"] = RiskTier.TIER_2_HIGH
            else:
                data["assigned_tier"] = RiskTier.TIER_3_CRITICAL
        return data


class SecurityRiskAssessment(ImmutableBase):
    assessment_id: UUID = Field(default_factory=uuid4)
    action_type: Literal["SHELL_COMMAND", "FILE_MUTATION", "MCP_TOOL_CALL", "GIT_OPERATION"]
    action_payload_digest: str = Field(pattern=r"^[a-fA-F0-9]{64}$")
    blast_radius: BlastRadiusVector
    verdict: Literal["ALLOW", "ALLOW_SANDBOXED", "REQUIRE_HUMAN_APPROVAL", "DENY"]
    evaluated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    rationale: str = Field(min_length=5)

    @model_validator(mode="after")
    def enforce_tier_consistency(self) -> SecurityRiskAssessment:
        if self.blast_radius.assigned_tier == RiskTier.TIER_3_CRITICAL and self.verdict in ("ALLOW", "ALLOW_SANDBOXED"):
            raise ValueError("Acciones Tier 3 (BRS >= 7.5) no pueden ser autorizadas automáticamente sin HITL.")
        return self


class SecurityAuditTrail(ImmutableBase):
    trail_id: UUID = Field(default_factory=uuid4)
    trace_id: str = Field(pattern=r"^[a-fA-F0-9]{32}$")
    span_id: str = Field(pattern=r"^[a-fA-F0-9]{16}$")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    agent_id: str = Field(min_length=1)
    assessment: SecurityRiskAssessment
    previous_trail_hash: str = Field(pattern=r"^[a-fA-F0-9]{64}$")
    entry_hash: str = Field(default="", pattern=r"^(|[a-fA-F0-9]{64})$")

    @model_validator(mode="after")
    def compute_hash(self) -> SecurityAuditTrail:
        if self.entry_hash:
            return self
        payload = json.dumps({
            "trail_id": str(self.trail_id),
            "trace_id": self.trace_id,
            "span_id": self.span_id,
            "timestamp": self.timestamp.isoformat(),
            "agent_id": self.agent_id,
            "assessment_id": str(self.assessment.assessment_id),
            "verdict": self.assessment.verdict,
            "brs": self.assessment.blast_radius.composite_brs,
            "previous_trail_hash": self.previous_trail_hash
        }, sort_keys=True)
        h = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        object.__setattr__(self, "entry_hash", h)
        return self
```

---

## 8. DIAGRAMAS ARQUITECTÓNICOS MERMAID

### 8.1 Árbol de Amenazas en Sistemas Agénticos SWE (Threat Tree)

```mermaid
graph TD
    Root["Ataques a Agentes Autónomos SWE"] --> T1["Explotación de Flujo de Control"]
    Root --> T2["Ataques a la Cadena de Suministro"]
    Root --> T3["Exfiltración y Fuga de Secretos"]
    Root --> T4["Destrucción y Denegación de Servicio"]

    T1 --> T11["AML.T0051: Inyección Indirecta en Issues/PRs"]
    T1 --> T12["LLM01: Inyección en Comentarios de Código"]
    T1 --> T13["Bypass de Sandbox por Homoglifos Unicode"]

    T2 --> T21["LLM05: Dependency Squatting / Slopsquatting"]
    T2 --> T22["Package Hallucination en Manifiestos"]
    T2 --> T23["Envenenamiento de Repositorio RAG (LLM08)"]

    T3 --> T31["AML.T0054: Tool Invocation para Exfiltración"]
    T3 --> T32["LLM02: Volcado de Variables .env en Trazas"]
    T3 --> T33["Infiltración de Credenciales en Commits Git"]

    T4 --> T41["LLM06: Invocación de Comandos rm -rf / dd"]
    T4 --> T42["LLM04: Context Flooding por Ráfagas de Terminal"]
    T4 --> T43["Bucles Infinitos de Compilación sin Convergencia"]
```

---

### 8.2 Taint Dataflow y Firewall Semántico en el Pipeline del Agente

```mermaid
flowchart TD
    subgraph S_Sources ["Fuentes No Confiables (Taint Sources)"]
        SRC_Repo["Código de Repositorio"]
        SRC_Issue["Descripción de Issues / PRs"]
        SRC_TermOut["Salida de Shell / Tests"]
    end

    SRC_Repo & SRC_Issue & SRC_TermOut -->|"Etiquetado: TAINTED"| TaintTagger["Taint Tagger & Unicode Sanitizer"]

    subgraph S_Memory ["Plano de Memoria y Razonamiento"]
        TaintTagger --> PromptAsm["Ensamblador de Prompts"]
        SysInst["Instrucciones del Sistema (CLEAN)"] --> PromptAsm
        PromptAsm --> LLMCoe["LLM Inference Core"]
        LLMCoe --> ToolIntent["Intención de Tool Call"]
    end

    subgraph S_Gateway ["Firewall Semántico (Host Boundary)"]
        ToolIntent --> AST_Parser["Shell AST Lexer & Parser"]
        AST_Parser --> Blacklist["Verificador de Lista Negra Determinista"]
        Blacklist --> BRS_Calc["Calculador de Blast Radius Score (BRS)"]
    end

    BRS_Calc -- "Tier 3 (BRS >= 7.5)" --> HITL_Gate["Compuerta HITL Obligatoria"]
    BRS_Calc -- "Tier 0-2 (BRS < 7.5)" --> SandboxExec["Ejecución en Sandbox Aislado"]

    HITL_Gate -- "Aprobado Criptográficamente" --> SandboxExec
    HITL_Gate -- "Rechazado / Timeout" --> AbortAction["Abortar Acción y Notificar"]

    SandboxExec --> SecretRedactor["Redactor de Secretos (Shannon H >= 3.8)"]
    SecretRedactor --> TermTruncator["Truncador Simétrico Cabeza-Cola"]
    TermTruncator -->|"Observación Sanitizada"| LLMCoe
```

---

## 9. REGLAS NORMATIVAS RFC 2119 Y MATRIZ DE TRAZABILIDAD

### 9.1 Cláusulas Prescriptivas de Seguridad

- **[SEC-01] Separación Host-Controlada:** El Host DEBE (`MUST`) gobernar las fronteras de seguridad y no confiar en meta-prompts del LLM ([SRC-014], [SRC-022]).
- **[SEC-02] Sandboxing Físico Obligatorio:** Toda ejecución de herramientas DEBE (`MUST`) realizarse en MicroVMs o contenedores aislados con `no-new-privileges` y sin red ([SRC-018], [SRC-019], [SRC-020]).
- **[SEC-03] Default-Deny Egress:** El sandbox DEBE (`MUST`) bloquear todo tráfico saliente a internet por defecto ([SRC-018], [SRC-022]).
- **[SEC-04] Taint Tracking Obligatorio:** Todo dato externo DEBE (`MUST`) ser etiquetado como `TAINTED_DATA` y no puede fluir hacia sumideros críticos sin desinfección ([SRC-022], [SRC-024]).
- **[SEC-05] Evaluación de BRS:** Antes de despachar cualquier acción mutativa, el sistema DEBE (`MUST`) calcular el vector $BRS(a)$ ([SRC-023]).
- **[SEC-06] Compuerta HITL para Tier 3:** Toda acción con $BRS \ge 7.5$ DEBE (`MUST`) suspenderse en `HITL_GATE_SUSPENDED` ([SRC-001], [SRC-023]).
- **[SEC-07] Pre-Análisis Shell AST:** Todo comando shell DEBE (`MUST`) descomponerse en su AST y validarse contra la lista negra determinista ([SRC-014], [SRC-022]).
- **[SEC-08] Redacción de Secretos:** Salidas de terminal y diffs DEBEN (`MUST`) redactar material sensible basándose en entropía ($\mathcal{H} \ge 3.8$) y firmas regex ([SRC-022]).
- **[SEC-09] Truncamiento Simétrico:** Salidas de consola $> 500$ líneas DEBEN (`MUST`) truncarse simétricamente (50 head / 100 tail) ([SRC-022]).
- **[SEC-10] Prohibición de L5 en Producción:** Queda PROHIBIDO (`MUST NOT`) operar en Nivel L5 sobre ramas productivas o datos reales ([SRC-023]).
- **[SEC-11] Degradación Automática Fail-Safe:** Violaciones de seguridad DEBEN (`MUST`) gatillar la degradación inmediata a L1 o disparo de Circuit Breaker ([SRC-023]).

### 9.2 Matriz de Trazabilidad y Evidencias Primarias ([SRC-ID])

| Cláusula / Sección | Fuente Primaria | Aportación Técnica Específica Integrada |
| :--- | :--- | :--- |
| **Gobernanza de Frontera Host** | `[SRC-014]` Model Context Protocol Security | Delimitación del plano de host, sandboxing de transporte STDIO y menor privilegio. |
| **MicroVMs y Sandboxing Ligero** | `[SRC-018]`, `[SRC-019]` E2B & AWS Firecracker | Aislamiento basado en KVM, microVMs efímeras sub-10ms y contención cgroups. |
| **Emulación Syscall en Sandbox** | `[SRC-020]` Modal Labs Sandboxes | Contención de procesos no confiables mediante emulación de llamadas al sistema (gVisor). |
| **Telemetría y Auditoría Forense**| `[SRC-021]` OpenTelemetry Semantic Convs | Atributos semánticos `gen_ai.*` para trazabilidad de tool calls y eventos de seguridad. |
| **Top 10 Amenazas LLM** | `[SRC-022]` OWASP Top 10 for LLMs | Mitigación formal de LLM01 (Prompt Injection), LLM02 (Secrets) y LLM06 (Excessive Agency). |
| **Perfil de Riesgo y Gobernanza**| `[SRC-023]` NIST AI RMF 1.0 & AI 600-1 | Funciones GOVERN/MANAGE, mitigación de dependency squatting y circuit breakers. |
| **Matriz Táctica Adversaria** | `[SRC-024]` MITRE ATLAS | Tácticas AML.T0051 (IPI en repos), AML.T0054 (Tool exfil) y contramedidas. |
| **Modos Especializados RBAC** | `[SRC-065]`, `[SRC-066]` Cline & Roo Code | Aislamiento por roles (`Ask`, `Architect`, `Code`) y diffs interactivos side-by-side. |
| **Desalucinación Comunicativa** | `[SRC-067]`, `[SRC-068]` MetaGPT & ChatDev | SOPs multi-agente y revisión cruzada por pares Programmer-Reviewer. |
| **Shadow Workspaces y Aislamiento**| `[SRC-069]`, `[SRC-070]` Cursor & Copilot Workspace | Ediciones especulativas en árboles de trabajo aislados previo a promoción a disco real. |
