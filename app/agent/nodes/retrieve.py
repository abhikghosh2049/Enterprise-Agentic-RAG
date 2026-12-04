from app.retrieval.vector_store import search_evidence
from app.security.pii_redactor import redact_pii
from app.agent.state import AgentState


def retrieve_and_redact_node(state: AgentState) -> dict:
    seen_doc_ids: set[str] = set()
    redacted_chunks: list[dict] = []
    next_id = 1

    for sq in state["sub_queries"]:
        matches = search_evidence(
            query=sq["question"],
            source=sq["target_source"],
            role=state["role"],
            k=2,
        )
        for item in matches:
            doc_id = item["doc_id"]
            if doc_id in seen_doc_ids:
                continue
            seen_doc_ids.add(doc_id)

            clean_content = redact_pii(item["content"])
            redacted_chunks.append(
                {
                    "id": next_id,
                    "doc_id": doc_id,
                    "source": item["source"],
                    "title": item["title"],
                    "snippet": clean_content,
                }
            )
            next_id += 1

    return {"redacted_evidence": redacted_chunks}