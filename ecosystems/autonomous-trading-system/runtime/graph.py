import sys

# Try importing official langgraph; fallback to internal StateGraph engine
try:
    from langgraph.graph import StateGraph, START, END
    LANGGRAPH_AVAILABLE = True
except ImportError:
    LANGGRAPH_AVAILABLE = False
    START = "__START__"
    END = "__END__"
    
    class StateGraph:
        """
        Zero-dependency, source-compatible StateGraph engine executing nodes
        and conditional branches sequentially according to LangGraph semantics.
        """
        def __init__(self, state_schema):
            self.state_schema = state_schema
            self.nodes = {}
            self.edges = {}
            self.conditional_edges = {}
            
        def add_node(self, name, func):
            self.nodes[name] = func
            
        def add_edge(self, source, target):
            self.edges[source] = target
            
        def add_conditional_edges(self, source, router, path_map):
            self.conditional_edges[source] = (router, path_map)
            
        def compile(self, checkpointer=None):
            return CompiledGraph(self)

    class CompiledGraph:
        def __init__(self, graph):
            self.graph = graph
            
        def invoke(self, initial_state, config=None):
            state = dict(initial_state)
            current_node = self.graph.edges.get(START)
            
            steps = 0
            max_steps = 25
            
            while current_node and current_node != END and steps < max_steps:
                steps += 1
                func = self.graph.nodes[current_node]
                state = func(state)
                
                # Check conditional edges
                if current_node in self.graph.conditional_edges:
                    router, path_map = self.graph.conditional_edges[current_node]
                    decision = router(state)
                    current_node = path_map.get(decision, END)
                else:
                    current_node = self.graph.edges.get(current_node, END)
                    
            return state

from state_schema import PortfolioState
from nodes import (
    node_ingest_market_data,
    node_detect_regime,
    node_bullish_research,
    node_bearish_risk_audit,
    node_portfolio_strategist,
    node_risk_compliance,
    node_deadband_filter,
    node_human_approval_gate,
    node_execute_paper_orders,
    node_audit_and_reconcile
)

def build_rebalance_graph(auto_approve=False):
    builder = StateGraph(PortfolioState)
    
    # Add Nodes
    builder.add_node("ingest_data", node_ingest_market_data)
    builder.add_node("detect_regime", node_detect_regime)
    builder.add_node("bull_research", node_bullish_research)
    builder.add_node("bear_audit", node_bearish_risk_audit)
    builder.add_node("strategist", node_portfolio_strategist)
    builder.add_node("risk_check", node_risk_compliance)
    builder.add_node("deadband_filter", node_deadband_filter)
    
    # Lambda wrapper for gate to respect auto_approve
    builder.add_node("human_gate", lambda s: node_human_approval_gate(s, auto_approve=auto_approve))
    builder.add_node("execute_orders", node_execute_paper_orders)
    builder.add_node("audit_reconcile", node_audit_and_reconcile)
    
    # Wire Edges
    builder.add_edge(START, "ingest_data")
    builder.add_edge("ingest_data", "detect_regime")
    builder.add_edge("detect_regime", "bull_research")
    builder.add_edge("bull_research", "bear_audit")
    builder.add_edge("bear_audit", "strategist")
    builder.add_edge("strategist", "risk_check")
    
    # Conditional Edge from Risk Check: if VETO -> END, if PASS -> deadband_filter
    def route_risk(state):
        return "pass" if state.get("compliance_verdict") == "PASS" else "veto"
        
    builder.add_conditional_edges(
        "risk_check",
        route_risk,
        {
            "pass": "deadband_filter",
            "veto": END
        }
    )
    
    builder.add_edge("deadband_filter", "human_gate")
    builder.add_edge("human_gate", "execute_orders")
    builder.add_edge("execute_orders", "audit_reconcile")
    builder.add_edge("audit_reconcile", END)
    
    return builder.compile()
