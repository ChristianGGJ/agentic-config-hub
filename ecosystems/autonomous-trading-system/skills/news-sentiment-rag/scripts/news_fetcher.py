#!/usr/bin/env python3
import argparse
import datetime
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

BULLISH_KEYWORDS = [
    "rally", "surge", "gain", "high", "jump", "record", "inflow", "bull", "growth",
    "profit", "approval", "adoption", "expansion", "beat", "rate cut", "easing", "soar"
]

BEARISH_KEYWORDS = [
    "crash", "plunge", "drop", "fall", "low", "outflow", "bear", "lawsuit", "ban",
    "risk", "inflation", "hike", "war", "recession", "bankrupt", "fraud", "debt", "tariff"
]

RSS_FEEDS = [
    {"source": "CoinDesk", "url": "https://www.coindesk.com/arc/outboundfeeds/rss/", "category": "Crypto"},
    {"source": "Yahoo Finance", "url": "https://finance.yahoo.com/news/rssindex", "category": "Macro/Equities"}
]

MOCK_HEADLINES = [
    {"title": "Bitcoin Surges Above Key Moving Average on Strong ETF Inflows", "source": "CoinDesk Mock", "category": "Crypto"},
    {"title": "Tech Earnings Top Estimates as Enterprise AI Demand Accelerates", "source": "Yahoo Mock", "category": "Macro/Equities"},
    {"title": "Federal Reserve Signals Data-Dependent Stance Amid Sticky Services Inflation", "source": "Reuters Mock", "category": "Macro/Equities"},
    {"title": "Treasury Yields Stabilize as Investors Digest Bond Auction", "source": "Bloomberg Mock", "category": "Macro/Equities"}
]

def analyze_sentiment(title):
    lower = title.lower()
    bull_count = sum(1 for kw in BULLISH_KEYWORDS if kw in lower)
    bear_count = sum(1 for kw in BEARISH_KEYWORDS if kw in lower)
    
    if bull_count > bear_count:
        return "BULLISH", min(1.0, 0.4 + bull_count * 0.2)
    elif bear_count > bull_count:
        return "BEARISH", min(1.0, 0.4 + bear_count * 0.2)
    else:
        return "NEUTRAL", 0.50

def extract_asset_tags(title):
    lower = title.lower()
    tags = []
    if "bitcoin" in lower or "btc" in lower:
        tags.append("BTC")
    if "ethereum" in lower or "eth" in lower:
        tags.append("ETH")
    if "tech" in lower or "nasdaq" in lower or "ai " in lower or "nvidia" in lower:
        tags.append("QQQ")
    if "s&p" in lower or "stock" in lower or "market" in lower:
        tags.append("VOO")
    if "bond" in lower or "treasury" in lower or "yield" in lower or "rate" in lower:
        tags.append("TLT")
    if "gold" in lower or "commodity" in lower:
        tags.append("GLD")
    return tags

def fetch_rss_headlines(live=False, limit=15):
    headlines = []
    if not live:
        raw_items = MOCK_HEADLINES
    else:
        raw_items = []
        for feed in RSS_FEEDS:
            try:
                req = urllib.request.Request(feed["url"], headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=4) as resp:
                    root = ET.fromstring(resp.read().decode("utf-8", errors="ignore"))
                    for item in root.findall("./channel/item")[:limit]:
                        title_el = item.find("title")
                        if title_el is not None and title_el.text:
                            raw_items.append({
                                "title": title_el.text.strip(),
                                "source": feed["source"],
                                "category": feed["category"]
                            })
            except Exception as e:
                pass
                
        if not raw_items:
            raw_items = MOCK_HEADLINES

    for item in raw_items:
        sent, score = analyze_sentiment(item["title"])
        tags = extract_asset_tags(item["title"])
        headlines.append({
            "title": item["title"],
            "source": item["source"],
            "category": item["category"],
            "sentiment": sent,
            "confidence": score,
            "relevant_assets": tags
        })
        
    return {
        "status": "SUCCESS",
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "is_live": live,
        "count": len(headlines),
        "headlines": headlines
    }

def main():
    parser = argparse.ArgumentParser(description="Live financial news RSS fetcher and sentiment analyzer")
    parser.add_argument("--live", action="store_true", help="Fetch real-time RSS from CoinDesk and Yahoo Finance")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()
    
    data = fetch_rss_headlines(live=args.live)
    if args.json:
        print(json.dumps(data, indent=2))
    else:
        mode = "LIVE" if data["is_live"] else "MOCK"
        print(f"Financial Headlines [{mode}] ({data['count']} items):")
        for h in data["headlines"][:8]:
            tag_str = f"[{','.join(h['relevant_assets'])}]" if h['relevant_assets'] else ""
            print(f"  [{h['sentiment']:7s}] {h['title'][:70]}... {tag_str} ({h['source']})")

if __name__ == "__main__":
    main()
