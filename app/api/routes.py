from fastapi import APIRouter
from pydantic import BaseModel, Field
from app.agent.graph import agent_graph

router = APIRouter()


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=1)
    role: str = Field(default="Project Manager")
    allowed_sources: list[str] = Field(default=["Gmail", "Notion", "Jira"])


@router.post("/query")
def query_agent(payload: QueryRequest):
    result = agent_graph.invoke(
        {
            "question": payload.question,
            "role": payload.role,
            "allowed_sources": payload.allowed_sources,
            "retry_count": 0,
        }
    )
    return {
        "answer": result.get("final_answer", ""),
        "citations": result.get("redacted_evidence", []),
        "sub_queries": result.get("sub_queries", []),
        "is_safe": result.get("is_safe", True),
        "validation_passed": result.get("validation_passed", False),
    }