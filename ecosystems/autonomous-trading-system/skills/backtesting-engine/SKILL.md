---
name: "backtesting-engine"
description: "Walk-forward historical backtesting and stress-testing simulator for multi-asset portfolios with Sharpe, Sortino, Max Drawdown, and turnover friction analysis."
type: skill
---

# backtesting-engine

Executes multi-period walk-forward simulations across historical and stress-test market scenarios.

## Metrics Computed
- **Total Return & CAGR** (Compound Annual Growth Rate)
- **Sharpe Ratio** (Annualized excess return per unit of volatility)
- **Sortino Ratio** (Return per unit of downside risk)
- **Maximum Drawdown (MDD)** (Peak-to-trough worst loss)
- **Calmar Ratio** (CAGR / Maximum Drawdown)
- **Friction Drag & Turnover Savings** (Estimated dollars saved by the 3.0% deadband filter vs continuous daily rebalancing)

## Usage

```bash
python skills/backtesting-engine/scripts/backtest_engine.py --scenario stress_2022 --weeks 52 --json
```
