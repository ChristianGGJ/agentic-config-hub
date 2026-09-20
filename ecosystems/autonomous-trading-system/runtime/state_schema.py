from typing import TypedDict, Dict, Any, List, Optional

class AssetView(TypedDict):
    expected_excess: float
    confidence: float
    thesis: str

class OrderItem(TypedDict):
    action: str
    ticker: str
    shares: float
    price: float
    fee: float

class PortfolioState(TypedDict):
    # Data & Market Environment
    timestamp: str
    prices: Dict[str, float]
    regime: str
    annualized_volatility: float
    defensive_cash_override: bool
    
    # Dialectical Research
    bullish_theses: Dict[str, str]
    bearish_critiques: Dict[str, str]
    
    # Strategy & Optimization
    bl_views: Dict[str, AssetView]
    candidate_weights: Dict[str, float]
    
    # Risk & Compliance
    compliance_verdict: str
    compliance_notes: List[str]
    
    # Orders & Execution
    order_manifest: List[Dict[str, Any]]
    human_approved: bool
    executed_trades: List[OrderItem]
    
    # Reconciled Accounting
    portfolio_equity: float
    cash: float
    drawdown_pct: float
    execution_status: str
