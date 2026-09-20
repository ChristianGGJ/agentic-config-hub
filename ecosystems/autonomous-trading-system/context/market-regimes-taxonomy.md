# Market Regimes Taxonomy & Behavioral Matrix

## 1. Regime Classifications
The market environment is classified deterministically using moving averages, ATR, and historical volatility across the multi-asset universe.

### 1. `BULL_TREND` (Expansion & Momentum)
- **Quantitative Trigger:** Benchmark price > 50-day SMA > 200-day SMA; 30-day Annualized Volatility < 22%.
- **Macro Sentiment:** Positive liquidity, expansionary credit or stable earnings growth.
- **Portfolio Stance:** Standard Strategic Asset Allocation (SAA). Target weights up to max allowed ceilings for equities/crypto. Cash buffer at minimum 10.0%.

### 2. `RANGE_BOUND` (Consolidation & Mean-Reversion)
- **Quantitative Trigger:** Price oscillating between 50-day and 200-day SMA; Volatility between 18% and 30%.
- **Macro Sentiment:** Mixed signals, sector rotation, awaiting key macroeconomic catalysts (CPI, Fed, rate decisions).
- **Portfolio Stance:** Strict deadband enforcement (4.0% drift threshold). Take-profit trim on overperforming assets back to baseline equilibrium. Cash buffer maintained at 15.0%–20.0%.

### 3. `CRISIS_HIGH_VOL` (Capital Preservation & Panic)
- **Quantitative Trigger:** Benchmark price < 200-day SMA AND 30-day Annualized Volatility > 35%, OR crypto-wide liquidation cascade.
- **Macro Sentiment:** Liquidity contraction, systemic contagion, extreme market distress.
- **Portfolio Stance:** Automatic defensive override. Cash reserve dynamically scaled to 30.0%–50.0%. Freeze all new crypto exposure expansion. Rebalance only to derisk.
