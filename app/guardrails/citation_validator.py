from app.retrieval.schemas import CitedAnswer


def validate_citations(
    cited_answer: CitedAnswer,
    redacted_evidence: list[dict],
) -> tuple[bool, str]:
    """Checks that all claims have valid, existing evidence IDs."""
    valid_ids = {item["id"] for item in redacted_evidence}

    if not cited_answer.claims:
        return False, "No claims were generated."

    for idx, claim in enumerate(cited_answer.claims, start=1):
        if not claim.citation_ids:
            return False, f"Claim #{idx} ('{claim.statement}') is missing a citation."
        invalid = [cid for cid in claim.citation_ids if cid not in valid_ids]
        if invalid:
            return False, f"Claim #{idx} references non-existent citation IDs: {invalid}."

    return True, "All citations verified against retrieved evidence."