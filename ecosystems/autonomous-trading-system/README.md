# autonomous-trading-system

Institutional-grade, multi-asset quantitative trading ecosystem combining **LangGraph StateGraph orchestration**, **Black-Litterman portfolio optimization**, **dialectical Bull/Bear debate**, and **defensive Human-in-the-Loop controls**.

- **Plane:** Product (`ecosystems/autonomous-trading-system/`). The hub root pillars are never touched.
- **Phase:** **Phase A (Paper Trading / Simulation)** — zero capital at risk, realistic slippage and commission modeling.
- **Assets:** Multi-asset hybrid (VOO, QQQ, GLD, TLT, BTC, ETH, USD).
- **Execution:** Weekly / Monthly strategic portfolio rebalancing with 3.0% deadband inertia filter.

## Pillar Map

```
context/    6 packs   Ground truth: SAA mandate, risk rules, regime taxonomy, boundaries (read-only)
skills/     4 skills  Deterministic Python tools (regime detector, Black-Litterman, paper broker, data connector)
agents/     5 agents  Specialized roles (Bull/Bear researchers, strategist, risk officer, paper executor) [All 100/100 HARDENED]
workflows/  1 flow    Governed LangGraph weekly rebalancing pipeline with mandatory HUMAN GATE [PASS]
```

## System Topology

```
                         [1. Market Data & Feeds]
                                    │
                         [2. Market Regime Detector]
                         (BULL, RANGE, CRISIS_HIGH_VOL)
                                    │
                  ┌─────────────────┴─────────────────┐
                  ▼                                   ▼
        [Bullish Researcher]                 [Bearish Risk Auditor]
      (Catalysts & Momentum)               (Tail Risks & Downside)
                  └─────────────────┬─────────────────┘
                                    │ (2-Turn Dialectical Debate)
                                    ▼
                       [3. Portfolio Strategist]
                       (Black-Litterman Views [P, Q, Ω])
                                    │
                     [4. Black-Litterman Optimizer]
                     (Mathematical Target Weights)
                                    │
                                    ▼
                    [5. Risk Compliance Officer]
                    (Checks Drawdown, Sizing, Veto)
                                    │
                                    ▼
                     [6. Deadband Rebalance Filter]
                     (Ignores drifts < 3.0%)
                                    │
                                    ▼
                  [7. HUMAN APPROVAL GATE (interrupt)]
                                    │
                                    ▼
                    [8. Paper Broker Simulator]
                    (Executes with slippage & fees)
                                    │
                                    ▼
                    [9. Reconciled Portfolio Ledger]
```

## Verification & Quality Gates

Run audits from the repository root:

```bash
# 1. Audit all agents (must be >= 90 HARDENED)
python skills/agentic-system-architect/scripts/loop_auditor.py ecosystems/autonomous-trading-system/agents/portfolio-strategist.md --min-score 90

# 2. Validate workflow gates (rules R1-R6)
python skills/agentic-system-architect/scripts/hitl_gate_validator.py ecosystems/autonomous-trading-system/workflows/weekly-rebalance-pipeline.md

# 3. Test deterministic tools
python ecosystems/autonomous-trading-system/skills/market-regime-detector/scripts/regime_detector.py --mock --json
python ecosystems/autonomous-trading-system/skills/black-litterman-optimizer/scripts/bl_optimizer.py --demo --json
python ecosystems/autonomous-trading-system/skills/paper-broker-simulator/scripts/paper_broker.py --status --json
```

## Safety & Red Lines

1. **Separation of LLM Judgment and Arithmetic:** Agents never calculate dollars or share counts; they generate conviction and views. Matrix math is solved by deterministic Python tools.
2. **Hard Kill Switch:** Any 24-hour loss $\ge 3.0\%$ or cumulative peak-to-trough drawdown $\ge 10.0\%$ immediately halts execution.
3. **Fail-Closed Market Feeds:** Delayed or anomalous pricing data halts the pipeline without taking market positions.
