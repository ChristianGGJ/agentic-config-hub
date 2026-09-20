import os
import sys
import json
import math

ECO_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ECO_DIR, "skills", "market-data-connector", "scripts"))
sys.path.insert(0, os.path.join(ECO_DIR, "skills", "market-regime-detector", "scripts"))
sys.path.insert(0, os.path.join(ECO_DIR, "skills", "black-litterman-optimizer", "scripts"))
sys.path.insert(0, os.path.join(ECO_DIR, "skills", "paper-broker-simulator", "scripts"))
sys.path.insert(0, os.path.join(ECO_DIR, "skills", "news-sentiment-rag", "scripts"))

from data_connector import get_latest_prices, fetch_yahoo_history
from regime_detector import detect_regime
from bl_optimizer import optimize_portfolio
from paper_broker import get_default_portfolio, execute_rebalance, DEFAULT_LEDGER
from news_fetcher import fetch_rss_headlines

def node_ingest_market_data(state):
    live = state.get("is_live", False)
    mode = "LIVE (Binance + Yahoo)" if live else "OFFLINE REFERENCE"
    print(f"[Node 1: Ingest Market Data] Fetching pricing feeds [{mode}]...")
    
    price_data = get_latest_prices(live=live)
    news_data = fetch_rss_headlines(live=live)
    
    state["timestamp"] = price_data["timestamp"]
    state["prices"] = price_data["prices"]
    state["sources"] = price_data.get("sources", {})
    state["headlines"] = news_data["headlines"]
    
    print(f"  -> Ingested {len(state['prices'])} asset prices & {len(state['headlines'])} real-time news headlines.")
    for t in ["VOO", "QQQ", "BTC", "ETH"]:
        src = state["sources"].get(t, "ref")
        print(f"     {t:4s}: ${state['prices'].get(t,0):,.2f} ({src})")
    return state

def node_detect_regime(state):
    print("[Node 2: Detect Regime] Calculating quantitative volatility & trend metrics...")
    live = state.get("is_live", False)
    if live:
        try:
            hist_closes = fetch_yahoo_history("VOO", 60)
            if len(hist_closes) < 20:
                raise ValueError("Insufficient live history")
        except Exception:
            base = state["prices"].get("VOO", 500.0)
            hist_closes = [base * (1 + 0.0008 * i) for i in range(60)]
    else:
        base = 500.0
        hist_closes = [base * (1 + 0.0008 * i + 0.005 * math.sin(i * 0.5)) for i in range(60)]
        
    regime_res = detect_regime(hist_closes)
    state["regime"] = regime_res["regime"]
    state["annualized_volatility"] = regime_res["annualized_volatility"]
    state["defensive_cash_override"] = regime_res["defensive_cash_override"]
    print(f"  -> Detected Regime: {state['regime']} (Annualized Volatility: {state['annualized_volatility']*100:.1f}%)")
    return state

def node_bullish_research(state):
    print("[Node 3A: Bullish Researcher] Formulating expansion catalysts & momentum theses...")
    headlines = state.get("headlines", [])
    bull_news = [h for h in headlines if h["sentiment"] == "BULLISH"]
    
    # Extract real news context if available
    top_bull_news = bull_news[0]["title"] if bull_news else "Strong institutional baseline liquidity."
    print(f"  -> Cited Catalyst: \"{top_bull_news[:75]}...\"")
    
    state["bullish_theses"] = {
        "VOO": f"Resilient S&P corporate earnings. Catalyst: {top_bull_news[:60]}",
        "QQQ": "AI capital expenditures accelerating; enterprise software monetization expanding.",
        "BTC": "Strong structural accumulation and ETF custody inflows support momentum.",
        "ETH": "Layer-2 transaction scaling and deflationary burn dynamics on high network activity."
    }
    return state

def node_bearish_risk_audit(state):
    print("[Node 3B: Bearish Risk Auditor] Stress-testing vulnerabilities & tail risks...")
    headlines = state.get("headlines", [])
    bear_news = [h for h in headlines if h["sentiment"] == "BEARISH"]
    
    top_bear_news = bear_news[0]["title"] if bear_news else "Sticky inflation and macro rate uncertainty."
    print(f"  -> Cited Tail Risk: \"{top_bear_news[:75]}...\"")
    
    state["bearish_critiques"] = {
        "VOO": f"Elevated forward P/E multiple. Risk: {top_bear_news[:60]}",
        "QQQ": "Concentration in megacap semiconductor supply chain; regulatory antitrust hurdles.",
        "BTC": "Short-term momentum exhaustion; potential leverage liquidations in derivative venues.",
        "ETH": "Fee revenue compression from L2 rollup migration; competition from alternate L1s."
    }
    return state

def node_portfolio_strategist(state):
    print("[Node 4: Portfolio Strategist] Synthesizing debate into Black-Litterman views...")
    baseline = {
        "VOO": 0.30,
        "QQQ": 0.20,
        "GLD": 0.10,
        "TLT": 0.10,
        "BTC": 0.12,
        "ETH": 0.08,
        "USD": 0.10
    }
    
    # Adjust views based on detected regime
    if state.get("regime") == "CRISIS_HIGH_VOL":
        views = {
            "VOO": {"expected_excess": -0.03, "confidence": 0.80},
            "QQQ": {"expected_excess": -0.04, "confidence": 0.85},
            "GLD": {"expected_excess": 0.03, "confidence": 0.75},
            "TLT": {"expected_excess": 0.02, "confidence": 0.70},
            "BTC": {"expected_excess": -0.05, "confidence": 0.80},
            "ETH": {"expected_excess": -0.06, "confidence": 0.80}
        }
    else:
        views = {
            "VOO": {"expected_excess": 0.015, "confidence": 0.65},
            "QQQ": {"expected_excess": 0.035, "confidence": 0.60},
            "GLD": {"expected_excess": 0.010, "confidence": 0.70},
            "TLT": {"expected_excess": -0.020, "confidence": 0.75},
            "BTC": {"expected_excess": 0.040, "confidence": 0.55},
            "ETH": {"expected_excess": 0.010, "confidence": 0.45}
        }
    state["bl_views"] = views
    
    opt_res = optimize_portfolio(baseline, views)
    raw_weights = dict(opt_res["target_weights"])
    min_cash = 0.30 if state.get("defensive_cash_override") else 0.10
    raw_weights["USD"] = max(min_cash, raw_weights.get("USD", min_cash))
    
    # Scale risky assets to fit the remaining budget (1.0 - min_cash)
    risky_sum = sum(w for t, w in raw_weights.items() if t != "USD")
    available_risk_budget = 1.0 - min_cash
    for t in raw_weights:
        if t != "USD":
            raw_weights[t] = round((raw_weights[t] / risky_sum) * available_risk_budget, 4)
    # Set cash to exactly the remaining amount, guaranteed >= min_cash
    risky_allocated = sum(raw_weights[t] for t in raw_weights if t != "USD")
    raw_weights["USD"] = round(1.0 - risky_allocated, 4)
    if raw_weights["USD"] < min_cash:
        raw_weights["USD"] = min_cash
    
    state["candidate_weights"] = raw_weights
    print("  -> Black-Litterman Target Weights (Cash Floor Enforced):")
    for t, w in state["candidate_weights"].items():
        print(f"     {t:4s}: {w*100:5.2f}%")
    return state

def node_risk_compliance(state):
    print("[Node 5: Risk Compliance Officer] Verifying candidate weights against risk-rules.md...")
    weights = state["candidate_weights"]
    notes = []
    verdict = "PASS"
    
    for t in ["VOO", "QQQ"]:
        if weights.get(t, 0.0) > 0.45:
            verdict = "VETO"
            notes.append(f"Excess equity exposure in {t}: {weights[t]*100:.1f}% > 45%")
    for t in ["BTC", "ETH"]:
        if weights.get(t, 0.0) > 0.20:
            verdict = "VETO"
            notes.append(f"Excess crypto exposure in {t}: {weights[t]*100:.1f}% > 20%")
            
    min_cash = 0.30 if state.get("defensive_cash_override") else 0.10
    if weights.get("USD", 0.0) < (min_cash - 0.001):
        verdict = "VETO"
        notes.append(f"Cash reserve below floor: {weights.get('USD',0.0)*100:.1f}% < {min_cash*100:.1f}%")
        
    state["compliance_verdict"] = verdict
    state["compliance_notes"] = notes
    print(f"  -> Compliance Verdict: {verdict}")
    return state

def node_deadband_filter(state):
    print("[Node 6: Deadband Rebalance Filter] Applying 3.0% turnover threshold...")
    ledger_path = os.path.join(ECO_DIR, "paper_portfolio.json")
    if os.path.exists(ledger_path):
        with open(ledger_path, "r", encoding="utf-8") as f:
            portfolio = json.load(f)
    else:
        portfolio = get_default_portfolio(100000.0)
        with open(ledger_path, "w", encoding="utf-8") as f:
            json.dump(portfolio, f, indent=2)
            
    current_equity = portfolio["total_equity"]
    prices = state["prices"]
    positions = portfolio["positions"]
    candidate_weights = state["candidate_weights"]
    
    order_manifest = []
    for t, target_w in candidate_weights.items():
        if t == "USD":
            continue
        price = prices.get(t, 0.0)
        current_val = positions[t]["shares"] * price
        target_val = current_equity * target_w
        drift = (target_val - current_val) / current_equity
        
        if abs(drift) >= 0.03:
            action = "BUY" if drift > 0 else "SELL"
            diff_val = abs(target_val - current_val)
            shares = round(diff_val / price, 4)
            order_manifest.append({
                "ticker": t,
                "action": action,
                "current_weight_pct": round((current_val / current_equity) * 100, 2),
                "target_weight_pct": round(target_w * 100, 2),
                "drift_pct": round(drift * 100, 2),
                "shares": shares,
                "est_price": price,
                "est_val": round(diff_val, 2)
            })
            
    state["order_manifest"] = order_manifest
    print(f"  -> {len(order_manifest)} rebalance orders generated (drifts >= 3.0%):")
    for o in order_manifest:
        print(f"     {o['action']:4s} {o['shares']:8.4f} {o['ticker']:4s} | Current: {o['current_weight_pct']}% -> Target: {o['target_weight_pct']}% (Drift: {o['drift_pct']:+.1f}%)")
    return state

def node_human_approval_gate(state, auto_approve=False):
    print("[Node 7: HUMAN GATE] Awaiting authorization before paper order dispatch...")
    if not state["order_manifest"]:
        print("  -> No orders require execution (portfolio within deadbands). Auto-passing gate.")
        state["human_approved"] = True
        return state
        
    if auto_approve:
        print("  -> Auto-approve flag set. Human Gate PASSED.")
        state["human_approved"] = True
    else:
        print("\n" + "="*70)
        print("HUMAN APPROVAL GATE - REBALANCE MANIFEST CONFIRMATION")
        print("="*70)
        for o in state["order_manifest"]:
            print(f"  {o['action']} {o['shares']} {o['ticker']} @ ${o['est_price']:,.2f} (~${o['est_val']:,.2f})")
        resp = input("\nAuthorize simulated order execution? [y/N]: ").strip().lower()
        state["human_approved"] = (resp == "y")
        
    return state

def node_execute_paper_orders(state):
    print("[Node 8: Paper Execution Agent] Dispatching approved orders to paper simulator...")
    if not state.get("human_approved", False):
        print("  -> Execution ABORTED (Human Gate not approved).")
        state["execution_status"] = "ABORTED_GATE_REJECTED"
        return state
        
    ledger_path = os.path.join(ECO_DIR, "paper_portfolio.json")
    with open(ledger_path, "r", encoding="utf-8") as f:
        portfolio = json.load(f)
        
    trades = execute_rebalance(portfolio, state["candidate_weights"], state["prices"])
    state["executed_trades"] = trades
    state["portfolio_equity"] = portfolio["total_equity"]
    state["cash"] = portfolio["cash"]
    state["drawdown_pct"] = portfolio["drawdown_pct"]
    state["execution_status"] = "COMPLETED_SUCCESSFULLY"
    
    with open(ledger_path, "w", encoding="utf-8") as f:
        json.dump(portfolio, f, indent=2)
        
    print(f"  -> Filled {len(trades)} orders. Updated Ledger saved to paper_portfolio.json.")
    return state

def node_audit_and_reconcile(state):
    print("[Node 9: Audit & Reconciliation] Reconciling ledger and generating executive summary...")
    ledger_path = os.path.join(ECO_DIR, "paper_portfolio.json")
    with open(ledger_path, "r", encoding="utf-8") as f:
        portfolio = json.load(f)
        
    print("\n" + "="*70)
    print("RECONCILED PORTFOLIO EXECUTIVE SUMMARY (LIVE FEEDS)")
    print("="*70)
    print(f"Timestamp:       {state.get('timestamp')}")
    print(f"Market Regime:   {state.get('regime')} (Vol: {state.get('annualized_volatility',0)*100:.1f}%)")
    print(f"Total Equity:    ${portfolio['total_equity']:,.2f}")
    print(f"Cash Available:  ${portfolio['cash']:,.2f} ({(portfolio['cash']/portfolio['total_equity'])*100:.1f}%)")
    print(f"Peak Equity:     ${portfolio['peak_equity']:,.2f}")
    print(f"Drawdown:        {portfolio['drawdown_pct']*100:.2f}%")
    print("\nCurrent Positions:")
    for t, p in portfolio["positions"].items():
        price = state["prices"].get(t, 0.0)
        val = p["shares"] * price
        pct = (val / portfolio["total_equity"]) * 100
        print(f"  {t:4s}: {p['shares']:10.4f} shares @ ${p['avg_price']:8.2f} | Live Price: ${price:8.2f} | Value: ${val:9.2f} ({pct:5.1f}%)")
    print("="*70 + "\n")
    return state
