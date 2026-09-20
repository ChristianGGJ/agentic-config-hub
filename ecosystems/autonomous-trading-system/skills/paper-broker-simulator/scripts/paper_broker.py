#!/usr/bin/env python3
import argparse
import json
import os
import sys

DEFAULT_LEDGER = "paper_portfolio.json"

def get_default_portfolio(capital=100000.0):
    return {
        "initial_capital": capital,
        "cash": capital,
        "total_equity": capital,
        "peak_equity": capital,
        "drawdown_pct": 0.0,
        "positions": {
            "VOO": {"shares": 0.0, "avg_price": 0.0},
            "QQQ": {"shares": 0.0, "avg_price": 0.0},
            "GLD": {"shares": 0.0, "avg_price": 0.0},
            "TLT": {"shares": 0.0, "avg_price": 0.0},
            "BTC": {"shares": 0.0, "avg_price": 0.0},
            "ETH": {"shares": 0.0, "avg_price": 0.0}
        },
        "trade_history": []
    }

def execute_rebalance(portfolio, target_weights, current_prices, fee_pct=0.0005, slippage_pct=0.001):
    # Calculate current total equity
    positions = portfolio["positions"]
    total_positions_val = sum(positions[t]["shares"] * current_prices.get(t, 0.0) for t in positions)
    current_equity = portfolio["cash"] + total_positions_val
    portfolio["total_equity"] = current_equity
    if current_equity > portfolio["peak_equity"]:
        portfolio["peak_equity"] = current_equity
    portfolio["drawdown_pct"] = round((portfolio["peak_equity"] - current_equity) / portfolio["peak_equity"], 4)
    
    trades_executed = []
    
    # Process rebalance for each asset
    for t, target_w in target_weights.items():
        if t == "USD":
            continue
        price = current_prices.get(t, 0.0)
        if price <= 0:
            continue
        current_shares = positions[t]["shares"]
        current_val = current_shares * price
        target_val = current_equity * target_w
        drift = (target_val - current_val) / current_equity
        
        # Deadband threshold: 3% drift required
        if abs(drift) < 0.03:
            continue
            
        diff_val = target_val - current_val
        if diff_val > 0: # Buy
            exec_price = price * (1.0 + slippage_pct)
            shares_to_buy = diff_val / exec_price
            cost = shares_to_buy * exec_price
            fee = cost * fee_pct
            if portfolio["cash"] >= (cost + fee):
                portfolio["cash"] -= (cost + fee)
                new_shares = current_shares + shares_to_buy
                positions[t]["avg_price"] = (current_shares * positions[t]["avg_price"] + cost) / new_shares
                positions[t]["shares"] = round(new_shares, 6)
                trades_executed.append({"action": "BUY", "ticker": t, "shares": round(shares_to_buy, 4), "price": round(exec_price, 2), "fee": round(fee, 2)})
        elif diff_val < 0: # Sell
            exec_price = price * (1.0 - slippage_pct)
            shares_to_sell = min(current_shares, abs(diff_val) / exec_price)
            proceeds = shares_to_sell * exec_price
            fee = proceeds * fee_pct
            portfolio["cash"] += (proceeds - fee)
            positions[t]["shares"] = round(current_shares - shares_to_sell, 6)
            trades_executed.append({"action": "SELL", "ticker": t, "shares": round(shares_to_sell, 4), "price": round(exec_price, 2), "fee": round(fee, 2)})
            
    portfolio["trade_history"].extend(trades_executed)
    return trades_executed

def main():
    parser = argparse.ArgumentParser(description="Paper broker simulator")
    parser.add_argument("--init", action="store_true", help="Initialize new paper portfolio")
    parser.add_argument("--capital", type=float, default=100000.0, help="Initial cash capital")
    parser.add_argument("--status", action="store_true", help="Display current portfolio state")
    parser.add_argument("--ledger", default=DEFAULT_LEDGER, help="Ledger file path")
    parser.add_argument("--json", action="store_true", help="Output in JSON")
    args = parser.parse_args()
    
    if args.init:
        port = get_default_portfolio(args.capital)
        with open(args.ledger, "w", encoding="utf-8") as f:
            json.dump(port, f, indent=2)
        if args.json:
            print(json.dumps({"status": "INITIALIZED", "capital": args.capital}, indent=2))
        else:
            print(f"Initialized paper portfolio with ${args.capital:,.2f}")
        return
        
    if os.path.exists(args.ledger):
        with open(args.ledger, "r", encoding="utf-8") as f:
            port = json.load(f)
    else:
        port = get_default_portfolio(args.capital)
        
    if args.json:
        print(json.dumps(port, indent=2))
    else:
        print(f"Portfolio Total Equity: ${port['total_equity']:,.2f} | Cash: ${port['cash']:,.2f} | Drawdown: {port['drawdown_pct']*100:.2f}%")

if __name__ == "__main__":
    main()
