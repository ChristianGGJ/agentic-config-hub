---
name: "weekly-rebalance-pipeline"
version: "1.0.0"
description: "Governed weekly multi-asset rebalancing pipeline with regime detection, dialectical debate, Black-Litterman optimization, and HITL gate."
type: workflow
---

# weekly-rebalance-pipeline

Defensive, end-to-end multi-agent workflow for weekly portfolio rebalancing. Operates under the 5-Phase Protocol and routes through a mandatory Human Gate prior to paper order dispatch.

Validate anytime with:
```bash
python skills/agentic-system-architect/scripts/hitl_gate_validator.py ecosystems/autonomous-trading-system/workflows/weekly-rebalance-pipeline.md
```

```json
{
  "name": "weekly-rebalance-pipeline",
  "version": "1.0.0",
  "steps": [
    {
      "id": "ingest-market-data",
      "type": "action",
      "description": "Fetch normalized OHLCV series, reference prices, and liquidity metrics.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": []
    },
    {
      "id": "detect-regime",
      "type": "action",
      "description": "Execute deterministic regime detector to classify market condition (BULL, RANGE, CRISIS).",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["ingest-market-data"]
    },
    {
      "id": "dialectical-debate",
      "type": "action",
      "description": "Conduct 2-turn adversarial debate between bullish-researcher and bearish-risk-auditor.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 1,
      "depends_on": ["detect-regime"]
    },
    {
      "id": "optimize-weights",
      "type": "action",
      "description": "Synthesize views and solve Black-Litterman optimization for target weights.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "abort",
      "max_retries": 0,
      "depends_on": ["dialectical-debate"]
    },
    {
      "id": "risk-compliance-check",
      "type": "check",
      "description": "Verify target weights against drawdown limits, concentration caps, and cash floors.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["optimize-weights"]
    },
    {
      "id": "rebalance-manifest",
      "type": "action",
      "description": "Filter proposed trades through 3.0% deadband and generate change manifest.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "abort",
      "max_retries": 0,
      "depends_on": ["risk-compliance-check"]
    },
    {
      "id": "human-approval-gate",
      "type": "gate",
      "description": "HUMAN GATE: Investment committee reviews and authorizes simulated order manifest.",
      "irreversible": false,
      "requires_approval": true,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["rebalance-manifest"]
    },
    {
      "id": "execute-paper-orders",
      "type": "action",
      "description": "Execute authorized rebalance orders in paper broker simulator.",
      "irreversible": true,
      "requires_approval": true,
      "rollback": "Revert paper_portfolio.json to pre-rebalance snapshot",
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["human-approval-gate"]
    },
    {
      "id": "audit-and-reconcile",
      "type": "check",
      "description": "Audit new portfolio state, verify deadband compliance, and emit weekly handoff report.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["execute-paper-orders"]
    }
  ],
  "escalation": {
    "contact": "investment-committee-lead",
    "trigger": "gate rejection, risk limit breach, or simulator execution mismatch"
  }
}
```

## LangGraph StateGraph Mapping

The workflow translates to a LangGraph `StateGraph(TradingState)` where:
- Nodes `1` to `4` run automated analysis.
- Node `dialectical-debate` fans out to parallel Bull/Bear research subgraphs.
- Node `risk-compliance-check` performs an invariant check; if failed, returns to `optimize-weights` with tighter caps.
- Node `human-approval-gate` utilizes `interrupt()` to await external confirmation.
- Node `execute-paper-orders` updates the checkpoint ledger.
