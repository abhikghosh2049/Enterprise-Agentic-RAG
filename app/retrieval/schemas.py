from typing import Literal
from pydantic import BaseModel, Field


class SubQuery(BaseModel):
    question: str = Field(description="A focused sub-question to answer part of the user query.")
    target_source: Literal["Gmail", "Notion", "Jira"] = Field(
        description="The workspace most likely to contain the answer."
    )


class DecomposedQuery(BaseModel):
    sub_queries: list[SubQuery] = Field(
        description="List of 1 to 4 sub-queries routed to Gmail, Notion, or Jira."
    )


class EvidenceChunk(BaseModel):
    id: int
    source: Literal["Gmail", "Notion", "Jira"]
    title: str
    content: str
    allowed_roles: list[str]


class Claim(BaseModel):
    statement: str = Field(description="A single factual claim answering part of the user query.")
    citation_ids: list[int] = Field(
        description="Exact integer IDs of the evidence chunks supporting this statement."
    )


class CitedAnswer(BaseModel):
    claims: list[Claim] = Field(
        description="List of grounded claims with their corresponding evidence IDs."
    )