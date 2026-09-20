# Architecture Overview — autonomous-trading-system

This four-pillar ecosystem defines an institutional-grade, multi-asset quantitative trading system built around LangGraph state machine orchestration, Black-Litterman portfolio optimization, and dialectical agent debate.

## The Four Pillars

```
context/           -> skills/               -> agents/               -> workflows/
(SAA mandate,         (regime detector,        (bull/bear analysts,     (LangGraph weekly
 risk rules,           black-litterman,         strategist,              rebalancing with
 regime taxonomy)      paper broker)            compliance officer)      HITL gate)
```

## Core Subsystems
1. **Quantitative Market Regime Detector (`skills/market-regime-detector`):** Classifies market conditions into BULL_TREND, RANGE_BOUND, or CRISIS_HIGH_VOL using deterministic math.
2. **Dialectical Bull/Bear Debate Pod (`agents/bullish-researcher`, `agents/bearish-risk-auditor`):** Conducts a 2-turn adversarial debate to eliminate confirmation bias on each asset.
3. **Black-Litterman Portfolio Optimizer (`skills/black-litterman-optimizer`):** Translates agent views into mathematical equilibrium adjustments.
4. **Risk & Compliance Gatekeeper (`agents/risk-compliance-officer`):** Evaluates candidate rebalance plans against hard risk rules and holds absolute veto power.
5. **Paper Broker Execution Simulator (`skills/paper-broker-simulator`):** Executes approved orders with simulated slippage and commission accounting.
