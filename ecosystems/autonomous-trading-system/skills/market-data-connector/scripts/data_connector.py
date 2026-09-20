#!/usr/bin/env python3
import argparse
import datetime
import json
import sys
import urllib.request

REFERENCE_PRICES = {
    "VOO": 512.50,
    "QQQ": 488.20,
    "GLD": 235.10,
    "TLT": 92.40,
    "BTC": 64200.00,
    "ETH": 3450.00,
    "USD": 1.00
}

def fetch_binance_price(symbol):
    url = f"https://api.binance.com/api/v3/ticker/price?symbol={symbol}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=4) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return float(data["price"])

def fetch_yahoo_price(ticker):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?interval=1d&range=1d"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=4) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        meta = data["chart"]["result"][0]["meta"]
        return float(meta.get("regularMarketPrice", meta.get("chartPreviousClose", REFERENCE_PRICES.get(ticker, 100.0))))

def fetch_yahoo_history(ticker="VOO", days=60):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?interval=1d&range={days}d"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=4) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        closes = data["chart"]["result"][0]["indicators"]["quote"][0]["close"]
        # Filter out None values
        valid_closes = [c for c in closes if c is not None]
        return valid_closes

def get_latest_prices(live=False):
    prices = dict(REFERENCE_PRICES)
    sources = {"USD": "Cash/Fixed"}
    errors = []
    
    if live:
        # 1. Fetch Crypto from Binance
        try:
            prices["BTC"] = round(fetch_binance_price("BTCUSDT"), 2)
            sources["BTC"] = "Binance API (Live)"
        except Exception as e:
            errors.append(f"BTC fetch failed ({e}); used reference fallback")
            sources["BTC"] = "Reference Fallback"
            
        try:
            prices["ETH"] = round(fetch_binance_price("ETHUSDT"), 2)
            sources["ETH"] = "Binance API (Live)"
        except Exception as e:
            errors.append(f"ETH fetch failed ({e}); used reference fallback")
            sources["ETH"] = "Reference Fallback"
            
        # 2. Fetch Equities/ETFs from Yahoo Finance
        for t in ["VOO", "QQQ", "GLD", "TLT"]:
            try:
                prices[t] = round(fetch_yahoo_price(t), 2)
                sources[t] = "Yahoo Finance API (Live)"
            except Exception as e:
                errors.append(f"{t} fetch failed ({e}); used reference fallback")
                sources[t] = "Reference Fallback"
                
    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    return {
        "status": "SUCCESS",
        "timestamp": now_iso,
        "is_live": live,
        "prices": prices,
        "sources": sources,
        "errors": errors
    }

def main():
    parser = argparse.ArgumentParser(description="Multi-asset market data connector")
    parser.add_argument("--latest", action="store_true", help="Fetch latest reference prices")
    parser.add_argument("--live", action="store_true", help="Query live public APIs (Binance + Yahoo)")
    parser.add_argument("--history", action="store_true", help="Fetch 60-day historical prices for VOO")
    parser.add_argument("--json", action="store_true", help="Format output as JSON")
    args = parser.parse_args()
    
    if args.history:
        try:
            hist = fetch_yahoo_history("VOO", 60)
            res = {"status": "SUCCESS", "ticker": "VOO", "count": len(hist), "closes": hist}
        except Exception as e:
            res = {"status": "ERROR", "message": str(e)}
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            print(f"Fetched {res.get('count', 0)} historical closes for VOO")
        return
        
    data = get_latest_prices(live=args.live)
    if args.json:
        print(json.dumps(data, indent=2))
    else:
        mode = "LIVE" if data["is_live"] else "OFFLINE REFERENCE"
        print(f"Market Snapshot [{mode}] at {data['timestamp']}:")
        for t, p in data['prices'].items():
            src = data['sources'].get(t, "")
            print(f"  {t:4s}: ${p:,.2f} ({src})")
        if data["errors"]:
            print(f"Warnings: {len(data['errors'])} fallbacks occurred")

if __name__ == "__main__":
    main()
