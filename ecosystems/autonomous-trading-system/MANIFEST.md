---
name: autonomous-trading-system
status: delivered
mode: "GENERAL (Quantitative Multi-Asset Trading) + CONTEXTUALIZED (Hub Rules)"
created: 2026-09-11
owner: cs-agentic-system-architect
target_domain: "Multi-Asset Positional Trading & Portfolio Rebalancing (Equities + Crypto)"
target_framework: "LangGraph StateGraph + Python stdlib deterministic math"
---

# MANIFEST — autonomous-trading-system ecosystem

Approved four-pillar agentic configuration ecosystem for an institutional-grade, multi-asset quantitative trading system. Combines LangGraph state machine orchestration, Black-Litterman portfolio optimization, dialectical Bull/Bear debate, regime-aware risk overrides, and paper trading execution with strict Human-in-the-Loop gates.

## Approved Scope Decisions (HUMAN GATE, 2026-09-11)

| # | Decision | Value |
| :--- | :--- | :--- |
| 1 | Target Domain | Multi-asset hybrid: US Large-Cap Equities/Tech (VOO, QQQ, GLD, TLT) + Top Crypto (BTC, ETH) + USD |
| 2 | Strategy Horizon | Positional investment & periodic portfolio rebalancing (Weekly / Monthly) |
| 3 | Execution Phase | **Phase A (Paper Trading)** — sandbox simulation with 0.1% slippage and 0.05% fee modeling; no real capital at risk |
| 4 | Quantitative Core | Black-Litterman optimizer integrating agentic qualitative views with equilibrium baseline portfolio |
| 5 | Reasoning Architecture | Dialectical debate pod (`bullish-researcher` vs `bearish-risk-auditor`) mediated by `portfolio-strategist` |
| 6 | Safety & Controls | Hard 3.0% daily loss limit, 10.0% max drawdown kill switch, 3.0% rebalance deadband, fail-closed feeds |

## Component Inventory (H1) & Shared Iteration Ledger

| ID | Pillar | Component | Type / Role | Audit / Validator Status | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **C01** | `context/` | `investment-mandate.md` | Ground Truth | Mandate, Strategic Asset Allocation & Deadbands | PASS |
| **C02** | `context/` | `risk-rules.md` | Ground Truth | Capital Preservation & Non-Negotiable Red Lines | PASS |
| **C03** | `context/` | `market-regimes-taxonomy.md` | Ground Truth | Regime taxonomy (BULL, RANGE, CRISIS) | PASS |
| **C04** | `context/` | `assets-universe.md` | Ground Truth | Whitelisted assets & liquidity profiles | PASS |
| **C05** | `context/` | `architecture.md` | Ground Truth | Four-pillar overview & LangGraph topology | PASS |
| **C06** | `context/` | `boundaries.md` | Ground Truth | Scope, Phase A isolation & tool allowlist | PASS |
| **S01** | `skills/` | `market-regime-detector` | Skill (Python) | Deterministic SMA50/200, ATR & Volatility classifier | PASS (stdlib, --json) |
| **S02** | `skills/` | `black-litterman-optimizer` | Skill (Python) | Pure Python Black-Litterman matrix optimizer | PASS (stdlib, --json) |
| **S03** | `skills/` | `paper-broker-simulator` | Skill (Python) | Double-entry paper trading ledger & order execution | PASS (stdlib, --json) |
| **S04** | `skills/` | `market-data-connector` | Skill (Python) | Live & reference multi-asset prices (Binance + Yahoo) | PASS (stdlib, --json) |
| **S05** | `skills/` | `news-sentiment-rag` | Skill (Python) | Live RSS news fetcher & sentiment analyzer (CoinDesk + Yahoo) | PASS (stdlib, --json) |
| **S06** | `skills/` | `backtesting-engine` | Skill (Python) | Walk-forward stress test & historical performance metrics | PASS (stdlib, --json) |
| **A01** | `agents/` | `bullish-researcher.md` | Agent | Catalyst & momentum analyst | **100/100 HARDENED** |
| **A02** | `agents/` | `bearish-risk-auditor.md` | Agent | Devil\'s advocate & downside tail-risk auditor | **100/100 HARDENED** |
| **A03** | `agents/` | `portfolio-strategist.md` | Agent | Debate synthesizer & Black-Litterman view emitter | **100/100 HARDENED** |
| **A04** | `agents/` | `risk-compliance-officer.md` | Agent | Risk gatekeeper with absolute veto power | **100/100 HARDENED** |
| **A05** | `agents/` | `paper-execution-agent.md` | Agent | Deadband filter & paper order dispatcher | **100/100 HARDENED** |
| **W01** | `workflows/`| `weekly-rebalance-pipeline.md` | Workflow | LangGraph state graph with human approval gate | **PASS (R1-R6)** |

## Quality Gate Verification Summary

- **All Agents:** 5/5 score 100/100 (HARDENED) on `loop_auditor.py`.
- **All Workflows:** 1/1 report PASS (zero CRITICAL/HIGH violations) on `hitl_gate_validator.py`.
- **All Python Tools:** Stdlib-only, clean `py_compile`, `--help` and `--json` supported, offline testable.
