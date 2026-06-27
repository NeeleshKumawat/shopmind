import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from langgraph.graph import StateGraph, END
from agent.state import AgentState
from agent.nodes import agent_node, tool_node, generate_node, should_use_tool


def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("agent",    agent_node)
    graph.add_node("tool_node", tool_node)
    graph.add_node("generate", generate_node)

    graph.set_entry_point("agent")

    # Agent → tool ya generate
    graph.add_conditional_edges(
        "agent",
        should_use_tool,
        {
            "tool_node": "tool_node",
            "end":       "generate"
        }
    )

    # Tool ke baad wapas agent — loop
    graph.add_edge("tool_node", "agent")

    # Generate ke baad end
    graph.add_edge("generate", END)

    return graph.compile()


agent = build_graph()