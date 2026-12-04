from typing import TypedDict


class AgentState(TypedDict):
    question: str
    role: str
    allowed_sources: list[str]
    authorized_sources: list[str]
    is_safe: bool
    guardrail_reason: str
    sub_queries: list[dict]
    redacted_evidence: list[dict]
    draft_claims: list[dict]
    final_answer: str
    validation_passed: bool
    validation_feedback: str
    retry_count: int