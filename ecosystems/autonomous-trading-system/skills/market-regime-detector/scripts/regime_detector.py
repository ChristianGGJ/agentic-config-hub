#!/usr/bin/env python3
import argparse
import json
import math
import sys

def detect_regime(prices):
    if len(prices) < 20:
        return {
            "status": "ERROR",
            "message": "Need at least 20 daily price points"
        }
    
    n = len(prices)
    sma_50 = sum(prices[-min(50, n):]) / min(50, n)
    sma_200 = sum(prices[-min(200, n):]) / min(200, n)
    current_price = prices[-1]
    
    # Calculate daily log returns
    returns = []
    for i in range(1, n):
        returns.append(math.log(prices[i] / prices[i-1]))
    
    # 30-day volatility
    recent_returns = returns[-min(30, len(returns)):]
    mean_ret = sum(recent_returns) / len(recent_returns)
    var = sum((r - mean_ret) ** 2 for r in recent_returns) / max(1, len(recent_returns) - 1)
    daily_vol = math.sqrt(var)
    ann_vol = daily_vol * math.sqrt(252)
    
    trend_strength = (sma_50 - sma_200) / sma_200 if sma_200 > 0 else 0.0
    
    # Classification logic
    if ann_vol > 0.35 or (current_price < sma_200 and ann_vol > 0.28):
        regime = "CRISIS_HIGH_VOL"
        defensive_cash = True
    elif current_price > sma_50 > sma_200 and ann_vol < 0.24:
        regime = "BULL_TREND"
        defensive_cash = False
    else:
        regime = "RANGE_BOUND"
        defensive_cash = False
        
    return {
        "status": "SUCCESS",
        "regime": regime,
        "current_price": round(current_price, 2),
        "sma_50": round(sma_50, 2),
        "sma_200": round(sma_200, 2),
        "annualized_volatility": round(ann_vol, 4),
        "trend_strength": round(trend_strength, 4),
        "defensive_cash_override": defensive_cash
    }

def main():
    parser = argparse.ArgumentParser(description="Deterministic market regime detector")
    parser.add_argument("--prices", help="Path to JSON file containing array of closing prices")
    parser.add_argument("--mock", action="store_true", help="Use built-in mock price series")
    parser.add_argument("--json", action="store_true", help="Emit output as JSON")
    args = parser.parse_args()
    
    if args.mock or not args.prices:
        # Default mock: 60 days of modest upward trend with mild volatility
        base = 500.0
        prices = [base * (1 + 0.0008 * i + 0.005 * math.sin(i * 0.5)) for i in range(60)]
    else:
        with open(args.prices, "r", encoding="utf-8") as f:
            data = json.load(f)
            prices = data if isinstance(data, list) else data.get("prices", [])
            
    result = detect_regime(prices)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Market Regime: {result['regime']} (Vol: {result['annualized_volatility']*100:.1f}%)")

if __name__ == "__main__":
    main()
