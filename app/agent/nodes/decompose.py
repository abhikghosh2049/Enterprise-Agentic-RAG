from app.core.llm import get_llm
from app.retrieval.schemas import DecomposedQuery
from app.agent.state import AgentState


def decompose_node(state: AgentState) -> dict:
    authorized = state["authorized_sources"]
    if not authorized:
        return {"sub_queries": []}

    llm = get_llm(temperature=0.0).with_structured_output(
        DecomposedQuery, method="json_schema"
    )
    prompt = (
        "Break the user's question into 1 to 4 focused sub-queries and route each to the best workspace:\n"
        "- Gmail: project goals, strategic announcements, vendor emails\n"
        "- Notion: quarterly roadmaps, planned tasks, documentation\n"
        "- Jira: deadline updates, sprint tickets, active blockers\n\n"
        f"Only route to these authorized workspaces: {authorized}.\n"
        f"User Question: {state['question']}"
    )

    try:
        result: DecomposedQuery = llm.invoke(prompt)
        sub_queries = [
            sq.model_dump()
            for sq in result.sub_queries[:4]
            if sq.target_source in authorized
        ]
    except Exception:
        sub_queries = []

    # Fallback: query every authorized workspace directly if decomposition returns empty
    if not sub_queries:
        sub_queries = [
            {"question": state["question"], "target_source": src}
            for src in authorized
        ]

    return {"sub_queries": sub_queries}