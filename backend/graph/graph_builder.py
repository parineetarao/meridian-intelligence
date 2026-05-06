import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from langgraph.graph import StateGraph, END
from graph.state import GraphState
from graph.nodes.gdelt_monitor import gdelt_monitor_node
from graph.nodes.un_voting import un_voting_node
from graph.nodes.trade_analyser import trade_analyser_node
from graph.nodes.sentiment_agent import sentiment_agent_node
from graph.nodes.orchestrator import orchestrator_node


def build_graph():
    graph = StateGraph(GraphState)

    # Register all nodes
    graph.add_node("gdelt_monitor",      gdelt_monitor_node)
    graph.add_node("un_voting",          un_voting_node)
    graph.add_node("trade_analyser",     trade_analyser_node)
    graph.add_node("sentiment_analyser", sentiment_agent_node)
    graph.add_node("orchestrator",       orchestrator_node)

    # Fan-out: all 4 agents start from __start__ simultaneously
    graph.add_edge("__start__", "gdelt_monitor")
    graph.add_edge("__start__", "un_voting")
    graph.add_edge("__start__", "trade_analyser")
    graph.add_edge("__start__", "sentiment_analyser")

    # Fan-in: all 4 agents go directly to orchestrator
    graph.add_edge("gdelt_monitor",      "orchestrator")
    graph.add_edge("un_voting",          "orchestrator")
    graph.add_edge("trade_analyser",     "orchestrator")
    graph.add_edge("sentiment_analyser", "orchestrator")

    # Orchestrator ends the graph
    graph.add_edge("orchestrator", END)

    return graph.compile()


compiled_graph = build_graph()