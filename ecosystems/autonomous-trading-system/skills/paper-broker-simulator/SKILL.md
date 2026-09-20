---
name: "paper-broker-simulator"
description: "Double-entry paper trading broker simulator tracking portfolio equity, cash, positions, commissions, slippage, and deadband order execution."
type: skill
---

# paper-broker-simulator

Simulates paper execution with slippage modeling (default 0.10%) and fee accounting (default 0.05%).

## Usage

```bash
python skills/paper-broker-simulator/scripts/paper_broker.py --init --capital 100000 --json
python skills/paper-broker-simulator/scripts/paper_broker.py --status --json
```
