import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from mcp.server.fastmcp import FastMCP
from mcp.rag_tool import rag_search
from mcp.sql_tool import sql_query

# MCP server initialize karo
mcp = FastMCP("ShopMind AI")


@mcp.tool()
def search_documents(query: str) -> str:
    """
    Search ShopMind policy documents, FAQs, shipping info, 
    warranty details, and coupon guides.
    Use for: return policy, shipping times, warranty, discounts, general info.
    """
    return rag_search(query)


@mcp.tool()
def query_database(question: str) -> str:
    """
    Query the ShopMind database using natural language.
    Use for: order counts, revenue, customer info, 
    product stats, inventory, reviews.
    """
    return sql_query(question)


if __name__ == "__main__":
    print("🚀 ShopMind MCP Server starting...")
    mcp.run()