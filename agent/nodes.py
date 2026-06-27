import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage
from langchain_core.tools import tool
from langgraph.prebuilt import ToolNode

from config import GROQ_API_KEY, GROQ_MODEL
from mcp.rag_tool import rag_search
from mcp.sql_tool import sql_query
from agent.state import AgentState
from langchain_core.messages import SystemMessage, HumanMessage



# ── Tools ─────────────────────────────────────────────────────────────────────
# Docstring = tool ki description, LLM yahi padh ke decide karta hai

@tool
def search_documents(query: str) -> str:
    """Search policy documents, FAQs, shipping, warranty, coupon guides."""
    return rag_search(query)


@tool
def query_database(question: str) -> str:
    """Query database for orders, customers, products, revenue, inventory."""
    return sql_query(question)


# Naya tool add karna ho? Bas yahan likho aur list mein daalo. Kuch nahi badlega.
tools = [search_documents, query_database]


# ── LLM ───────────────────────────────────────────────────────────────────────
llm            = ChatGroq(api_key=GROQ_API_KEY, model=GROQ_MODEL, temperature=0)
llm_with_tools = llm.bind_tools(tools)


# ── ToolNode — saare tools automatically handle hote hain ────────────────────
tool_node = ToolNode(tools)


# ── System Prompt — clean, no tool details ────────────────────────────────────
SYSTEM_PROMPT = """You are ShopMind AI, an intelligent e-commerce assistant.
Answer questions about our store, products, orders, and policies.
Always use available tools to fetch accurate information.
Never answer from memory.
"""


# ── Nodes ─────────────────────────────────────────────────────────────────────

def agent_node(state: AgentState) -> AgentState:
    messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
    response = llm_with_tools.invoke(messages)
    return {
        "messages":      [response],
        "tool_used":     state.get("tool_used", ""),
        "generated_sql": state.get("generated_sql", ""),
        "sources":       state.get("sources", [])
    }



llm_plain = ChatGroq(api_key=GROQ_API_KEY, model=GROQ_MODEL, temperature=0)

def generate_node(state: AgentState) -> AgentState:
    tool_used     = ""
    generated_sql = ""
    sources       = []
    tool_results  = []

    for msg in state["messages"]:
        if hasattr(msg, "name"):
            tool_results.append(f"Tool '{msg.name}' result:\n{msg.content}")

            if msg.name == "search_documents":
                tool_used = "rag+sql" if tool_used == "sql" else "rag"
                for line in msg.content.split("\n"):
                    if "Source:" in line:
                        sources.append(line.split("Source:")[-1].strip())

            elif msg.name == "query_database":
                tool_used = "rag+sql" if tool_used == "rag" else "sql"
                if "SQL:" in msg.content:
                    generated_sql = msg.content.split("SQL:")[-1].split("\n")[0].strip()

    combined = "\n\n".join(tool_results)
    original_question = state["messages"][0].content

    messages = [
        SystemMessage(content="You are ShopMind AI. Summarize the tool results into a clear helpful answer. Do not call any tools."),
        HumanMessage(content=f"Tool results:\n\n{combined}\n\nQuestion: {original_question}")
    ]

    response = llm_plain.invoke(messages)

    return {
        "messages":      [response],
        "tool_used":     tool_used,
        "generated_sql": generated_sql,
        "sources":       sources
    }


# ── Router ────────────────────────────────────────────────────────────────────
def should_use_tool(state: AgentState) -> str:
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and len(last_message.tool_calls) > 0:
        return "tool_node"
    return "end"