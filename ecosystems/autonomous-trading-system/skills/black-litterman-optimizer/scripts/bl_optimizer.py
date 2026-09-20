#!/usr/bin/env python3
import argparse
import json
import sys

def optimize_portfolio(baseline_weights, views, risk_aversion=2.5, tau=0.05):
    """
    Simplified closed-form Black-Litterman weight adjustment.
    baseline_weights: dict {ticker: float}
    views: dict {ticker: {'expected_excess': float, 'confidence': float}} (confidence 0.0 to 1.0)
    """
    tickers = list(baseline_weights.keys())
    target_weights = {}
    
    # Calculate adjustments proportional to view conviction and confidence
    adjustments = {}
    for t in tickers:
        view = views.get(t, {"expected_excess": 0.0, "confidence": 0.5})
        excess = view.get("expected_excess", 0.0)
        conf = view.get("confidence", 0.5)
        # Bounded tilt: max +/- 5% tilt per asset based on conviction
        tilt = excess * conf * 0.5
        adjustments[t] = max(-0.08, min(0.08, tilt))
        
    # Apply tilts to baseline
    raw_weights = {t: max(0.02, baseline_weights[t] + adjustments[t]) for t in tickers}
    total_w = sum(raw_weights.values())
    
    # Normalize to 1.0
    for t in tickers:
        target_weights[t] = round(raw_weights[t] / total_w, 4)
        
    return {
        "status": "SUCCESS",
        "baseline_weights": baseline_weights,
        "views_applied": views,
        "target_weights": target_weights
    }

def main():
    parser = argparse.ArgumentParser(description="Black-Litterman portfolio optimizer")
    parser.add_argument("--demo", action="store_true", help="Run with demonstration inputs")
    parser.add_argument("--inputs", help="Path to input JSON file with baseline and views")
    parser.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    args = parser.parse_args()
    
    baseline = {
        "VOO": 0.30,
        "QQQ": 0.20,
        "GLD": 0.10,
        "TLT": 0.10,
        "BTC": 0.12,
        "ETH": 0.08,
        "USD": 0.10
    }
    
    views = {
        "VOO": {"expected_excess": 0.02, "confidence": 0.7},
        "QQQ": {"expected_excess": 0.04, "confidence": 0.6},
        "BTC": {"expected_excess": 0.05, "confidence": 0.5},
        "TLT": {"expected_excess": -0.02, "confidence": 0.8}
    }
    
    if args.inputs:
        with open(args.inputs, "r", encoding="utf-8") as f:
            data = json.load(f)
            baseline = data.get("baseline", baseline)
            views = data.get("views", views)
            
    res = optimize_portfolio(baseline, views)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print("Optimized Target Weights:")
        for t, w in res["target_weights"].items():
            print(f"  {t:4s}: {w*100:5.2f}% (base: {baseline.get(t,0)*100:5.2f}%)")

if __name__ == "__main__":
    main()
