from langgraph.graph import StateGraph, START, END
from app.agent.state import AgentState
from app.agent.nodes.decompose import decompose_node
from app.agent.nodes.retrieve import retrieve_and_redact_node
from app.agent.nodes.synthesize import synthesize_node
from app.security.permissions import get_authorized_sources
from app.guardrails.input_guardrail import check_input_guardrail
from app.guardrails.citation_validator import validate_citations
from app.guardrails.output_validator import validate_output
from app.retrieval.schemas import CitedAnswer, Claim


def guardrail_and_permissions_node(state: AgentState) -> dict:
    is_safe, reason = check_input_guardrail(state["question"])
    authorized = get_authorized_sources(state["role"], state["allowed_sources"])

    if not is_safe:
        return {
            "is_safe": False,
            "guardrail_reason": reason,
            "authorized_sources": [],
            "final_answer": reason,
        }

    return {
        "is_safe": True,
        "guardrail_reason": reason,
        "authorized_sources": authorized,
    }


def validate_node(state: AgentState) -> dict:
    retries = state.get("retry_count", 0) + 1

    # Skip citation check when no evidence existed for the user's role
    if not state["redacted_evidence"]:
        out_ok, out_msg = validate_output(state["final_answer"])
        return {
            "validation_passed": out_ok,
            "validation_feedback": "" if out_ok else out_msg,
            "retry_count": retries,
        }

    cited_obj = CitedAnswer(
        claims=[Claim(**c) for c in state.get("draft_claims", [])]
    )
    cite_ok, cite_msg = validate_citations(cited_obj, state["redacted_evidence"])
    if not cite_ok:
        return {
            "validation_passed": False,
            "validation_feedback": cite_msg,
            "retry_count": retries,
        }

    out_ok, out_msg = validate_output(state["final_answer"])
    return {
        "validation_passed": out_ok,
        "validation_feedback": "" if out_ok else out_msg,
        "retry_count": retries,
    }


def route_after_guardrail(state: AgentState) -> str:
    return "decompose" if state["is_safe"] else END


def route_after_validation(state: AgentState) -> str:
    if state["validation_passed"] or state["retry_count"] >= 2:
        return END
    return "synthesize"


def build_graph():
    workflow = StateGraph(AgentState)

    workflow.add_node("guardrail_and_permissions", guardrail_and_permissions_node)
    workflow.add_node("decompose", decompose_node)
    workflow.add_node("retrieve_and_redact", retrieve_and_redact_node)
    workflow.add_node("synthesize", synthesize_node)
    workflow.add_node("validate", validate_node)

    workflow.add_edge(START, "guardrail_and_permissions")
    workflow.add_conditional_edges("guardrail_and_permissions", route_after_guardrail)
    workflow.add_edge("decompose", "retrieve_and_redact")
    workflow.add_edge("retrieve_and_redact", "synthesize")
    workflow.add_edge("synthesize", "validate")
    workflow.add_conditional_edges("validate", route_after_validation)

    return workflow.compile()


agent_graph = build_graph()