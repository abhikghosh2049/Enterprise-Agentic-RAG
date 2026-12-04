from app.retrieval.vector_store import ingest_all_sources
from app.agent.graph import agent_graph


def run_test():
    ingest_all_sources()

    result = agent_graph.invoke(
        {
            "question": "Summarize Project X goals, tasks this quarter, deadline changes, and blockers.",
            "role": "Project Manager",
            "allowed_sources": ["Gmail", "Notion", "Jira"],
            "retry_count": 0,
        }
    )

    print("\n--- SUB-QUERIES ---")
    for sq in result["sub_queries"]:
        print(sq)

    print("\n--- CITED FINAL ANSWER ---")
    print(result["final_answer"])

    print("\n--- REDACTED EVIDENCE ---")
    for ev in result["redacted_evidence"]:
        print(f"[{ev['id']}] {ev['source']} - {ev['title']}: {ev['snippet']}")

    print("\nValidation Passed:", result["validation_passed"])


if __name__ == "__main__":
    run_test()