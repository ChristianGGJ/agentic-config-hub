---
name: "autonomous-trading-system-glossary"
version: "1.0.0"
description: "Canonical vocabulary shared by humans and agents in the autonomous-trading-system ecosystem."
type: context
---

# Glossary

| Term | Definition |
|------|------------|
| Manifest | Explicit change plan (files, risks, rollback) produced before implementation. |
| HUMAN GATE | Hard stop where a human approves, edits, or rejects the manifest. |
| HITL | Human-in-the-loop: flow control that requires human approval for risky actions. |
| Exit condition | Explicit loop-termination rule: max_iterations, no_progress, oscillation, budget, success_predicate, or escalation_trigger. |
| Irreversible action | Any action that cannot be undone with a simple rollback (deploy, delete, send). |
| Handoff report | Structured end-of-task summary: changes, verification, deviations, follow-ups. |
