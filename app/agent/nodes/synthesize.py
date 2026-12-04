from app.core.llm import get_llm
from app.retrieval.schemas import CitedAnswer
from app.agent.state import AgentState


def synthesize_node(state: AgentState) -> dict:
    evidence = state["redacted_evidence"]
    if not evidence:
        return {
            "draft_claims": [],
            "final_answer": (
                "No authorized evidence was found across your permitted workspaces "
                f"({', '.join(state['authorized_sources']) or 'None'}) to answer this question."
            ),
        }

    evidence_block = "\n\n".join(
        f"[{item['id']}] (Source: {item['source']} | Title: {item['title']})\n{item['snippet']}"
        for item in evidence
    )

    feedback_note = ""
    if state.get("validation_feedback"):
        feedback_note = (
            f"\nIMPORTANT CORRECTION FROM PREVIOUS ATTEMPT: {state['validation_feedback']}\n"
            "Fix this issue and ensure every claim has valid citation_ids from the list above.\n"
        )

    llm = get_llm(temperature=0.0).with_structured_output(
        CitedAnswer, method="json_schema"
    )
    prompt = (
        "Answer the user's question using ONLY the numbered evidence below. "
        "Break your response into clear factual claims. Every claim MUST cite one or more "
        "exact integer IDs from the evidence list. Do not invent facts or IDs.\n"
        f"{feedback_note}\n"
        f"Evidence:\n{evidence_block}\n\n"
        f"User Question: {state['question']}"
    )

    cited: CitedAnswer = llm.invoke(prompt)

    formatted_lines = []
    for claim in cited.claims:
        tags = "".join(f"[{cid}]" for cid in claim.citation_ids)
        statement = claim.statement.rstrip(".")
        formatted_lines.append(f"- {statement} {tags}.")

    final_answer = "\n".join(formatted_lines) if formatted_lines else "Unable to generate a grounded answer."
    return {
        "draft_claims": [c.model_dump() for c in cited.claims],
        "final_answer": final_answer,
    }