# Risk Rules & Capital Preservation Policy

## 1. Non-Negotiable Risk Limits (Red Lines)
The following quantitative constraints cannot be overridden by any agent or model under any circumstances:

| Parameter | Threshold | Action on Breach |
| :--- | :--- | :--- |
| **Max Daily Portfolio Loss** | `3.0%` | Trigger Kill Switch; pause rebalancing for 24h. |
| **Max Cumulative Drawdown (Peak-to-Trough)** | `10.0%` | Liquidate risk assets to 50% Cash buffer; alert human supervisor. |
| **Max Single Asset Allocation** | `35.0%` (Equities) / `20.0%` (Crypto) | Clamp excess weight back to maximum allowed ceiling. |
| **Minimum Cash Reserve** | `10.0%` | Inviolable floor; cannot be deployed into risky assets. |
| **Deadband Rebalancing Threshold** | `3.0%` | Hold current weight; suppress order generation if drift < 3.0%. |
| **Max Estimated Slippage** | `0.5%` per order | Reject order execution; split or defer to next liquidity window. |

## 2. Emergency Kill Switch Protocols
1. **Feed Stalling:** If OHLCV or price feeds are delayed by > 1 hour during execution windows, the cycle terminates immediately with status `CIRCUIT_BREAKER_STALE_FEED`.
2. **Volatility Shock:** If market-wide ATR or annualized volatility spikes > 3 standard deviations above the 60-day mean, the portfolio shifts automatically into `CRISIS_HIGH_VOL` regime rules.
3. **Double Execution Lockout:** No asset can have simultaneous open buy/sell orders.

## 3. Position Sizing Method
The system uses the Black-Litterman model constrained by asset bounds and volatility parity. Leverage is strictly bounded at 1.0x (Spot execution only).
