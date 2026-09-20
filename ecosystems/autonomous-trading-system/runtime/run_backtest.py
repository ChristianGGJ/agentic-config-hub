#!/usr/bin/env python3
import argparse
import sys
import os

ECO_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ECO_DIR, "skills", "backtesting-engine", "scripts"))

from backtest_engine import run_simulation

def main():
    parser = argparse.ArgumentParser(description="CLI Runner for Multi-Asset Backtesting & Stress Testing")
    parser.add_argument("--scenario", choices=["stress_2022", "bull_recovery"], default="stress_2022", help="Stress scenario to evaluate")
    parser.add_argument("--weeks", type=int, default=52, help="Simulation duration in weeks")
    parser.add_argument("--capital", type=float, default=100000.0, help="Initial portfolio equity")
    parser.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    args = parser.parse_args()
    
    res = run_simulation(args.scenario, args.weeks, args.capital)
    if args.json:
        import json
        print(json.dumps(res, indent=2))
        return
        
    sm = res["strategy_metrics"]
    bm = res["benchmark_metrics"]
    fric = res["execution_friction"]
    
    print("=" * 78)
    print("AUTONOMOUS TRADING SYSTEM - BACKTESTING & STRESS TEST REPORT")
    print(f"Scenario: {args.scenario.upper()} ({args.weeks} Weeks)")
    print(f"Description: {res['description']}")
    print("=" * 78)
    print(f"{'Performance Metric':<32} | {'Strategy (BL + Regime)':<20} | {'Benchmark (60/40)':<16}")
    print("-" * 78)
    print(f"{'Final Portfolio Equity':<32} | ${sm['final_equity']:>18,.2f} | ${bm['final_equity']:>14,.2f}")
    print(f"{'Total Cumulative Return':<32} | {sm['total_return_pct']:>19.2f}% | {bm['total_return_pct']:>15.2f}%")
    print(f"{'CAGR (Annualized Return)':<32} | {sm['cagr_pct']:>19.2f}% | {bm['cagr_pct']:>15.2f}%")
    print(f"{'Max Peak-to-Trough Drawdown':<32} | {sm['max_drawdown_pct']:>19.2f}% | {bm['max_drawdown_pct']:>15.2f}%")
    print(f"{'Annualized Volatility (Risk)':<32} | {sm['annualized_volatility_pct']:>19.2f}% | {bm['annualized_volatility_pct']:>15.2f}%")
    print(f"{'Sharpe Ratio (Rf=3.5%)':<32} | {sm['sharpe_ratio']:>19.2f}  | {bm['sharpe_ratio']:>15.2f}")
    print(f"{'Sortino Ratio (Downside)':<32} | {sm['sortino_ratio']:>19.2f}  | {bm['sortino_ratio']:>15.2f}")
    print(f"{'Calmar Ratio (CAGR/MDD)':<32} | {sm['calmar_ratio']:>19.2f}  | {bm['calmar_ratio']:>15.2f}")
    print("-" * 78)
    print(f"Friction Guard: {fric['trades_suppressed_by_deadband']} micro-rebalance orders suppressed by 3.0% Deadband.")
    print(f"Estimated Frictional Capital Saved: ${fric['estimated_deadband_savings_usd']:,.2f} USD")
    print("=" * 78)

if __name__ == "__main__":
    main()
