# Investment Mandate & Strategic Asset Allocation (SAA)

## 1. Objective
Establish an institutional-grade, multi-asset quantitative portfolio combining traditional equity index ETFs and tier-1 cryptocurrencies. The strategy optimizes long-term risk-adjusted returns (Sharpe/Sortino ratio) via periodic weekly/monthly rebalancing based on the Black-Litterman model, dialectical agentic debate, and regime-dependent risk controls.

## 2. Benchmark & Baseline Equilibrium Portfolio
The strategic equilibrium allocation ({eq}$) represents the neutral market prior before factoring in agentic subjective views:

| Asset Class | Ticker | Name | Baseline Weight ({eq}$) | Min Allowed | Max Allowed |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **US Equities Core** | VOO | Vanguard S&P 500 ETF | 30.0% | 15.0% | 45.0% |
| **US Equities Tech/Growth** | QQQ | Invesco QQQ Trust (Nasdaq-100) | 20.0% | 10.0% | 35.0% |
| **Defensive / Hedge** | GLD | SPDR Gold Shares | 10.0% | 5.0% | 20.0% |
| **Fixed Income / Hedge** | TLT | iShares 20+ Year Treasury Bond | 10.0% | 5.0% | 20.0% |
| **Crypto Store of Value** | BTC | Bitcoin | 12.0% | 5.0% | 20.0% |
| **Crypto Smart Contracts** | ETH | Ethereum | 8.0% | 2.0% | 15.0% |
| **Cash / Stable Reserves** | USD | Cash / High-Yield Reserves | 10.0% | 10.0% | 50.0% |

- **Sum of Weights:** Must strictly equal 100.0%.
- **Gross Leverage:** 1.0x (Spot only, no debt, no margin shorting in Phase A).

## 3. Rebalancing Schedule & Execution Window
- **Evaluation Cadence:** Weekly evaluation on Friday post-US market close (21:00 UTC / 17:00 EST) and Monthly full strategic review on the final trading day of the calendar month.
- **Execution Window:** Synchronized order generation. Equity orders simulate Market-On-Open (MOO) on Monday morning; crypto rebalancing occurs during optimal low-slippage liquidity windows (Sunday 20:00–22:00 UTC).
- **Deadband Filter (Turnover Friction Guard):** Rebalancing orders are only dispatched if an asset\'s target weight $|w_{target} - w_{current}| \ge 3.0\%$. Deviations below 3.0% are held without action to avoid transaction drag and churn.

## 4. Operational Boundaries
- No leverage or derivative margin trading.
- No illiquid micro-caps; all assets must have minimum 30-day average daily volume (ADV) >  USD.
- Emergency cash buffer cannot be diluted below 10.0% under any circumstance.
