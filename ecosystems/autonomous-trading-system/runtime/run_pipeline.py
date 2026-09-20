#!/usr/bin/env python3
import argparse
import json
import sys
import os

from graph import build_rebalance_graph, LANGGRAPH_AVAILABLE

def main():
    parser = argparse.ArgumentParser(description="Autonomous Trading System - LangGraph Rebalance Runner")
    parser.add_argument("--auto-approve", action="store_true", help="Auto-approve Human Gate for automated simulation")
    parser.add_argument("--live", action="store_true", help="Fetch real-time live pricing (Binance + Yahoo) and RSS headlines")
    parser.add_argument("--capital", type=float, default=100000.0, help="Initial portfolio capital if initializing")
    args = parser.parse_args()
    
    engine_name = "Official LangGraph (pip)" if LANGGRAPH_AVAILABLE else "Embedded Compatible LangGraph Engine"
    mode_name = "LIVE FEEDS (Binance + Yahoo + RSS)" if args.live else "OFFLINE BENCHMARK"
    
    print("=" * 70)
    print("AUTONOMOUS TRADING SYSTEM - REBALANCE RUNTIME")
    print(f"Engine: {engine_name} | Data Mode: {mode_name}")
    print("Framework: LangGraph StateGraph | Horizon: Positional | Assets: Equities + Crypto")
    print("=" * 70 + "\n")
    
    graph = build_rebalance_graph(auto_approve=args.auto_approve)
    
    initial_state = {
        "is_live": args.live,
        "timestamp": "",
        "prices": {},
        "sources": {},
        "headlines": [],
        "regime": "",
        "annualized_volatility": 0.0,
        "defensive_cash_override": False,
        "bullish_theses": {},
        "bearish_critiques": {},
        "bl_views": {},
        "candidate_weights": {},
        "compliance_verdict": "",
        "compliance_notes": [],
        "order_manifest": [],
        "human_approved": False,
        "executed_trades": [],
        "portfolio_equity": 0.0,
        "cash": 0.0,
        "drawdown_pct": 0.0,
        "execution_status": "INITIALIZED"
    }
    
    final_state = graph.invoke(initial_state)
    print("Pipeline execution finished with status:", final_state.get("execution_status"))

if __name__ == "__main__":
    main()
