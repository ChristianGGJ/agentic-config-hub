---
name: "market-regime-detector"
description: "Deterministic quantitative classifier for market volatility regimes (BULL_TREND, RANGE_BOUND, CRISIS_HIGH_VOL) using SMA50/200, ATR proxy, and rolling volatility."
type: skill
---

# market-regime-detector

Calculates market regime classification deterministically using standard library Python.

## Usage

```bash
python skills/market-regime-detector/scripts/regime_detector.py --mock --json
python skills/market-regime-detector/scripts/regime_detector.py --prices prices.json --json
```

## Output Schema
```json
{
  "status": "SUCCESS",
  "regime": "BULL_TREND",
  "annualized_volatility": 0.165,
  "sma_50": 512.4,
  "sma_200": 485.1,
  "trend_strength": 0.056,
  "defensive_cash_override": false
}
```
