# Approved Multi-Asset Universe

## 1. Whitelisted Assets (Phase A)
Only the following assets are authorized for monitoring and paper simulation:

| Ticker | Asset Class | Trading Venue / Feed | Liquidity Profile | Max SAA Weight |
| :--- | :--- | :--- | :--- | :--- |
| `VOO` | US Large-Cap Equity (S&P 500) | NYSE / Alpaca / Yahoo | ADV > $2B | 45.0% |
| `QQQ` | US Tech / Growth (Nasdaq-100) | Nasdaq / Alpaca / Yahoo | ADV > $5B | 35.0% |
| `GLD` | Physical Gold ETF | NYSE / Alpaca / Yahoo | ADV > $1B | 20.0% |
| `TLT` | 20+ Year US Treasury Bond | Nasdaq / Alpaca / Yahoo | ADV > $1.5B | 20.0% |
| `BTC` | Cryptographic Commodity | Binance / Coinbase / CCXT | 24/7 ADV > $10B | 20.0% |
| `ETH` | Smart Contract Platform | Binance / Coinbase / CCXT | 24/7 ADV > $5B | 15.0% |
| `USD` | Cash / High-Yield Reserves | Local Paper Ledger | Infinite | 50.0% |

## 2. Exclusion List
- No levered or inverse ETFs (e.g. TQQQ, SQQQ).
- No low-cap altcoins outside the top 20 by market capitalization.
- No options, futures or synthetic derivatives in Phase A.
