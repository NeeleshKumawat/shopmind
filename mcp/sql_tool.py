import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from sqlalchemy import create_engine, text
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

from config import DATABASE_URL, GROQ_API_KEY, GROQ_MODEL


# DB Schema — LLM ko batate hain kya available hai
DB_SCHEMA = """
Tables in the ecommerce database:

categories(id, name, description)

products(id, name, sku, price, stock, brand, rating, 
         description, is_active, category_id)

customers(id, name, email, city, country, tier, created_at)
  tier values: 'standard', 'silver', 'gold'

orders(id, customer_id, status, total, coupon_code, 
       created_at, shipped_at)
  status values: 'pending', 'shipped', 'completed', 'cancelled'

order_items(id, order_id, product_id, quantity, unit_price)

reviews(id, product_id, customer_id, rating, comment, created_at)
"""


def generate_sql(question: str) -> str:
    llm = ChatGroq(api_key=GROQ_API_KEY, model=GROQ_MODEL, temperature=0)

    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an expert SQL query generator for PostgreSQL.
Given the database schema and a question, generate ONLY a valid SQL query.
Return ONLY the SQL query, nothing else. No explanation, no markdown, no backticks.

Schema:
{schema}
"""),
        ("human", "Question: {question}")
    ])

    chain  = prompt | llm
    result = chain.invoke({"schema": DB_SCHEMA, "question": question})
    return result.content.strip()


def run_sql(query: str) -> str:
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        result = conn.execute(text(query))
        rows   = result.fetchall()
        cols   = result.keys()

        if not rows:
            return "No results found."

        # Format as readable table
        output = [" | ".join(str(c) for c in cols)]
        output.append("-" * 50)
        for row in rows[:20]:   # max 20 rows
            output.append(" | ".join(str(v) for v in row))

        return "\n".join(output)


def sql_query(question: str) -> str:
    """
    Convert natural language to SQL and run it against the database.
    Use this for questions about orders, customers, products, revenue, counts.
    """
    try:
        sql     = generate_sql(question)
        print(f"   🔍 Generated SQL: {sql}")
        result  = run_sql(sql)
        return f"SQL: {sql}\n\nResult:\n{result}"

    except Exception as e:
        return f"SQL query error: {str(e)}"