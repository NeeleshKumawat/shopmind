from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from langchain_core.messages import HumanMessage

from agent.graph import agent

app = FastAPI(
    title="ShopMind AI",
    description="E-commerce Intelligent Assistant",
    version="1.0.0"
)


# ── Request / Response Models ─────────────────────────────────────────────────

class QuestionRequest(BaseModel):
    question: str


class AnswerResponse(BaseModel):
    answer:        str
    tool_used:     str
    generated_sql: str
    sources:       list[str]


# ── Routes ────────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {"status": "ok", "app": "ShopMind AI"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/chat", response_model=AnswerResponse)
def chat(request: QuestionRequest):
    try:
        result = agent.invoke({
            "messages":      [HumanMessage(content=request.question)],
            "tool_used":     "",
            "generated_sql": "",
            "sources":       []
        })

        return AnswerResponse(
            answer        = result["messages"][-1].content,
            tool_used     = result["tool_used"],
            generated_sql = result["generated_sql"],
            sources       = result["sources"]
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))