# 🛍️ ShopMind AI

> **Production-grade E-commerce Intelligent Assistant** — powered by LangGraph, FastAPI, Groq, and PostgreSQL + pgvector.

Ask anything in natural language. ShopMind AI automatically routes your question to the right tool — whether it's a policy document or live database data.

---

## 🎯 What It Does

| Question Type | Example | Tool Used |
|---------------|---------|-----------|
| Policy / FAQ | *"What is the return policy for electronics?"* | RAG → pgvector |
| Data / Analytics | *"Who are the top 5 customers by spend?"* | Text2SQL → PostgreSQL |
| Mixed | *"What's the Dyson warranty and how many were sold?"* | Both tools |

---

## 🏗️ Architecture

```
User (Streamlit UI)
        │
        ▼
  FastAPI /chat
        │
        ▼
  LangGraph Agent  ←── Groq LLM (llama3-groq-70b)
        │
        ├──► MCP Tool 1: search_documents
        │         └── pgvector similarity search
        │             (policies, FAQs, warranty, shipping, coupons)
        │
        └──► MCP Tool 2: query_database
                  └── Text2SQL → PostgreSQL
                      (orders, customers, products, reviews)
```

### Agent Loop

```
agent_node → tool_node → agent_node → ... → generate_node → END
```

The agent loops until all required tools have been called, then generates a unified final answer.

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **API** | FastAPI + Uvicorn |
| **Agent** | LangGraph (StateGraph + ToolNode) |
| **LLM** | Groq — `llama3-groq-70b-8192-tool-use-preview` |
| **Tool Protocol** | MCP (Model Context Protocol) |
| **Vector DB** | PostgreSQL + pgvector (Neon.tech) |
| **Relational DB** | PostgreSQL (Neon.tech) |
| **Embeddings** | `all-MiniLM-L6-v2` (local, free) |
| **UI** | Streamlit |

---

## 📁 Project Structure

```
shopmind_ai/
│
├── main.py                  ← FastAPI entrypoint
├── app.py                   ← Streamlit UI
├── config.py                ← All settings (model, DB, RAG params)
├── .env                     ← Secrets (GROQ_API_KEY, DATABASE_URL)
│
├── agent/
│   ├── state.py             ← AgentState (TypedDict)
│   ├── nodes.py             ← All nodes + tools + ToolNode
│   └── graph.py             ← LangGraph StateGraph
│
├── mcp/
│   ├── server.py            ← MCP server definition
│   ├── rag_tool.py          ← Retriever (pgvector)
│   └── sql_tool.py          ← Text2SQL (Groq + SQLAlchemy)
│
├── db/
│   ├── models.py            ← SQLAlchemy ORM models
│   └── setup.py             ← Schema creation + seed data
│
├── ingest/
│   └── loader.py            ← Docs → chunks → pgvector
│
└── docs/
    ├── return_policy.txt
    ├── shipping_policy.txt
    ├── warranty_policy.txt
    ├── faq.txt
    └── coupon_guide.txt
```

---

## 🗄️ Database Schema

```
categories ──< products ──< order_items >── orders >── customers
                   │                                        │
                reviews ───────────────────────────────────┘
```

| Table | Rows | Description |
|-------|------|-------------|
| `categories` | 5 | Electronics, Clothing, Home, Sports, Books |
| `products` | 22 | With SKU, price, stock, brand, rating |
| `customers` | 12 | standard / silver / gold tiers |
| `orders` | 60 | pending / shipped / completed / cancelled |
| `order_items` | ~140 | Line items per order |
| `reviews` | ~83 | Product reviews with ratings |

---

## 📄 Vector Store

| Document | Content |
|----------|---------|
| `return_policy.txt` | Return rules, timelines, exclusions |
| `shipping_policy.txt` | Carriers, delivery times, international |
| `warranty_policy.txt` | Coverage by brand and category |
| `faq.txt` | 20+ common Q&A |
| `coupon_guide.txt` | Active codes, rules, loyalty discounts |

**29 chunks** stored in pgvector using `all-MiniLM-L6-v2` embeddings (384 dimensions).

---

## 🚀 Setup & Run

### 1. Clone & Virtual Environment

```bash
git clone <repo>
cd shopmind_ai
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Environment Variables

Create `.env` file:

```env
GROQ_API_KEY=gsk_your_key_here
DATABASE_URL=postgresql://user:pass@ep-xyz.neon.tech/shopmind?sslmode=require
```

Get your free Groq key at console.groq.com
Get your free PostgreSQL at neon.tech

### 4. Enable pgvector on Neon

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

### 5. Setup Database

```bash
python db/setup.py
```

### 6. Ingest Documents

```bash
python ingest/loader.py
```

### 7. Run

Terminal 1 — FastAPI:
```bash
uvicorn main:app --reload
```

Terminal 2 — Streamlit UI:
```bash
streamlit run app.py
```

Open: http://localhost:8501

---

## 🔌 API

### POST /chat

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the return policy for electronics?"}'
```

Response:
```json
{
  "answer": "Electronics can be returned within 15 days...",
  "tool_used": "rag",
  "generated_sql": "",
  "sources": ["return_policy.txt"]
}
```

Swagger UI: http://localhost:8000/docs

---

## 💡 Example Questions

Policy (RAG):
- What is the return policy for electronics?
- How long does shipping take to Canada?
- What are the active coupon codes?

Data (SQL):
- How many orders are pending?
- Who are the top 3 customers by total spend?
- What is the total revenue from completed orders?

Mixed (both tools):
- What is the Dyson warranty and how many Dyson orders were placed?
- What is the return policy and how many orders were cancelled?

---

## 🔮 What's Next

- [ ] JWT Authentication
- [ ] Conversation Memory (multi-turn)
- [ ] pg_trgm fuzzy search for typo tolerance
- [ ] Deploy to Railway / Render
- [ ] More MCP tools (email, inventory update)
- [ ] LangSmith observability

---

## 📄 License

MIT License