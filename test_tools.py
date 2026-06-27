from mcp.rag_tool import rag_search
from mcp.sql_tool import sql_query

print("=" * 50)
print("TEST 1 — RAG Tool")
print("=" * 50)
result = rag_search("what is the return policy for electronics?")
print(result)

print("\n" + "=" * 50)
print("TEST 2 — SQL Tool")
print("=" * 50)
result = sql_query("how many orders are completed?")
print(result)